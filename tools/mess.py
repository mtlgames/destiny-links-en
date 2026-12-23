"""mess.py: reads and writes the MESSDATAINFO text blocks inside <INF (.bxi) files. Format notes: docs/re/text.md."""
import re
import struct
from concurrent.futures import ProcessPoolExecutor
from typing import NamedTuple

import brp

END_RECORD = re.compile(rb"(</></></>)#*")
BLOCK = re.compile(rb"<CLASSNAME>MESSDATAINFO</><INFONAME>([^<]+)</><COUNT>(\d+)</>")
PART = re.compile(rb"#*<IMPORT><ID>(LIST|OFFSET|MESS)</><SIZE>(\d+)</><DATA>")
END = b"\x81\x97"  # full-width @


class Block(NamedTuple):
    name: str
    ids: tuple      # global string ids, u16
    offsets: tuple  # u16 into body; ids with the same text share one offset
    body: bytes
    spans: dict     # part -> (start, size) in the file


def blocks(d):
    """Every text block of one decompressed .bxi file."""
    for m in BLOCK.finditer(d):
        n, p, spans = int(m.group(2)), m.end(), {}
        for want in (b"LIST", b"OFFSET", b"MESS"):
            t = PART.match(d, p)
            if not t or t.group(1) != want:
                raise ValueError(f"{m.group(1)}: expected {want} at {p:#x}")
            start = -(-t.end() // 32) * 32  # payloads start on a 32-byte boundary
            size = int(t.group(2))
            if d[start + size:start + size + 6] != b"</></>":
                raise ValueError(f"{m.group(1)}: {want} is not closed at {start + size:#x}")
            spans[want.decode()] = (start, size)
            p = start + size + 6
        part = {k: d[s:s + z] for k, (s, z) in spans.items()}
        yield Block(m.group(1).decode(), struct.unpack(f"<{n}H", part["LIST"]),
                    struct.unpack(f"<{n}H", part["OFFSET"]), part["MESS"], spans)


def string_at(body, off):
    """Raw bytes from off up to, not including, the end code. Walks whole characters: 81 97 can straddle two."""
    p = off
    while body[p:p + 2] != END:
        if p >= len(body):
            raise ValueError(f"no end code after {off:#x}")
        p += 2 if 0x81 <= body[p] <= 0x9F or body[p] >= 0xE0 else 1
    return body[off:p]


def strings(block, unit=1):
    """[(id, raw text)]; unit as in pack()."""
    return [(i, string_at(block.body, o * unit)) for i, o in zip(block.ids, block.offsets)]


def files(archive):
    """(path hash, unpacked data) of every .bxi entry in files.brp that holds text blocks."""
    jobs = [(h, archive[off:end], kind, size) for h, off, end, kind, size in brp.entries(archive)
            if b"<INF" in archive[off:off + 9]]  # both LZ and stored entries show their first 4 bytes literally
    with ProcessPoolExecutor(6) as ex:
        for h, data, _ in ex.map(brp.unpack_one, jobs, chunksize=32):
            if data[:4] == b"<INF" and BLOCK.search(data):
                yield h, data


# The script's text format: cp932, with a page break as {page}, a line break as \n, and any character Python would encode
# differently (the FAxx macros) as its raw code {FA80}.
PAGE = b"\x81\x94"  # full-width #
CODE = re.compile(r"\{(page|[0-9A-F]{4})\}|\n")


def decode(raw):
    out, p = [], 0
    while p < len(raw):
        n = 2 if 0x81 <= raw[p] <= 0x9F or raw[p] >= 0xE0 else 1
        c = raw[p:p + n]
        if raw[p:p + 2] == b"\r\n":
            out.append("\n")
            n = 2
        elif c == PAGE:
            out.append("{page}")
        else:
            s = c.decode("cp932", "replace")
            if len(c) == 1 and (not 0x20 <= c[0] < 0x7F or c in b"{}"):
                raise ValueError(f"unknown byte {c.hex()} at {p:#x} of {raw!r}")
            if s.encode("cp932", "replace") != c:
                s = f"{{{c.hex().upper()}}}"
            out.append(s)
        p += n
    return "".join(out)


def encode(s):
    def plain(t):
        raw = t.encode("cp932")  # raises on a character the encoding does not have
        if any(c in t for c in "{}＃＠\r\t"):
            raise ValueError(f"stray code character in {s!r}")
        return raw
    out, p = [], 0
    for m in CODE.finditer(s):
        out.append(plain(s[p:m.start()]))
        out.append(b"\r\n" if m[0] == "\n" else PAGE if m[1] == "page" else bytes.fromhex(m[1]))
        p = m.end()
    return b"".join(out) + plain(s[p:])


def pack(name, ids, texts, unit=1):
    """The OFFSET and MESS payloads as the game's own tool laid them out: in id order, equal texts stored once.
    unit=4 is for the game with its lookup patched to count offsets in 4-byte steps (build.py), so a block holds 256 KB."""
    seen, offsets, body = {}, [], bytearray()
    for i in ids:
        raw = texts[i]
        if raw not in seen:
            body += b"\0" * (-len(body) % unit)
            seen[raw] = len(body) // unit
            body += raw + END
        offsets.append(seen[raw])
    if max(offsets, default=0) > 0xFFFF:
        raise ValueError(f"block {name}: {len(body)} bytes of text, an offset passes {64 * unit} KB")
    return struct.pack(f"<{len(offsets)}H", *offsets), bytes(body)


def replace(d, texts, unit=1):
    """The .bxi `d` with every text block rebuilt from texts = {id: raw bytes}."""
    out, done = [], 0
    for b in blocks(d):
        offsets, body = pack(b.name, b.ids, texts, unit)
        o, _ = b.spans["OFFSET"]
        start, size = b.spans["MESS"]
        out += [d[done:o], offsets]
        done = start + size
        if len(body) == size:
            out += [d[o + len(offsets):start], body]
            continue
        head = re.sub(rb"<SIZE>\d+</><DATA>", b"<SIZE>%d</><DATA>" % len(body),
                      d[o + len(offsets):d.index(b"<DATA>", o + len(offsets)) + 6])
        out.append(head)
        out.append(b"#" * (-sum(map(len, out)) % 32) + body)
        tail = END_RECORD.match(d, done)
        done = tail.end()
        out.append(tail[1])
        # Later payloads sit on 32-byte boundaries of the file, so everything after this block moves by whole 32s.
        out.append(b"#" * ((done - sum(map(len, out))) % 32))
    return b"".join(out + [d[done:]])
