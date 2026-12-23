"""brp.py: reads and rebuilds files.brp, the game's one big archive (magic BNRP), and the .nrp packs in it. Format notes:
docs/re/archive.md.

    python -X utf8 tools/brp.py [OUTDIR]    unpack every entry, decompressed, to OUTDIR (default work/unpacked/brp)
"""
import re
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRP = ROOT / "work" / "unpacked" / "fs" / "files.brp"


def entries(d):
    """[(hash, offset, end, type, size)] in archive order. type 0 = stored, 0x10/0x11 = Nintendo LZ."""
    assert d[:4] == b"BNRP" and d[0x10:0x14] == b"RBNL"
    nl_size, n = struct.unpack_from("<2I", d, 0x14)
    ac = 0x10 + nl_size
    assert d[ac:ac + 4] == b"RBAC" and struct.unpack_from("<I", d, ac + 8)[0] == n
    hashes = struct.unpack_from(f"<{n}I", d, 0x1C)
    offs = struct.unpack_from(f"<{n}I", d, ac + 12)
    infos = struct.unpack_from(f"<{n}I", d, ac + 12 + 4 * n)
    ends = offs[1:] + (len(d),)
    return [(h, o, e, i & 0xFF, i >> 8) for h, o, e, i in zip(hashes, offs, ends, infos)]


def unlz(d, kind, size):
    """Nintendo LZ10/LZ11 body (no header word) to exactly `size` bytes."""
    out = bytearray()
    p = 0
    while len(out) < size:
        flags = d[p]
        p += 1
        for bit in range(7, -1, -1):
            if len(out) >= size:
                break
            if not flags >> bit & 1:
                out.append(d[p])
                p += 1
                continue
            a, b = d[p], d[p + 1]
            p += 2
            hi = a >> 4
            if kind == 0x10:
                n = hi + 3
            elif hi == 0:
                c = d[p]
                p += 1
                n = ((a & 15) << 4 | b >> 4) + 0x11
                a, b = b, c
            elif hi == 1:
                c, e = d[p], d[p + 1]
                p += 2
                n = ((a & 15) << 12 | b << 4 | c >> 4) + 0x111
                a, b = c, e
            else:
                n = hi + 1
            disp = ((a & 15) << 8 | b) + 1
            if disp > len(out):
                raise ValueError(f"back-reference before start at {p:#x}")
            for _ in range(n):
                out.append(out[-disp])
    if len(out) != size:
        raise ValueError(f"got {len(out)} bytes, expected {size}")
    return bytes(out), p


def lz11(b):
    """LZ11 body (no header word), byte for byte what the game's own packer wrote: greedy, longest match, the farthest one
    on a tie, never at distance 1."""
    out, i, n = bytearray(), 0, len(b)
    while i < n:
        flag_at = len(out)
        out.append(0)
        for bit in range(7, -1, -1):
            if i >= n:
                break
            size, disp, j = 0, 0, max(0, i - 0x1000)
            most = min(0x10110, n - i)
            want = 3
            while want <= most and (j := b.find(b[i:i + want], j, i - 2 + want)) >= 0:
                size, disp = want, i - j - 1
                while size < most and b[j + size] == b[i + size]:
                    size += 1
                want = size + 1
            if not size:
                out.append(b[i])
                i += 1
                continue
            out[flag_at] |= 1 << bit
            if size <= 0x10:
                out += ((size - 1) << 12 | disp).to_bytes(2, "big")
            elif size <= 0x110:
                out += ((size - 0x11) << 12 | disp).to_bytes(3, "big")
            else:
                out += (1 << 28 | (size - 0x111) << 12 | disp).to_bytes(4, "big")
            i += size
    return bytes(out)


def _align(b, step):
    return b + bytes(-len(b) % step)


