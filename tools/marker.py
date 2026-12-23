"""marker.py: a build where every string shows its id and fills its box, to find and measure the boxes (phase 5).

    python -X utf8 tools/marker.py [--px N | --bytes N] [--out ROM]        -> build/marker.nds and .json beside it

Each line is [id], filler, and a closing | that ends exactly at the group's width in docs/boxes.tsv (--px: at N px for
every group). A box that shows both the [ and the | holds the width. A string gets as many lines as its box has.
"""
import argparse
import json
import subprocess
import sys

import brp
import build
import extract
import font
import mess
import textgroups
from check_rom import ROOT

FILL = "The quick brown fox jumps over the lazy dog and runs on to the next island before the sun goes down "


def boxes():
    """{group: (px, lines)} from docs/boxes.tsv."""
    out = {}
    for line in (ROOT / "docs" / "boxes.tsv").read_text(encoding="utf-8").splitlines():
        if line and line[0] != "#":
            group, _, px, _, note = line.split("\t")
            out[group] = int(px), int(note.split("lines=")[1].split()[0])
    return out


def advances():
    """{character: px} of the build's font."""
    import ndspy.rom
    archive = bytes(ndspy.rom.NintendoDSRom.fromFile(str(build.ROM)).getFileByName("files.brp"))
    return font.advances(font.proportional(build.unpacked(archive, brp.name_hash(font.ENTRY))))


def line(head, px, adv):
    """head + filler + "|", as wide as fits in px (at most 1 px under, with thin letters as padding)."""
    s, room = head, px - sum(adv[c] for c in head) - adv["|"]
    for c in FILL * 4:
        if adv[c] > room:
            break
        s, room = s + c, room - adv[c]
    return s + "i" * (room // adv["i"]) + "|"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--px", type=int)
    ap.add_argument("--bytes", type=float, metavar="N", help="instead: every line N times as many bytes as its Japanese")
    ap.add_argument("--out", default="build/marker.nds")
    a = ap.parse_args()
    adv, known, out = advances(), boxes(), {}
    groups = textgroups.load()
    for e in extract.load():
        if e["id"].startswith("misc"):
            continue
        px = a.px or min(known[g][0] for g in groups[e["id"]])
        lines = min(known[g][1] for g in groups[e["id"]])
        if a.bytes:  # same pages and lines as the Japanese, each line N times its bytes: finds the memory limit
            out[e["id"]] = "{page}".join("\n".join(
                (f"[{e['id']}]" + FILL * 4)[:max(6, int(len(mess.encode(r)) * a.bytes))] for r in page.split("\n"))
                for page in e["jp"].split("{page}"))
            continue
        pages = e["jp"].count("{page}") + 1
        # Dialogue fills only its first line: with all three full, the quest list needs 2.5 times its memory and hangs.
        full = 1 if groups[e["id"]] == ["TALK"] else lines
        out[e["id"]] = "{page}".join("\n".join(
            line(f"[{e['id']}]", px, adv) if n == 0 else line(f"{n + 1}:", px, adv) if n < full else f"{n + 1}:|"
            for n in range(lines)) for _ in range(pages))
    path = (ROOT / a.out).with_suffix(".json")
    path.write_text(json.dumps(out), encoding="utf-8")
    return subprocess.run([sys.executable, "-X", "utf8", "tools/build.py", "--qa", str(path), "--out", a.out],
                          cwd=ROOT).returncode


if __name__ == "__main__":
    sys.exit(main())
