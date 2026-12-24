"""gfxtext.py: redraws Japanese lettering in the game's pictures from gfx/*.tsv and puts the pixels back into their tiles.

    python -X utf8 tools/gfxtext.py show PACK:PICTURE [CELL] [--zoom N] [--out PNG]   a picture with pixel rulers, its
                                                    palette index statistics, and which tile sheet it is drawn from
    python -X utf8 tools/gfxtext.py draw GROUP [--zoom N]    gfx/GROUP.tsv: draw, check, and write JP beside EN sheets to
                                                    work/gfx/out/GROUP/; exit 1 on any problem
    python -X utf8 tools/gfxtext.py index PACK:PICTURE CELL x y w h     palette indices of a part, as text

gfx/GROUP.tsv, one label a row (# starts a comment):
    pictures    PACK:PICTURE, several copies separated by spaces (PACK = directory, PICTURE = entry.NCER / .NSCR / .NCGR)
    cells       cell numbers with this label: 0 | 0,2,5 | * ; a screen or sheet is cell 0. An .NCGR can name the layout
                it is shown with: PACK:SHEET.NCGR@PACK:LAYOUT.NCER
    x y w h     the part of the cell to clear and draw in
    back        how to clear it: an index | row, right (each row takes the pixel left, or right, of the part) | col (each column takes the
                pixel above it) | keep | x+N / x-N / y+N / y-N (copy the pixels N to that side)
                BACK^N: the original's pixels of index N (a strike-through) stay on top of the words
                shared: draws nothing; says that these cells are cut from a picture drawn in another row (the letters of a
                banner, which fly in one by one), so their change is expected. x y w h, style and text are then -
    style       a row of gfx/styles.tsv
    align       l c r, and an optional pixel nudge: c+1,-2
    text        the English; / starts a new line, _ is a narrow space (where a glow breaks between two words)

gfx/styles.tsv and gfx/styles_GROUP.tsv: name, font (a file in fonts/, or `game` for the game's own), size px, xscale %, fill (palette index, or
several from top to bottom: 3,3,4,5), outlines (from the inside out, e.g. 1,1,15; - for none), shadow (dx:dy:index or -).

Every picture that shares a changed tile is drawn again: a pixel that changed outside the rows' parts is an error.
"""
import argparse
import functools
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import brp
import gfx

ROOT = Path(__file__).resolve().parents[1]
GFX, FONTS = ROOT / "gfx", ROOT / "fonts"
UNPACKED = ROOT / "work" / "unpacked"
KEYS = ("integrate.nrp", "_once.nrp")


class Pack:
    """One directory's packs: pictures, and tile sheets whose pixels can be changed."""

    def __init__(self, name, read):
        self.name, self.files, self.home = name, {}, {}
        last = name.rpartition("/")[2]
        for key in (*KEYS, f"{last}.nrp", f"{last}_once.nrp"):
            path = f"{name}/{key}"
            data = read(path)
            if data:
                for nm, f in brp.nrp_entries(data):
                    self.files[nm] = f
                    self.home[nm] = path
        if not self.files:
            raise KeyError(f"no pack {name}")
        self.sheets = {nm: self.sheet(f) for nm, f in self.files.items() if f[:4] == b"RGCN"}
        self.first = {nm: s[0].copy() for nm, s in self.sheets.items()}

    @staticmethod
    def sheet(f):
        b, *rest = gfx.tiles(f)
        return [b.copy(), *rest]

    def sheet_of(self, picture):
        if picture in self.sheets:
            return picture
        return gfx.pick(picture, self.sheets)

    def palette_of(self, picture):
        pals = [nm for nm, f in self.files.items() if f[:4] == b"RLCN"]
        p = gfx.pick(picture, pals)
        return gfx.palette(self.files[p]) if p else None

    def changed(self):
        """{pack path: new bytes}"""
        out = {}
        for path in {self.home[nm] for nm, s in self.sheets.items() if (s[0] != self.first[nm]).any()}:
            files = []
            for nm in [n for n in self.files if self.home[n] == path]:
                f = self.files[nm]
                if nm in self.sheets and (self.sheets[nm][0] != self.first[nm]).any():
                    f = self.encode(f, self.sheets[nm])
                files.append((nm, f))
            out[path] = brp.nrp_pack(files)
        return out

    @staticmethod
    def encode(f, sheet):
        b, bpp = sheet[0], sheet[1]
        raw = b.astype(np.uint8) if bpp == 8 else (b[0::2] | b[1::2] << 4).astype(np.uint8)
        f = bytearray(f)
        p = struct.unpack_from("<H", f, 12)[0]
        while f[p:p + 4] != b"RAHC":
            p += struct.unpack_from("<I", f, p + 4)[0]
        off = p + 8 + struct.unpack_from("<I", f, p + 8 + 20)[0]
        f[off:off + len(raw)] = raw.tobytes()
        return bytes(f)


