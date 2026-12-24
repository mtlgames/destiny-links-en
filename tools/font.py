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


def listed(d, code):
    """Glyph index of a character of the font's last map, a list of (code, glyph) pairs."""
    p = d.index(struct.pack("<HHI", 0, 0xFFFF, 2)) + 12
    pairs = struct.iter_unpack("<HH", d[p + 2:p + 2 + 4 * struct.unpack_from("<H", d, p)[0]])
    return next(g for c, g in pairs if c == code)


def proportional(d):
    """`d` with each ASCII glyph flush left and one pixel of space after it. The ink stays as drawn."""
    d = bytearray(d)
    table, chars = widths(d)
    # The game's j hooks 3 px to the left, on the baseline: "Sandjaw" read as "Sand.jaw". This one ends like the y.
    q = d.index(b"PLGC")
    cw, _, size = struct.unpack_from("<BBH", d, q + 8)
    rows = ["", "001", "", *["001"] * 7, "110"]
    bits = "".join(r.ljust(cw, "0") for r in rows).ljust(size * 8, "0")
    d[q + 16 + chars["j"] * size:q + 16 + (chars["j"] + 1) * size] = int(bits, 2).to_bytes(size, "big")
    struct.pack_into("<bBb", d, table + 3 * chars["j"], 0, 3, 4)
    for c, g in chars.items():
        _, ink, _ = struct.unpack_from("<bBb", d, table + 3 * g)
        struct.pack_into("<bBb", d, table + 3 * g, 0, ink, ink + 1 if ink else SPACE)
    # The full-width brackets ＜ ＞ (81 83, 81 84): 3 px to the word on both sides, as at 2 px their outlines run together.
    struct.pack_into("<bBb", d, table + 3 * listed(d, 0x8183), 0, 9, 12)
    struct.pack_into("<bBb", d, table + 3 * listed(d, 0x8184), 2, 9, 12)
    # The name keyboard types full-width letters: draw them with the ASCII glyphs, so a name looks like the text around it.
    at = d.index(struct.pack("<HHI", 0x824F, 0x829A, 1)) + 12  # the character map from full-width 0 to z
    for full, half in ((0x8260, "A"), (0x8281, "a")):
        for i in range(26):
            struct.pack_into("<H", d, at + 2 * (full + i - 0x824F), chars[chr(ord(half) + i)])
    return bytes(d)


def advances(d):
    """{character: advance in px} as the font in `d` has them."""
    table, chars = widths(d)
    return {c: struct.unpack_from("<bBb", d, table + 3 * g)[2] for c, g in chars.items()}
