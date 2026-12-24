"""queststates.py: playtest starts with a chapter's quests open, good gear in the warehouse and HP that refills.

    python -X utf8 tools/debug/queststates.py ROM OUTDIR [NAME ..]     OUTDIR/NAME.dst and .png; exit 1 when one fails

A state goes stale when the ROM changes: make them again for every build a playtester gets (docs/playtester-brief.md).
Quests before the chapter count as cleared, later ones as not begun; each open quest is at its first step."""
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SCRIPTS  # noqa: E402

# name: stage, story step, open quests (docs/synopsis.md has the chapters), and where to stand (a trigger zone)
STARTS = {
    "ch02_04": ("BLOCK0190", 60, [5, 12, 16, 22, 13, 18, 20, 25, 28]),
    "ch06": ("BLOCK0290", 62, [41, 42, 43, 44, 45, 112]),
    "ch08": ("BLOCK0390", 77, [55, 56, 57]),
    "ch10": ("BLOCK0490", 90, [58, 63, 70, 71]),
    "ch12": ("BLOCK0590", 105, [75, 79, 80, 81, 85]),
    "ch14": ("BLOCK0690", 125, [88, 92, 94, 95, 96, 97]),
    "ch15": ("BLOCK0790", 142, [98, 100, 102, 104, 106, 108]),
    "ch17": ("BLOCK0190", 150, [109, 118, 119]),
    # beside one person, with the quests at the step that person has the lines for (QUESTINFO in the stage's .bxi)
    "nomad": ("BLOCK0480", 143, [(63, 2), (70, 2), (71, 2)], 261),
    "zecca": ("BLOCK0380", 77, [(55, 2), (56, 3), (57, 0)], 220),
    "meere": ("BLOCK0580", 105, [(79, 3), (80, 2)], 301),
    "crisalide": ("BLOCK0880", 143, [(92, 4)], 387),
    "chiocciola": ("BLOCK0680", 125, [(97, 1)], 333),
    "shumermon": ("BLOCK0292", 62, [(43, 1), (44, 2), (112, 1)], 194),
}
HEAL = "while true do C('LINKS','CHARACTER','STATUS','SET','PLAYER1','NOWHP',999) WAIT(5) end"


def make(rom, out, name):
    stage, demo, quests, *pos = STARTS[name]
    steps = dict(q if isinstance(q, tuple) else (q, 1) for q in quests)
    setup = (f"FILL() GAME('POSID', {pos[0] if pos else 1}) "
             f"for i = {min(steps)}, 120 do QUEST(i, 0) RAM('QUESTFLAG', i - 1, false) end "
             + " ".join(f"QUEST({q}, {s})" for q, s in steps.items()))
    run = out / f"{name}_run"
    code = subprocess.run([sys.executable, "-X", "utf8", f"{SCRIPTS}/emu.py", rom, "--out", str(run), "--script",
                           "tools/debug/warp.lua", "--var", f"STAGE='{stage}'", "--var", f"DEMO={demo}",
                           "--var", f"SETUP=[[{setup}]]", "--var", f"RUN=[[{HEAL}]]", "--frames", "700", "--shots", "700",
                           "--state-out", str(out / f"{name}.dst")], cwd=ROOT, stdout=subprocess.DEVNULL).returncode
    if not code:
        shutil.copy(run / "final.png", out / f"{name}.png")
    print(name, "ok" if not code else f"exit {code}", flush=True)
    return code


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    folder = (ROOT / sys.argv[2]).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(2) as ex:
        codes = list(ex.map(lambda n: make(sys.argv[1], folder, n), sys.argv[3:] or STARTS))
    sys.exit(any(codes))
