"""brp.py: reader for files.brp, the game's one big archive (magic BNRP). Format notes: docs/re/archive.md.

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
