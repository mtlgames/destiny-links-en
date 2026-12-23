"""The redrawn pictures: each label shows on screen as it was drawn, and the shop signs carry the script's names."""
import csv
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import extract  # noqa: E402
import gfxtext as g  # noqa: E402

needs_files = pytest.mark.skipif(not (g.UNPACKED / "brp.tsv").is_file(), reason="needs work/unpacked")


@needs_files
def test_labels_show_as_drawn():
    """Laid out on the new tiles, each label is all there and in one palette (letters in a shadow's tiles are not)."""
    packs, composed, bad = g.Packs(g.disk), {}, []
    rows = []
    for group in g.groups():
        assert not g.draw(packs, group)[0]
        rows += [(group, *r) for r in g.rows_of(group)]
    for group, n, pics, cells, x, y, w, h, back, style, align, text in rows:
        if back == "shared" or "^" in back or not text:  # ^: a strike-through covers the words on purpose
            continue
        ink, _ = g.lettering(text, style, w, h, align)
        for pic in pics:
            pack, sheet, cl = packs.layout(pic)
            if "@" in pic or pic.partition(":")[2] in pack.sheets:
                continue
            now = pack.sheets[sheet][0]
            if pic not in composed:
                first, pack.first[sheet] = pack.first[sheet], now
                composed[pic] = packs.layout(pic)[2]
                pack.first[sheet] = first
            for c in range(len(cl)) if cells == "*" else map(int, cells.split(",")):
                if cl[c] is None:
                    continue
                pos, pal = (a[y:y + h, x:x + w][ink >= 0] for a in composed[pic][c])
                if (g.pixels(now, pos) != ink[ink >= 0]).any() or len(np.unique(pal)) > 1:
                    bad.append(f"{group}.tsv:{n} {pic} cell {c}: {text}")
    assert not bad


def test_shop_signs_match_script():
    script = {e["jp"]: e["en"] for e in extract.load()}
    with open(ROOT / "docs/re/graphics.tsv", encoding="utf-8") as f:
        survey = {r[0]: r[1].split(" / ") for r in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)}
    rows = g.rows_of("shops")
    seen = 0
    for k in range(1, 5):
        pic = f"menu/shoplistmenu:BG_B{k}.NSCR"
        signs = [r[-1] for r in rows if pic in r[1]]
        assert len(signs) == len(survey[pic])
        for jp, en in zip(survey[pic], signs):
            if jp in script:
                assert en == script[jp], jp
                seen += 1
    assert seen >= 5