def _container(names, blobs, infos, step, from_start):
    """BNRP file: names block, then offsets, infos and blobs, each blob on a `step` boundary."""
    nl = struct.pack("<I", len(infos)) + names
    nl_size = (0x10 + 8 + len(nl) + 0x2F & ~0x1F) - 0x10
    ac = 0x10 + nl_size
    base = 0 if from_start else ac
    pos = -(-(ac + 12 + 8 * len(infos)) // step) * step
    offs, body = [], []
    for x in blobs:
        x = _align(x, step)
        offs.append(pos - base)
        body.append(x)
        pos += len(x)
    head = b"BNRP" + struct.pack("<HHIHH", 0xFEFF, 0x100, pos, 0x10, 2)
    head += (b"RBNL" + struct.pack("<I", nl_size) + nl).ljust(nl_size, b"\0")
    head += b"RBAC" + struct.pack(f"<2I{2 * len(infos)}I", pos - ac, len(infos), *offs, *infos)
    return b"".join([_align(head, step), *body])


def rebuild(d, edits):
    """files.brp `d` with the unpacked contents in edits = {hash: bytes} replaced; the other entries are copied as they are."""
    es = entries(d)
    if unknown := edits.keys() - {e[0] for e in es}:
        raise KeyError(f"not in the archive: {[hex(h) for h in unknown]}")
    # Biggest first, so no worker is left with a long entry at the end.
    todo = sorted((e[0] for e in es if e[0] in edits and e[3]), key=lambda h: -len(edits[h]))
    packed = {}
    if todo:
        with ProcessPoolExecutor(6) as ex:
            packed = dict(zip(todo, ex.map(lz11, (edits[h] for h in todo), chunksize=4)))
    blobs, infos = [], []
    for h, o, e, kind, size in es:
        blob = d[o:e]
        if h in edits:
            blob, size = edits[h], len(edits[h])
            if kind:
                assert kind == 0x11, f"no packer for type {kind:#x}"
                blob = packed[h]
                # The original slots were sized with the 4-byte header word still on: a body that nearly fills its last
                # 0x200 gets one more.
                blob += bytes((len(blob) + 4 + 3 & ~3) - len(blob))
        blobs.append(blob)
        infos.append(size << 8 | kind)
    return _container(struct.pack(f"<{len(es)}I", *(e[0] for e in es)), blobs, infos, 0x200, True)


def nrp_entries(d):
    """[(name, bytes)] of a nested, named .nrp pack. Its files are never compressed: the info word is the plain size."""
    assert d[:4] == b"BNRP"
    nl_size, n = struct.unpack_from("<2I", d, 0x14)
    names = d[0x1C:].split(b"\0", n)[:n]
    ac = 0x10 + nl_size
    offs = struct.unpack_from(f"<{n}I", d, ac + 12)
    sizes = struct.unpack_from(f"<{n}I", d, ac + 12 + 4 * n)
    return [(nm.decode("ascii"), d[ac + o:ac + o + s]) for nm, o, s in zip(names, offs, sizes)]


def nrp_pack(files):
    """The inverse of nrp_entries."""
    names = b"".join(nm.encode("ascii") + b"\0" for nm, _ in files)
    return _container(names, [f for _, f in files], [len(f) for _, f in files], 0x20, False)


def unpack_one(job):
    h, raw, kind, size = job
    if kind == 0:
        return h, raw[:size], size
    # The entry may or may not repeat the header word from the info table.
    word = struct.pack("<I", size << 8 | kind)
    skip = 4 if raw[:4] == word else 0
    data, used = unlz(raw[skip:], kind, size)
    return h, data, used + skip


def _table():
    t = []
    for i in range(256):
        r = i << 24
        for _ in range(8):
            r = (r << 1 ^ (0x04C11DB7 if r >> 31 else 0)) & 0xFFFFFFFF
        t.append(r)
    return t


CRC = _table()


def name_hash(name):
    """CRC-32, polynomial 0x04C11DB7 MSB first, init 0, inverted; case-sensitive (arm9 0x0201748C)."""
    r = 0
    for c in name.encode("ascii"):
        r = (r << 8 ^ CRC[c ^ r >> 24]) & 0xFFFFFFFF
    return r ^ 0xFFFFFFFF


def find_names(blobs, hashes):
    """{hash: path} from every path mentioned in the data and code, plus the usual siblings of each directory."""
    rx = re.compile(rb"[A-Za-z0-9_]+(?:/[A-Za-z0-9_]+)+\.[A-Za-z0-9]{2,4}")
    cand = {m.decode() for b in blobs for m in rx.findall(b)}
    for d in {c.rsplit("/", 1)[0] for c in cand}:
        last = d.rsplit("/", 1)[-1]
        cand |= {f"{d}/{x}" for x in ("INTEGRATE.bxi", "integrate.nrp", "_once.nrp", f"{last}.nrp", f"{last}_once.nrp",
                                      f"{last}.bxi", f"{last}.lua")}
    return {h: c for c in cand if (h := name_hash(c)) in hashes}


def main(out):
    d = BRP.read_bytes()
    es = entries(d)
    out.mkdir(parents=True, exist_ok=True)
    rows, blobs = [], [(ROOT / "work" / "unpacked" / "arm9.bin").read_bytes()]
    with ProcessPoolExecutor(6) as ex:
        jobs = ((h, d[o:e], k, s) for h, o, e, k, s in es)
        for i, (h, data, used) in enumerate(ex.map(unpack_one, jobs, chunksize=64)):
            (out / f"{i:04d}_{h:08x}.bin").write_bytes(data)
            rows.append((i, f"{h:08x}", es[i][1], es[i][2] - es[i][1], used, es[i][3], len(data), data[:4].hex()))
            if data[:4] != b"BNRP":
                blobs.append(data)
    names = find_names(blobs, {e[0] for e in es})
    lines = ["\t".join(map(str, r + (names.get(es[r[0]][0], ""),))) for r in rows]
    (out.parent / "brp.tsv").write_text("idx\thash\toff\tslot\tused\ttype\tsize\tmagic\tname\n" + "\n".join(lines) +
                                        "\n", encoding="utf-8")
    print(len(rows), "entries,", len(names), "named")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "work" / "unpacked" / "brp")