def layout_cells(cer, sheet, letters=False):
    """[(positions, palette rows)] per cell: for every pixel of the picture the index of its byte in the sheet, or -1.
    letters: the objects of a line overlap and fly in one by one, any of them on top: a pixel belongs to the rightmost
    object that covers it, and gfx/cards.tsv clears the right halves this leaves out."""
    b, bpp, _, _, _, linear = sheet
    s = gfx.section(cer, b"KBEC")
    n, attr, off, mapping = struct.unpack_from("<HHII", s, 0)
    step = 16 if attr & 1 else 8
    shift = mapping & 7 if mapping < 5 else 0
    # Some sheets are loaded behind another picture's tiles, and the numbers count from there: PLAYERLISTWIN starts at 32.
    ends = [((a2 & 1023) << shift) * (64 if not a0 & 0x2000 else 32)
            + int(np.prod(gfx.SHAPES.get((a0 >> 14, a1 >> 14), (8, 8))))
            for i in range(n) for cnt, _, oo in [struct.unpack_from("<HHI", s, off + i * step)]
            for k in range(cnt) for a0, a1, a2 in [struct.unpack_from("<HHH", s, off + n * step + oo + 6 * k)]]
    before = max(0, max(ends, default=0) - len(b)) // (64 << shift) * (64 << shift)
    out = []
    for i in range(n):
        cnt, _, oo = struct.unpack_from("<HHI", s, off + i * step)
        objs = []
        for k in range(cnt):
            a0, a1, a2 = struct.unpack_from("<HHH", s, off + n * step + oo + 6 * k)
            y, x = (a0 & 255) - (256 if a0 & 128 else 0), (a1 & 511) - (512 if a1 & 256 else 0)
            o = (x, y, *gfx.SHAPES.get((a0 >> 14, a1 >> 14), (8, 8)), a1 >> 12 & 3 if not a0 & 0x100 else 0,
                 a2 & 1023, a2 >> 12, bool(a0 & 0x2000))
            # Left out: a drop shadow, the same tiles again a few pixels off. It shows where the front copy is see-through,
            # so words drawn there would land in the wrong pixels of the tiles (TALKWIN).
            if not any(o[2:6] == f[2:6] and abs(x - f[0]) <= 4 and abs(y - f[1]) <= 4 for f in objs):
                objs.append(o)
        if not objs:
            out.append(None)
            continue
        x0, y0 = min(o[0] for o in objs), min(o[1] for o in objs)
        w, h = max(o[0] + o[2] for o in objs) - x0, max(o[1] + o[3] for o in objs) - y0
        pos, row = np.full((h, w), -1, np.int64), np.zeros((h, w), np.int64)
        for x, y, ow, oh, flip, tile, pl, eight in sorted(objs) if letters else reversed(objs):
            start = (tile << shift) * (64 if not eight else 32) - before
            if start < 0:
                continue
            p = np.arange(start, start + ow * oh)
            p = p.reshape(oh, ow) if linear else \
                p.reshape(oh // 8, ow // 8, 8, 8).transpose(0, 2, 1, 3).reshape(oh, ow)
            p = p[:, ::-1] if flip & 1 else p
            p = p[::-1] if flip & 2 else p
            here = pos[y - y0:y - y0 + oh, x - x0:x - x0 + ow]
            rows = row[y - y0:y - y0 + oh, x - x0:x - x0 + ow]
            top = (b[p] > 0) | (here < 0) | letters  # a see-through pixel shows the object below it
            here[top], rows[top] = p[top], 0 if eight else pl
        out.append((pos, row))
    return out


def layout_screen(scr, sheet):
    b, bpp = sheet[0], sheet[1]
    s = gfx.section(scr, b"NRCS")
    w, h, _, size = struct.unpack_from("<HHII", s, 0)
    m = np.frombuffer(s[12:12 + size // 2 * 2], "<u2")
    pos, row = np.full((h, w), -1, np.int64), np.zeros((h, w), np.int64)
    big = w > 256 or h > 256
    for i, e in enumerate(m[:w * h // 64].tolist()):
        block, r = divmod(i, 1024) if big else (0, i)
        across = max(1, w // 256)
        x, y = (r % 32 + 32 * (block % across), r // 32 + 32 * (block // across)) if big else (r % (w // 8), r // (w // 8))
        n = e & 1023
        if (n + 1) * 64 > len(b) or y * 8 >= h or x * 8 >= w:
            continue
        p = np.arange(n * 64, n * 64 + 64).reshape(8, 8)
        p = p[:, ::-1] if e & 0x400 else p
        p = p[::-1] if e & 0x800 else p
        pos[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = p
        row[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = e >> 12 if bpp == 4 else 0
    return [(pos, row)]


def layout_sheet(sheet):
    b, _, tw, _, _, linear = sheet
    w = max(1, min(tw if 0 < tw < 0xFFFF else 16, 64))
    n = len(b) // 64 // w * w
    p = np.arange(n * 64)
    h = n // w
    p = p.reshape(h * 8, w * 8) if linear else p.reshape(h, w, 8, 8).transpose(0, 2, 1, 3).reshape(h * 8, w * 8)
    return [(p, np.zeros_like(p))]


class Packs:
    """All packs a run touches; read(path) gives an unpacked archive entry or None."""

    def __init__(self, read):
        self.read, self.open = read, {}

    def pack(self, name):
        if name not in self.open:
            self.open[name] = Pack(name, self.read)
        return self.open[name]

    def layout(self, picture):
        """(pack, sheet name, [cells]) of PACK:PICTURE[@PACK:LAYOUT]"""
        picture, _, other = picture.partition("@")
        name, _, nm = picture.partition(":")
        pack = self.pack(name)
        sheet = pack.sheet_of(nm)
        if sheet is None:
            raise KeyError(f"{picture}: no tiles")
        s = pack.sheets[sheet]
        # The layout is worked out on the tiles as they were: drawing must not change which object is on top.
        s = [pack.first[sheet], *s[1:]]
        if other:
            oname, _, onm = other.partition(":")
            f = self.pack(oname).files[onm]
        elif nm in pack.sheets:
            return pack, sheet, layout_sheet(s)
        else:
            f = pack.files[nm]
        return pack, sheet, layout_cells(f, s, nm == "AREANAME.NCER") if f[:4] == b"RECN" else layout_screen(f, s)

    def changed(self):
        out = {}
        for p in self.open.values():
            out |= p.changed()
        return out


def disk(path):
    f = UNPACKED / "brp.tsv"
    hashes = disk.table if hasattr(disk, "table") else None
    if hashes is None:
        hashes = disk.table = {r[1]: r[0] for r in (ln.split("\t") for ln in f.read_text(encoding="utf-8").splitlines()[1:])}
    h = f"{brp.name_hash(path):08x}"
    return (UNPACKED / "brp" / f"{int(hashes[h]):04d}_{h}.bin").read_bytes() if h in hashes else None


def pixels(b, pos):
    return np.where(pos >= 0, b[np.maximum(pos, 0)], 0)


def colours(pack, picture, idx, row, bpp):
    """RGB preview; grey steps when the file's palette is a placeholder."""
    pal = pack.palette_of(picture)
    grey = np.stack([np.arange(256) * 17 % 256] * 3, -1).astype(np.uint8)
    if pal is not None:
        rgb = pal[(idx + (16 * row if bpp == 4 else 0)) % len(pal)]
        img = np.where((idx > 0)[..., None], rgb, 128).astype(np.uint8)
        if not gfx.too_flat(img):
            return img
    return np.where((idx > 0)[..., None], grey[idx % 256], np.array([90, 60, 120], np.uint8)).astype(np.uint8)


# ---- lettering ----

def table(path):
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip() and not line.startswith("#"):
            yield n, line.split("\t")


@functools.cache
def styles():
    out = {}
    for n, r in (row for p in sorted(GFX.glob("styles*.tsv")) for row in table(p)):
        if len(r) != 7 or r[0] in out:
            raise ValueError(f"styles line {n}: {r[0]}: a second style of that name, or not 7 columns")
        name, font, size, xs, fill, lines, shadow = r
        out[name] = (font, int(size), int(xs), [int(v) for v in fill.split(",")],
                     [] if lines == "-" else [int(v) for v in lines.split(",")],
                     None if shadow == "-" else tuple(int(v) for v in shadow.split(":")))
    return out


@functools.cache
def game_font():
    """{char: (mask 11x11, advance)} of the game's own font, spaced as the build spaces it."""
    import font
    d = font.proportional(disk(font.ENTRY))
    table_, chars = font.widths(d)
    q = d.index(b"PLGC")
    cw, ch, size = struct.unpack_from("<BBH", d, q + 8)
    out = {}
    for c, g in chars.items():
        bits = np.unpackbits(np.frombuffer(d[q + 16 + g * size:q + 16 + (g + 1) * size], np.uint8))[:cw * ch]
        out[c] = bits.reshape(ch, cw).astype(bool), struct.unpack_from("<bBb", d, table_ + 3 * g)[2]
    return out


def line_mask(text, font, size, xscale):
    """Ink of one line, cropped to its columns but with the font's full height, so that lines share a baseline."""
    if font == "game":
        glyphs = game_font()
        m = np.concatenate([np.pad(glyphs[c][0], ((0, 0), (0, 4)))[:, :glyphs[c][1]] for c in text], 1)
        if size == 22:
            m = m.repeat(2, 0).repeat(2, 1)
    else:
        text = text.replace("_", "\u2005")
        f = ImageFont.truetype(str(FONTS / font), size)
        up, down = f.getmetrics()
        k = 4  # drawn four times as big, shrunk, then cut at half ink
        big = ImageFont.truetype(str(FONTS / font), size * k)
        w = int(big.getlength(text)) + 8 * k
        im = Image.new("L", (w, (up + down) * k), 0)
        ImageDraw.Draw(im).text((4 * k, 0), text, 255, font=big)
        im = im.resize((max(1, w * xscale // 100 // k), up + down), Image.Resampling.BOX)
        m = np.asarray(im) > 115
    cols = np.flatnonzero(m.any(0))
    return m[:, cols[0]:cols[-1] + 1] if len(cols) else m[:, :1]


def grow(m):
    p = np.pad(m, 1)
    out = p.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            out |= np.roll(p, (dy, dx), (0, 1))
    return out[1:-1, 1:-1]


def lettering(text, style, w, h, align):
    """w x h array of palette indices, -1 where nothing is drawn, and whether it was too big."""
    font, size, xscale, fill, outlines, shadow = styles()[style]
    edge = len(outlines)
    rows = [line_mask(t.strip(), font, size, xscale) for t in text.split("/")]
    ink = np.flatnonzero(np.any([m.any(1) for m in rows], 0))
    rows = [m[ink[0]:ink[-1] + 1] for m in rows]  # the same cut for each line keeps their baselines
    gap = max(1, edge)
    tall = sum(m.shape[0] for m in rows) + gap * (len(rows) - 1)
    side, _, nudge = align[0], None, align[1:]
    dx, dy = (int(v) for v in nudge.split(",")) if nudge else (0, 0)
    wide = max(m.shape[1] for m in rows)
    small = wide + 2 * edge <= w and tall + 2 * edge <= h
    pad = 64
    mask = np.zeros((h + 2 * pad, w + 2 * pad + wide), bool)
    shade = np.zeros(mask.shape, np.int64)
    y = pad + (h - tall) // 2 + dy
    for m in rows:
        x = pad + dx + (edge if side == "l" else w - edge - m.shape[1] if side == "r" else (w - m.shape[1]) // 2)
        mask[y:y + m.shape[0], x:x + m.shape[1]] |= m
        shade[y:y + m.shape[0]] = np.array(fill)[np.arange(m.shape[0]) * len(fill) // m.shape[0]][:, None]
        y += m.shape[0] + gap
    out = np.full(mask.shape, -1, np.int64)
    rings, cur = [], mask
    for o in outlines:
        nxt = grow(cur)
        rings.append((nxt & ~cur, o))
        cur = nxt
    if shadow:
        sx, sy, si = shadow
        out[np.roll(cur, (sy, sx), (0, 1))] = si
    for ring, o in rings:
        out[ring] = o
    out[mask] = shade[mask]
    inside = out[pad:pad + h, pad:pad + w]
    cut = (out >= 0).sum() != (inside >= 0).sum()
    return inside, not small or cut


def background(img, x, y, w, h, back):
    part = img[y:y + h, x:x + w]
    if back == "keep":
        return part.copy()
    if back == "row":
        return np.repeat(img[y:y + h, x - 1:x], w, 1)
    if back == "right":
        return np.repeat(img[y:y + h, x + w:x + w + 1], w, 1)
    if back == "col":
        return np.repeat(img[y - 1:y, x:x + w], h, 0)
    if back[0] in "xy":
        n = int(back[1:])
        dx, dy = (n, 0) if back[0] == "x" else (0, n)
        return img[y + dy:y + dy + h, x + dx:x + dx + w].copy()
    return np.full((h, w), int(back))


def rows_of(group):
    out = []
    for n, line in enumerate((GFX / f"{group}.tsv").read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("#") and "\t" in line:  # its label would stay Japanese without a word
            raise ValueError(f"{group}.tsv:{n}: a row behind a #, probably glued to the comment above it")
    for n, r in table(GFX / f"{group}.tsv"):
        if len(r) != 9:
            raise ValueError(f"{group}.tsv:{n}: {len(r)} columns, 9 expected")
        pics, cells, x, y, w, h, back, style, last = r
        align, _, text = last.partition(" ")
        x, y, w, h = (0 if v == "-" else int(v) for v in (x, y, w, h))
        out.append((n, pics.split(), cells, x, y, w, h, back, style, align, "" if back == "shared" else text))
    return out


def draw(packs, group):
    """Draws a group into the packs' sheets. Returns (problems, {picture: [(cell, rect)]})."""
    bad, touched, wanted = [], {}, {}
    for n, pics, cells, x, y, w, h, back, style, align, text in rows_of(group):
        at = f"{group}.tsv:{n}"
        if text and style not in styles():
            bad.append(f"{at}: no style {style}")
            continue
        for pic in pics:
            pack, sheet, cl = packs.layout(pic)
            b, orig, bpp = pack.sheets[sheet][0], pack.first[sheet], pack.sheets[sheet][1]
            for c in range(len(cl)) if cells == "*" else map(int, cells.split(",")):
                if cells == "*" and cl[c] is None:
                    continue
                if c >= len(cl) or cl[c] is None:
                    bad.append(f"{at}: {pic} has no cell {c}")
                    continue
                pos = cl[c][0]
                if back == "shared":
                    touched.setdefault(pic, []).append((c, (0, 0, pos.shape[1], pos.shape[0])))
                    continue
                if x < 0 or y < 0 or x + w > pos.shape[1] or y + h > pos.shape[0]:
                    bad.append(f"{at}: the part leaves {pic} cell {c}, {pos.shape[1]}x{pos.shape[0]}")
                    continue
                fill, _, top = back.partition("^")  # 5^1: index 1 of the original stays on top of the words
                new = background(pixels(orig, pos) if fill != "keep" else pixels(b, pos), x, y, w, h, fill)
                if text:
                    ink, big = lettering(text, style, w, h, align)
                    if big:
                        bad.append(f"{at}: {text!r} is bigger than {w}x{h}")
                    new = np.where(ink >= 0, ink, new)
                if top:
                    new[pixels(orig, pos)[y:y + h, x:x + w] == int(top)] = int(top)
                if new.max() >= 1 << bpp:
                    bad.append(f"{at}: palette index {new.max()} in a {bpp}-bit sheet")
                part = pos[y:y + h, x:x + w]
                lost = (part < 0) & (new > 0)
                if lost.any():
                    bad.append(f"{at}: {lost.sum()} pixels fall where {pic} cell {c} has no tiles")
                want = wanted.setdefault((pack.name, sheet), {})
                clash = 0
                for p, v in zip(part[part >= 0].tolist(), new[part >= 0].tolist()):
                    if want.setdefault(p, (v, at))[0] != v:
                        clash += fill != "keep"
                        want[p] = (v, at)
                if clash:
                    bad.append(f"{at}: {clash} pixels of {pic} cell {c} are wanted twice, with different colours")
                b[part[part >= 0]] = new[part >= 0]
                touched.setdefault(pic, []).append((c, (x, y, w, h)))
    return bad, touched


def spill(packs, touched):
    """Changed pixels outside the declared parts, in every picture that uses a changed sheet."""
    bad = []
    for name in {p.partition("@")[0].partition(":")[0] for p in touched}:
        pack = packs.pack(name)
        for nm, f in pack.files.items():
            if f[:4] not in (b"RECN", b"RCSN"):
                continue
            pic = f"{name}:{nm}"
            sheet = pack.sheet_of(nm)
            if sheet is None or not (pack.sheets[sheet][0] != pack.first[sheet]).any():
                continue
            try:
                _, _, cl = packs.layout(pic)
            except IndexError:  # tile numbers past the sheet: the digits (NUMBER_*.NCER) use another pack's sheet
                continue
            for c, lay in enumerate(cl):
                if lay is None:
                    continue
                diff = pixels(pack.sheets[sheet][0], lay[0]) != pixels(pack.first[sheet], lay[0])
                for cc, (x, y, w, h) in touched.get(pic, []):
                    if cc == c:
                        diff[y:y + h, x:x + w] = False
                if diff.any():
                    ys, xs = np.nonzero(diff)
                    bad.append(f"{pic} cell {c}: {diff.sum()} pixels changed outside the parts, x {xs.min()}-{xs.max()} "
                               f"y {ys.min()}-{ys.max()} (tiles shared with a redrawn part)")
    return bad


def groups():
    return sorted(p.stem for p in GFX.glob("*.tsv") if not p.stem.startswith("styles"))


def edits(read):
    """{path in files.brp: new bytes} for every group; read(path) gives the unpacked entry or None."""
    packs, bad = Packs(read), []
    touched = {}
    for g in groups():
        b, t = draw(packs, g)
        bad += b
        for k, v in t.items():
            touched.setdefault(k, []).extend(v)
    bad += spill(packs, touched)
    if bad:
        raise ValueError("gfx: " + "; ".join(bad[:9]))
    return packs.changed()


# ---- command line ----

def ruler(img, zoom):
    """The picture enlarged, with a tick every 8 px and a number every 16."""
    h, w = img.shape[:2]
    out = Image.new("RGB", (w * zoom + 24, h * zoom + 14), (20, 20, 40))
    out.paste(Image.fromarray(img).resize((w * zoom, h * zoom), 0), (24, 14))
    d = ImageDraw.Draw(out)
    for x in range(0, w, 8):
        d.line((24 + x * zoom, 10, 24 + x * zoom, 13), fill=(255, 255, 0))
        if x % 16 == 0:
            d.text((24 + x * zoom, 0), str(x), fill=(255, 255, 0))
    for y in range(0, h, 8):
        d.line((20, 14 + y * zoom, 23, 14 + y * zoom), fill=(255, 255, 0))
        if y % 16 == 0:
            d.text((0, 14 + y * zoom - 4), str(y), fill=(255, 255, 0))
    return out


def stack(images, width=1500):
    rows, cur, cw = [], [], 0
    for im in images:
        if cur and cw + im.width + 8 > width:
            rows.append(cur)
            cur, cw = [], 0
        cur.append(im)
        cw += im.width + 8
    rows.append(cur)
    out = Image.new("RGB", (max(sum(i.width + 8 for i in r) for r in rows), sum(max(i.height for i in r) + 8 for r in rows)))
    y = 0
    for r in rows:
        x = 0
        for im in r:
            out.paste(im, (x, y))
            x += im.width + 8
        y += max(i.height for i in r) + 8
    return out


def view(packs, pic, c, original=False):
    pack, sheet, cl = packs.layout(pic)
    pos, row = cl[c]
    b = pack.first[sheet] if original else pack.sheets[sheet][0]
    return colours(pack, pic.partition("@")[0].partition(":")[2], pixels(b, pos), row, pack.sheets[sheet][1])


def cmd_show(a):
    packs = Packs(disk)
    pack, sheet, cl = packs.layout(a.picture)
    print(f"{a.picture}: {len(cl)} cells, tiles {sheet}, {pack.sheets[sheet][1]} bits")
    ims = []
    for c, lay in enumerate(cl):
        if lay is None or a.cell not in (None, c):
            continue
        idx = pixels(pack.sheets[sheet][0], lay[0])
        n = np.bincount(idx.reshape(-1))
        print(f"cell {c}: {idx.shape[1]}x{idx.shape[0]}, palette rows {sorted(set(lay[1].reshape(-1).tolist()))}, "
              f"index:pixels {' '.join(f'{i}:{v}' for i, v in enumerate(n) if v)}")
        ims.append(ruler(view(packs, a.picture, c), a.zoom))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    stack(ims).save(out)
    print(out)


def cmd_index(a):
    pack, sheet, cl = Packs(disk).layout(a.picture)
    idx = pixels(pack.sheets[sheet][0], cl[a.cell][0])[a.y:a.y + a.h, a.x:a.x + a.w]
    print("\n".join("".join("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"[min(v, 35)] for v in r) for r in idx.tolist()))


def cmd_draw(a):
    packs = Packs(disk)
    bad, touched = draw(packs, a.group)
    bad += spill(packs, touched)
    out = ROOT / "work" / "gfx" / "out" / a.group
    out.mkdir(parents=True, exist_ok=True)
    for pic, parts in touched.items():
        ims = []
        for c in sorted({c for c, _ in parts}):
            pair = [ruler(view(packs, pic, c, o), a.zoom) for o in (True, False)]
            both = Image.new("RGB", (pair[0].width, pair[0].height * 2 + 4), (255, 0, 0))
            both.paste(pair[0], (0, 0))
            both.paste(pair[1], (0, pair[0].height + 4))
            ims.append(both)
        png = out / (pic.partition("@")[0].replace("/", "-").replace(":", "_").replace(".", "_") + ".png")
        stack(ims).save(png)
        print(png)
    print(*bad, f"{len(bad)} problems", sep="\n")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show")
    s.add_argument("picture")
    s.add_argument("cell", nargs="?", type=int)
    s.add_argument("--zoom", type=int, default=3)
    s.add_argument("--out", default=str(ROOT / "work" / "gfx" / "show.png"))
    d = sub.add_parser("draw")
    d.add_argument("group")
    d.add_argument("--zoom", type=int, default=3)
    i = sub.add_parser("index")
    i.add_argument("picture")
    for v in ("cell", "x", "y", "w", "h"):
        i.add_argument(v, type=int)
    a = ap.parse_args()
    return {"show": cmd_show, "draw": cmd_draw, "index": cmd_index}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
