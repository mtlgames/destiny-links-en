"""qa_check.py: the phase 8 gate. Runs the smoke test, the visual-QA verdicts, the text coverage and the leftover-Japanese scan
on the current build, all of them even when one fails; exit 1 if any does."""
import subprocess
import sys

from check_rom import ROOT
from skill import SKILL

GATES = [
    ["tools/smoke.py"],
    [f"{SKILL}/scripts/qa_gate.py", "check", "work/qa/manifest.tsv", "work/qa/verdicts", "--polish", "docs/polish.md"],
    [f"{SKILL}/scripts/textcover.py", "work/qa/strings_en", "build/strings.tsv", "--waive", "docs/text_unshown.tsv"],
    ["tools/leftover.py", "build/destiny-links_en.nds"],
]

if __name__ == "__main__":
    bad = [g[0] for g in GATES if subprocess.run([sys.executable, "-X", "utf8", *g], cwd=ROOT).returncode]
    print("failed: " + ", ".join(bad) if bad else "phase 8 gates pass")
    sys.exit(bool(bad))
