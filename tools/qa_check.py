"""qa_check.py: the phase 8 gate. Runs the smoke test, the visual-QA verdicts, the text coverage and the leftover-Japanese scan
on the current build, all of them even when one fails; exit 1 if any does."""
import shutil
import subprocess
import sys

from check_rom import ROOT
from skill import SKILL

GATES = [
    ["tools/smoke.py"],
    [f"{SKILL}/scripts/qa_gate.py", "check", "work/qa/manifest.tsv", "work/qa/verdicts", "--polish", "docs/polish.md"],
    [f"{SKILL}/scripts/qa_gate.py", "check", "work/qa/text_gate/manifest.tsv", "work/qa/text_gate/verdicts"],
    [f"{SKILL}/scripts/textcover.py", "work/qa/strings_en", "build/strings.tsv", "--waive", "docs/text_unshown.tsv"],
    ["tools/leftover.py", "build/destiny-links_en.nds"],
]

if __name__ == "__main__":
    # the string viewer leaves the staff roll to the tour's scene credits_all: its log counts for the coverage too
    roll = ROOT / "work/qa/strings_en/credits_all"
    roll.mkdir(parents=True, exist_ok=True)
    shutil.copy(ROOT / "work/qa/frames/en/credits_all/log.txt", roll)
    runs = [(g, subprocess.Popen([sys.executable, "-X", "utf8", *g], cwd=ROOT)) for g in GATES]  # they only read the build
    bad = [" ".join(g[:3]) for g, p in runs if p.wait()]
    print("failed: " + ", ".join(bad) if bad else "phase 8 gates pass")
    sys.exit(bool(bad))
