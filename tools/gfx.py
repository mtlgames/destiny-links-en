"""gfx.py: render every NITRO graphic in the unpacked archive to PNG, once per distinct picture.

    python -X utf8 tools/gfx.py [OUTDIR [PREFIX]]    default work/gfx/all; needs work/unpacked/brp (tools/brp.py)

Per pack: NSCR screens drawn with their tiles, NCER cells drawn from OBJ tiles, and any tile sheet used by neither.
index.tsv maps each PNG to the pack entries (archive index:name) that hold it.
"""
import collections
import hashlib
import io
import re
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ONLY = sys.argv[2] if len(sys.argv) > 2 else ""  # directory prefix, e.g. stageinfo/
SHAPES = {(0, 0): (8, 8), (0, 1): (16, 16), (0, 2): (32, 32), (0, 3): (64, 64),
          (1, 0): (16, 8), (1, 1): (32, 8), (1, 2): (32, 16), (1, 3): (64, 32),
          (2, 0): (8, 16), (2, 1): (8, 32), (2, 2): (16, 32), (2, 3): (32, 64)}


def pack_entries(d):
    """[(name, bytes)] of a nested, named BNRP pack."""
    n = struct.unpack_from("<I", d, 0x18)[0]
    names = d[0x1C:].split(b"\0", n)[:n]
    ac = 0x10 + struct.unpack_from("<I", d, 0x14)[0]
    offs = struct.unpack_from(f"<{n}I", d, ac + 12)
    sizes = struct.unpack_from(f"<{n}I", d, ac + 12 + 4 * n)
    # offsets count from the RBAC block
    return [(nm.decode("ascii"), d[ac + o:ac + o + (s >> 8 if s & 0xFF in (0x10, 0x11) else s)])
            for nm, o, s in zip(names, offs, sizes)]


def section(f, tag):
    p = struct.unpack_from("<H", f, 12)[0]
    for _ in range(struct.unpack_from("<H", f, 14)[0]):
        size = struct.unpack_from("<I", f, p + 4)[0]
        if f[p:p + 4] == tag:
            return f[p + 8:p + size]
        p += size
    return None


