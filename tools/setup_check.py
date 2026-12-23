"""setup_check.py: the skill's doctor on this repo (phase 0's check)."""
import subprocess
import sys

from skill import SCRIPTS
from check_rom import ROOT

if __name__ == "__main__":
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", f"{SCRIPTS}/doctor.py", str(ROOT), "--guard", "--smoke",
                             "python -X utf8 tools/smoke.py"], cwd=ROOT).returncode)
