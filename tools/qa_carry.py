"""qa_carry.py: "ok" verdicts for the sheets whose every picture was on a sheet that a reviewer passed before.

    python -X utf8 tools/qa_carry.py OLD_SHEETS NEW_SHEETS VERDICTS_DIR OUT.tsv [--strings]

The folders are written by qa_sheets.py. A picture counts as the same only pixel for pixel; with --strings (dialogue boxes) only the text on
the paper is compared, as the map around the box moves. Verdicts of OLD_SHEETS: every *.tsv in VERDICTS_DIR, later files win.
"""
import argparse
import hashlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

from qa_sheets import SHEET, TEXTBOX

PAPER = 16, 22, 496, 116  # in a text box at 2x


def tiles(job):
    """(sheet, hashes of the pictures on it)."""
    path, n, strings = job
    im = Image.open(path).convert("RGB")
    cols = min(3 if strings else SHEET[0], n)
    w, h = im.width // cols, im.height // -(-n // cols)
    if strings:
        assert (w, h) == ((TEXTBOX[2] - TEXTBOX[0]) * 2 + 2, (TEXTBOX[3] - TEXTBOX[1]) * 2 + 2), path
    out = []
    for i in range(n):
        x, y = i % cols * w, i // cols * h
        a = PAPER if strings else (0, 0, w - 2, h - 2)
        out.append(hashlib.sha1(im.crop((x + a[0], y + a[1], x + a[2], y + a[3])).tobytes()).hexdigest())
    return path.stem, out


def load(folder, strings, ex):
    rows = [line.split("\t") for line in (folder / "index.tsv").read_text().splitlines()]
    return dict(ex.map(tiles, [(folder / f"{n}.png", len(f.split()), strings) for n, f in rows], chunksize=16))


def carried(old, new, said):
    passed = {h for n, hs in old.items() if said.get(n) in ("ok", "fixed") for h in hs}
    return sorted(n for n, hs in new.items() if passed.issuperset(hs))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old", type=Path)
    ap.add_argument("new", type=Path)
    ap.add_argument("verdicts", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--strings", action="store_true")
    a = ap.parse_args()
    said = {}
    for f in sorted(a.verdicts.glob("*.tsv"), key=lambda p: p.stat().st_mtime):
        for line in f.read_text(encoding="utf-8").splitlines():
            c = line.split("\t")
            if len(c) > 1:
                said[c[0]] = c[1]
    with ProcessPoolExecutor(8) as ex:
        old, new = load(a.old, a.strings, ex), load(a.new, a.strings, ex)
    good = carried(old, new, said)
    a.out.write_text("".join(f"{n}\tok\tevery picture on it passed review in the round before\n" for n in good), encoding="utf-8", newline="\n")
    print(len(new), "sheets,", len(good), "carried,", len(new) - len(good), "to review")


if __name__ == "__main__":
    main()
