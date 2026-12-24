"""qa_sheets.py: contact sheets for the visual review, from the frames of tools/tour.py or tools/debug/strings.py.

    python -X utf8 tools/qa_sheets.py FRAMES OUT [--like DIR] [--only NAME,NAME]   one sheet or more per scene
    python -X utf8 tools/qa_sheets.py --strings FRAMES OUT                         text boxes at 2x, equal pictures once,
                                                                                   without script/unused.json's labels

Scenes: both screens at full size, two frames a sheet, without frames that hardly differ from one already there.
--like DIR (the English sheets) makes the original's: the same frame numbers, so the two pair up sheet by sheet.
OUT/index.tsv: sheet<TAB>the frames on it, in reading order. The skill's sheet.py does the same in plain Python; it
took minutes for thousands of frames.
"""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageChops

from check_rom import ROOT

TEXTBOX = (0, 118, 256, 184)
SHEET = 1, 2  # columns, frames: vqa.py pairs it with the original and zooms to 2x; a pair over 900 px wide gets halved
GAP = (64, 0, 64)
# The string viewer has no box for these; the tour shows them in their own: crew1 to crew42 and crew_*, talk_*, talk_choice, demo_0897.
ELSEWHERE = {*range(0x256F, 0x25C9), 0x273D, *range(0x2753, 0x275D), 0x2774, 0x2A5C, 0x2BB8, 0x2D81, 0x05B1, 0x0F6D}


def write(images, cols, path):
    w, h = images[0].width + 2, images[0].height + 2
    page = Image.new("RGB", (w * min(cols, len(images)), h * -(-len(images) // cols)), GAP)
    for i, im in enumerate(images):
        page.paste(im, (i % cols * w, i // cols * h))
    page.save(path)


def pages(shots, cols, size, out, name):
    """[(file stem, image)] -> sheets of `size` pictures; returns the index rows."""
    rows = []
    for i in range(0, len(shots), size):
        n = f"{name}_{i // size + 1}" if i else name
        write([im for _, im in shots[i:i + size]], cols, out / f"{n}.png")
        rows.append((n, [s for s, _ in shots[i:i + size]]))
    return rows


def changed(a, b):
    """Share of the pixels that differ."""
    d = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v else 0)
    return d.histogram()[255] / (a.width * a.height)


def scene(job):
    d, out, frames = job
    if frames:
        return pages([(f, Image.open(d / f"{f}.png").convert("RGB")) for f in frames if (d / f"{f}.png").exists()], *SHEET, out, d.name)
    kept = []
    for p in sorted(d.glob("f[0-9]*.png")):
        im = Image.open(p).convert("RGB")
        if im.getcolors(1) is None and all(changed(k, im) > 0.006 for _, k in kept):  # one colour: a fade
            kept.append((p.stem, im))
    return pages(kept, *SHEET, out, d.name)


def box(path):
    im = Image.open(path).convert("RGB").crop(TEXTBOX)
    return path.stem, im.crop((8, 9, 248, 61)).tobytes(), im.tobytes()  # the paper alone: water moves behind the frame


def strings(job):
    name, out, shots = job
    size = (TEXTBOX[2] - TEXTBOX[0], TEXTBOX[3] - TEXTBOX[1])
    big = [(s, Image.frombytes("RGB", size, b).resize((size[0] * 2, size[1] * 2), Image.NEAREST)) for s, b in shots]
    return pages(big, 3, 42, out, name)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("frames", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--strings", action="store_true")
    ap.add_argument("--like", type=Path)
    ap.add_argument("--only")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    listed = a.out / "index.tsv"
    old = [tuple(line.split("\t")) for line in listed.read_text().splitlines()] if listed.exists() else []
    with ProcessPoolExecutor(8) as ex:
        if a.strings:
            unused = {e["id"].lower() for e in json.loads((ROOT / "script/unused.json").read_text(encoding="utf-8"))}
            shots = [p for p in a.frames.glob("*/t*.png") if p.stem[1:5] not in unused and int(p.stem[1:5], 16) not in ELSEWHERE]
            seen, bare = {}, []
            for stem, paper, data in sorted(ex.map(box, shots, chunksize=64)):
                seen.setdefault(paper, (stem, data))
                if sum(v > 225 for v in paper[1::3]) * 6 < len(paper):  # under half of it paper-coloured
                    bare.append(stem)
            if bare:  # the id was looked up, but nobody can read it
                raise SystemExit(f"{len(bare)} pages without a text box: {' '.join(bare[:20])}")
            parts = {}  # by id, so that a text that grows a page does not move the pictures of every later sheet
            for stem, data in seen.values():
                parts.setdefault(int(stem[1:5], 16) // 40, []).append((stem, data))
            stale, rows = [n for n, _ in old], []
            jobs = [(f"text_{k * 40:04x}", a.out, shots) for k, shots in parts.items()]
        else:
            names = a.only.split(",") if a.only else [d.name for d in a.frames.iterdir() if d.is_dir()]

            def owner(sheet):  # "town1_2" -> "town1"; None when the scene is not in this run
                return sheet if sheet in names else sheet.rpartition("_")[0] if sheet.rpartition("_")[0] in names else None
            stale, rows = [n for n, _ in old if owner(n)], [r for r in old if not owner(r[0])]
            like = {}
            for line in (a.like / "index.tsv").read_text().splitlines() if a.like else ():
                n, frames = line.split("\t")
                like.setdefault(owner(n), []).extend(frames.split())
            like = {n: sorted(frames) for n, frames in like.items()}  # the index lists town1_10 before town1_2
            jobs = [(a.frames / n, a.out, like.get(n)) for n in sorted(names) if not a.like or n in like]
        for n in stale:
            (a.out / f"{n}.png").unlink(missing_ok=True)
        for made in ex.map(strings if a.strings else scene, jobs):
            rows += [(n, " ".join(frames)) for n, frames in made]
    listed.write_text("".join(f"{n}\t{f}\n" for n, f in sorted(rows)), newline="\n")
    print(len(rows), "sheets in", a.out)


if __name__ == "__main__":
    main()
