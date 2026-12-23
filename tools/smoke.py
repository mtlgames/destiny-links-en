"""smoke.py: cold-boot the build to the title menu and fail on a blank screen; uses the dump while there is no build."""
import subprocess
import sys

from skill import SCRIPTS
from check_rom import ROOT

if __name__ == "__main__":
    built = ROOT / "build" / "destiny-links_en.nds"
    rom = built if built.is_file() else ROOT / "rom" / "Destiny Links (Japan).nds"
    print("smoke:", rom.relative_to(ROOT), flush=True)
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", f"{SCRIPTS}/emu.py", str(rom), "--out",
                             str(ROOT / "work/qa/smoke"), "--route", str(ROOT / "tools/routes/boot.txt"),
                             "--smoke"], cwd=ROOT).returncode)
