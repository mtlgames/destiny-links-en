"""font.py: the game's one font (NFTR in system/common/INTEGRATE.bxi) made proportional for ASCII. Notes: docs/re/text.md."""
import struct

ENTRY = "system/common/INTEGRATE.bxi"
SPACE = 3  # advance of the space, px


def widths(d):
    """(file offset of the width table, {character: glyph index}) for the ASCII block of the font inside `d`."""
    p = d.index(b"RTFN")
    hs, nb = struct.unpack_from("<HH", d, p + 12)
    q, table, chars = p + hs, None, {}
    for _ in range(nb):
        tag, size = d[q:q + 4], struct.unpack_from("<I", d, q + 4)[0]
        if tag == b"HDWC":
            table = q + 16
        elif tag == b"PAMC":
            first, last, kind = struct.unpack_from("<HHI", d, q + 8)
            if first == 0x20 and kind == 0:
                base = struct.unpack_from("<H", d, q + 20)[0]
                chars = {chr(c): base + c - first for c in range(first, last + 1)}
        q += size
    return table, chars


def proportional(d):
    """`d` with each ASCII glyph flush left and one pixel of space after it. The ink stays as drawn."""
    d = bytearray(d)
    table, chars = widths(d)
    for c, g in chars.items():
        _, ink, _ = struct.unpack_from("<bBb", d, table + 3 * g)
        struct.pack_into("<bBb", d, table + 3 * g, 0, ink, ink + 1 if ink else SPACE)
    return bytes(d)


def advances(d):
    """{character: advance in px} as the font in `d` has them."""
    table, chars = widths(d)
    return {c: struct.unpack_from("<bBb", d, table + 3 * g)[2] for c, g in chars.items()}
