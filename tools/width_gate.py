"""width_gate.py: every kind of text box is measured in the game, and every English line fits the boxes it lands in.

    python -X utf8 tools/width_gate.py [--jp]     exit 1 on a box without a measured shot, or a line that is too long
                                                  --jp: hold the Japanese to the same limits instead (calibration)

docs/boxes.tsv: group, px, widest line in px, shot, "lines=N ..."; groups per id: docs/re/textgroups.tsv (textgroups.py).
"""
import re
import subprocess
import sys

import extract
import marker
import textgroups
from check_rom import ROOT
from skill import SKILL

MACRO = re.compile(r"\{(FA..)\}")
NAME = 8 * 6   # a player name: 8 letters
MACROS = {"FA98": 192, "FA99": 192}  # quest and record titles: at most the QUESTTITLE box


def macro_px(code):
    """Widest text a run-time insert can be, px. FA8D-FA97 are lines of a friend's message and fill their box."""
    if code in MACROS:
        return MACROS[code]
    return 0 if 0xFA8C <= int(code, 16) <= 0xFA97 else NAME


def width(line, adv):
    px = sum(macro_px(m) for m in MACRO.findall(line))
    text = MACRO.sub("", line)
    return px + sum(adv.get(c, 12) for c in text) - (1 if text else 0)  # the last letter needs no gap after it


def problems(entries, groups, boxes, adv, field="en"):
    for e in entries:
        if e["id"].startswith("misc") or not e[field]:
            continue
        for g in groups[e["id"]]:
            if g not in boxes:
                continue  # boxes.py reports it
            px, lines = boxes[g]
            for page in e[field].split("{page}"):
                rows = page.split("\n")
                if len(rows) > lines:
                    yield f"{e['id']} {g}: {len(rows)} lines, the box has {lines}"
                for r in rows:
                    if width(r, adv) > px:
                        yield f"{e['id']} {g}: {width(r, adv)} px, the box has {px}: {r}"


def main():
    import layout  # it measures with this module
    entries, groups = layout.load(), textgroups.load()
    rows = []
    for e in entries:
        if e["id"].startswith("misc"):
            continue
        for n, g in enumerate(groups[e["id"]]):
            jp, en = (e[k].replace("{page}", "\n").replace("\n", "\\n") for k in ("jp", "en"))
            rows.append(f"{e['id']}{f'#{n + 1}' if n else ''}\t{g}\t{jp}\t{en}\n")
    table = ROOT / "work" / "boxtext.tsv"
    table.parent.mkdir(exist_ok=True)
    table.write_text("".join(rows), encoding="utf-8", newline="\n")
    gate = subprocess.run([sys.executable, "-X", "utf8", f"{SKILL}/scripts/boxes.py", str(table),
                           str(ROOT / "docs" / "boxes.tsv"), "--root", str(ROOT)]).returncode
    bad = list(problems(entries, groups, marker.boxes(), marker.advances(),"jp" if "--jp" in sys.argv[1:] else "en"))
    print(*bad[:40], f"{len(bad)} lines or pages too big", sep="\n")
    return 1 if gate or bad else 0


if __name__ == "__main__":
    sys.exit(main())
