"""gfx_sheets.py: labelled contact sheets of work/gfx/all for the Japanese-graphics survey.

    python -X utf8 tools/gfx_sheets.py    writes work/gfx/sheets/<top dir>_NN.png (label = picture number in index.tsv)
"""
import collections
import shutil
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SRC, OUT = ROOT / "work" / "gfx" / "all", ROOT / "work" / "gfx" / "sheets"
W, H = 1280, 1280


def page(job):
    name, items = job
    img = Image.new("RGB", (W, H), (60, 0, 60))
    dr = ImageDraw.Draw(img)
    for png, x, y in items:
        im = Image.open(SRC / png)
        im.thumbnail((W - 4, H - 14))
        img.paste(im, (x, y + 11))
        dr.text((x, y), png[:4], fill=(255, 255, 0))
    img.save(OUT / name)
    return name


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    by = collections.defaultdict(list)
    for ln in (SRC / "index.tsv").read_text(encoding="utf-8").splitlines():
        png, size, _ = ln.split("\t")
        w, h = map(int, size.split("x"))
        k = min(1, (W - 4) / w, (H - 14) / h)
        by[png[5:].split("-")[0].split("_")[0]].append((int(h * k), int(w * k), png))
    jobs = []
    for top, pics in sorted(by.items()):
        pics.sort(key=lambda p: (-p[0], p[2]))
        x = y = row = 0
        cur = []
        for h, w, png in pics:
            if x + w > W:
                x, y, row = 0, y + row + 13, 0
            if y + h + 12 > H:
                jobs.append((f"{top}_{len([j for j in jobs if j[0].startswith(top + '_')]):02d}.png", cur))
                cur, x, y, row = [], 0, 0, 0
            cur.append((png, x, y))
            x, row = x + max(w, 26) + 3, max(row, h)
        jobs.append((f"{top}_{len([j for j in jobs if j[0].startswith(top + '_')]):02d}.png", cur))
    with ProcessPoolExecutor(6) as ex:
        done = list(ex.map(page, jobs))
    print(len(done), "sheets", " ".join(done))


if __name__ == "__main__":
    main()
