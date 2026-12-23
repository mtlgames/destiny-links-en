"""mess.py: parser for the MESSDATAINFO text blocks inside <INF (.bxi) files. Format notes: docs/re/text.md."""
import re
import struct
from typing import NamedTuple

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


def strings(block):
    return [(i, string_at(block.body, o)) for i, o in zip(block.ids, block.offsets)]