def palette(f):
    s = section(f, b"TTLP")
    size, off = struct.unpack_from("<II", s, 8)
    c = np.frombuffer(s[off:off + (len(s) - off) // 2 * 2], "<u2").astype(np.uint32)
    rgb = np.stack([(c >> sh & 31) * 255 // 31 for sh in (0, 5, 10)], -1).astype(np.uint8)
    out = np.zeros((max(256, len(rgb)), 3), np.uint8)
    out[:len(rgb)] = rgb
    return out


def tiles(f):
    """(pixels as [n, 8, 8] or a bitmap, bpp, w tiles, h tiles, mapping, linear)"""
    s = section(f, b"RAHC")
    h, w, fmt, mapping, linear, size, off = struct.unpack_from("<HHIIIII", s, 0)
    b = np.frombuffer(s[off:off + size], np.uint8)
    if fmt == 3:
        b = np.stack([b & 15, b >> 4], -1).reshape(-1)
    b = b[:len(b) // 64 * 64]
    return b, 4 if fmt == 3 else 8, w, h, mapping, linear & 0xFF


def draw_screen(scr, chars, pal):
    s = section(scr, b"NRCS")
    w, h, _, size = struct.unpack_from("<HHII", s, 0)
    b, bpp = chars[0], chars[1]
    t = b.reshape(-1, 8, 8)
    m = np.frombuffer(s[12:12 + size // 2 * 2], "<u2")
    img = np.full((h, w, 3), 128, np.uint8)
    for i, e in enumerate(m[:w * h // 64]):
        block, r = divmod(i, 1024) if w > 256 or h > 256 else (0, i)
        if w > 256 or h > 256:
            across = max(1, w // 256)
            x, y = r % 32 + 32 * (block % across), r // 32 + 32 * (block // across)
        else:
            x, y = r % (w // 8), r // (w // 8)
        n = e & 1023
        if n >= len(t) or y * 8 >= h or x * 8 >= w:
            continue
        px = t[n]
        px = px[:, ::-1] if e & 0x400 else px
        px = px[::-1] if e & 0x800 else px
        rgb = pal[(px + (16 * (e >> 12) if bpp == 4 else 0)) % len(pal)]
        img[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = np.where((px > 0)[..., None], rgb, 128)
    return img


def draw_cells(cer, chars, pal):
    s = section(cer, b"KBEC")
    n, attr, off, mapping = struct.unpack_from("<HHII", s, 0)
    b, bpp, tw, th, _, linear = chars
    step = 16 if attr & 1 else 8
    out = []
    for i in range(n):
        cnt, _, oo = struct.unpack_from("<HHI", s, off + i * step)
        base = off + n * step + oo
        objs = []
        for k in range(cnt):
            a0, a1, a2 = struct.unpack_from("<HHH", s, base + 6 * k)
            y, x = (a0 & 255) - (256 if a0 & 128 else 0), (a1 & 511) - (512 if a1 & 256 else 0)
            objs.append((x, y, *SHAPES.get((a0 >> 14, a1 >> 14), (8, 8)), a1 >> 12 & 3 if not a0 & 0x100 else 0,
                         a2 & 1023, a2 >> 12, bool(a0 & 0x2000)))
        if not objs:
            continue
        x0, y0 = min(o[0] for o in objs), min(o[1] for o in objs)
        w, h = max(o[0] + o[2] for o in objs) - x0, max(o[1] + o[3] for o in objs) - y0
        img = np.full((h, w, 3), 128, np.uint8)
        for x, y, ow, oh, flip, tile, pl, eight in reversed(objs):
            start = (tile << (mapping & 7 if mapping < 5 else 0)) * (32 if not eight else 32) * (2 if not eight else 1)
            px = b[start:start + ow * oh]
            if len(px) < ow * oh:
                continue
            px = px.reshape(oh, ow) if linear else \
                px.reshape(oh // 8, ow // 8, 8, 8).transpose(0, 2, 1, 3).reshape(oh, ow)
            px = px[:, ::-1] if flip & 1 else px
            px = px[::-1] if flip & 2 else px
            rgb = pal[(px + (0 if eight else 16 * pl)) % len(pal)]
            sl = img[y - y0:y - y0 + oh, x - x0:x - x0 + ow]
            sl[:] = np.where((px > 0)[..., None], rgb, sl)
        out.append(img)
    if not out:
        return None
    # one strip per cell bank, wrapped at 512 px
    rows, cur, cw = [], [], 0
    for im in out:
        if cur and cw + im.shape[1] + 2 > 512:
            rows.append(cur)
            cur, cw = [], 0
        cur.append(im)
        cw += im.shape[1] + 2
    rows.append(cur)
    width = max(sum(i.shape[1] + 2 for i in r) for r in rows)
    canvas = np.full((sum(max(i.shape[0] for i in r) + 2 for r in rows), width, 3), 40, np.uint8)
    y = 0
    for r in rows:
        x = 0
        for im in r:
            canvas[y:y + im.shape[0], x:x + im.shape[1]] = im
            x += im.shape[1] + 2
        y += max(i.shape[0] for i in r) + 2
    return canvas


def draw_sheet(chars, pal):
    b, bpp, tw, th, _, linear = chars
    w = tw if 0 < tw < 0xFFFF else 16
    w = max(1, min(w, 64))
    n = len(b) // 64
    h = -(-n // w)
    b = np.concatenate([b, np.zeros(w * h * 64 - len(b), np.uint8)])
    img = b.reshape(h * 8, w * 8) if linear else b.reshape(h, w, 8, 8).transpose(0, 2, 1, 3).reshape(h * 8, w * 8)
    row0 = pal[:16]
    if bpp == 4 and len({tuple(c) for c in row0}) < 3:
        return np.stack([img * 17] * 3, -1).astype(np.uint8)
    return pal[img % len(pal)]


def too_flat(img):
    """The palette in the file is a placeholder (filled at run time): drawn pixels nearly one shade, text invisible."""
    lum = img.astype(np.int32).sum(-1)
    drawn = lum[(lum != 384) & (lum != 120)]
    return drawn.size > 0 and drawn.std() < 40


def pick(want, have):
    """The entry whose stem matches best: same name, else longest shared prefix, else the only one."""
    def score(name):
        a, b = want.rsplit(".", 1)[0], name.rsplit(".", 1)[0].replace("_ONCE", "")
        k = 0
        while k < min(len(a), len(b)) and a[k] == b[k]:
            k += 1
        return (a == b, k)
    return max(have, key=score) if have else None


def render(group):
    """group: (directory, [pack paths]). A screen's tiles often sit in the sibling *_once.nrp pack."""
    idx, paths = group
    kind = collections.defaultdict(dict)
    for path in paths:
        for nm, f in pack_entries(path.read_bytes()):
            kind[f[:4]][nm] = f
    out = []
    grey = np.stack([np.arange(256) * 17 % 256] * 3, -1).astype(np.uint8)
    chars = {nm: tiles(f) for nm, f in kind[b"RGCN"].items()}
    pals = {nm: palette(f) for nm, f in kind[b"RLCN"].items()}
    used = set()
    for tag, fn in ((b"RCSN", draw_screen), (b"RECN", draw_cells)):
        for nm, f in kind[tag].items():
            c = pick(nm, chars)
            if c is None:
                out.append((idx, nm, None))
                continue
            used.add(c)
            p = pick(nm, pals)
            img = fn(f, chars[c], pals[p] if p else grey)
            if img is not None and p and too_flat(img):
                img = fn(f, chars[c], grey)
            if img is not None:
                out.append((idx, nm, img))
    for nm, c in chars.items():
        if nm not in used and len(c[0]):
            p = pick(nm, pals)
            img = draw_sheet(c, pals[p] if p else grey)
            out.append((idx, nm, draw_sheet(c, grey) if p and too_flat(img) else img))
    return out


def groups():
    """Packs by directory; a directory of many unrelated packs (enemy/, interface/) by stem without _once."""
    unp = ROOT / "work" / "unpacked"
    rows = [ln.split("\t") for ln in (unp / "brp.tsv").read_text(encoding="utf-8").splitlines()[1:]]
    out = collections.defaultdict(list)
    for r in rows:
        if r[7] == "424e5250":
            d, _, base = r[8].rpartition("/")
            stem = base.rsplit(".", 1)[0].replace("_once", "")
            key = d if d.count("/") >= 1 or stem in ("integrate", "") else f"{d}/{stem}"
            out[key].append(unp / "brp" / f"{int(r[0]):04d}_{r[1]}.bin")
    for r in rows:
        # A stage's tiles are in the tileset its DBSTAGEPARAM names in CHRGROUP (areaNgpNN, shipgpNN).
        if r[8].startswith("stageinfo/") and r[8].endswith("/INTEGRATE.bxi"):
            m = re.search(rb"\0((?:area\d+|ship)gp\d+)\0", (unp / "brp" / f"{int(r[0]):04d}_{r[1]}.bin").read_bytes())
            if m:
                stage = r[8].rsplit("/", 1)[0]
                out[stage] = out["stagechrgroup/" + m.group(1).decode()] + out[stage]
    return sorted((k, v) for k, v in out.items() if k.startswith(ONLY) and v)


def safe(path):
    """Hash and PNG-encode in the worker: the parent only writes files."""
    try:
        out = []
        for idx, nm, img in render(path):
            if img is None:
                out.append((idx, nm, None, None, None))
            elif (img != img[0, 0]).any():
                buf = io.BytesIO()
                Image.fromarray(img).save(buf, "PNG", compress_level=1)
                key = hashlib.sha1(img.tobytes() + str(img.shape).encode()).hexdigest()
                out.append((idx, nm, key, img.shape, buf.getvalue()))
        return path[0], out, None
    except (ValueError, IndexError, struct.error, TypeError, ZeroDivisionError) as e:
        return path[0], [], repr(e)


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    files = groups()
    seen, errs, orphans = {}, [], []
    with ProcessPoolExecutor(6) as ex:
        for name, imgs, err in ex.map(safe, files, chunksize=32):
            if err:
                errs.append(f"{name}\t{err}")
            for idx, nm, key, shape, png_bytes in imgs:
                if key is None:
                    orphans.append(f"{idx}:{nm}")
                    continue
                if key not in seen:
                    png = f"{len(seen):04d}_{idx.replace('/', '-')}_{nm.replace('.', '_')}.png"
                    (out / png).write_bytes(png_bytes)
                    seen[key] = (png, shape, [])
                seen[key][2].append(f"{idx}:{nm}")
    (out / "index.tsv").write_text("".join(f"{p}\t{s[1]}x{s[0]}\t{' '.join(w)}\n" for p, s, w in seen.values()),
                                   encoding="utf-8")
    (out / "problems.txt").write_text("\n".join(errs + ["no tiles in pack: " + o for o in orphans]) + "\n",
                                      encoding="utf-8")
    print(len(seen), "distinct pictures,", len(errs), "packs failed,", len(orphans), "screens/cells without tiles")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "work" / "gfx" / "all")
    # ONLY is read by groups() in this process; workers get the finished group list.
