"""tour.py: run scenes of the debug tool on a build, side by side, with shots and the text ids each one looks up.

    python -X utf8 tools/tour.py ROM OUT [--only NAME,NAME] [--every 40] [--routes FILE.tsv]

Scenes come from tools/debug/scenes.tsv, or from --routes: "name<TAB>scene<TAB>frames<TAB>route" per line, where the route
("6 a;30 -") is played once the scene is up. OUT/<name>/f*.png and log.txt; exit 1 when a run fails.
"""
import argparse
import subprocess
import sys
from pathlib import Path

from check_rom import ROOT
from skill import SKILL

sys.path.append(f"{SKILL}/scripts")
from pool import run_cmd, run_pool  # noqa: E402


def rows(path):
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line and line[0] != "#":
            yield line.split("\t")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rom")
    ap.add_argument("out", type=Path)
    ap.add_argument("--only")
    ap.add_argument("--every", type=int, default=40)
    ap.add_argument("--routes")
    a = ap.parse_args()
    if a.routes:
        jobs = {n: (scene, frames, route) for n, scene, frames, route in rows(a.routes)}
    else:
        jobs = {n: (n, frames, "") for n, _, frames in rows(ROOT / "tools/debug/scenes.tsv")}
    if a.only:
        jobs = {n: jobs[n] for n in a.only.split(",")}

    def run(name):
        scene, frames, route = jobs[name]
        out = a.out / name
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("f*.png"):
            old.unlink()
        cmd = [sys.executable, "-X", "utf8", f"{SKILL}/scripts/emu.py", a.rom, "--out", str(out), "--frames", frames,
               "--shot-every", str(a.every), "--script", "tools/debug/warp.lua", "--script", "tools/debug/textlog.lua",
               "--var", f"SCENE='{scene}'", *(["--var", f"THEN='{route}'"] if route else [])]
        result = run_cmd(cmd, out / "run.log", 3600)  # counts the wait for a shared slot; emu.py times the run itself
        reached = "\nWARP " in (out / "log.txt").read_text(encoding="utf-8", errors="replace") if result == 0 else True
        return result if reached else "never left the boot screens: an error in the scene's Lua"
    results = run_pool(list(jobs), run, workers=8)
    bad = {n: r for n, r in results.items() if r != "ok"}
    print(len(results), "runs,", len(bad), "failed", bad or "")
    return 1 if bad else 0


if __name__ == "__main__":
    subprocess.run([sys.executable, "tools/check_rom.py"], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    sys.exit(main())
