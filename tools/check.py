"""check.py: the repo's one-command check (the pre-commit hook runs it). Exit 1 when anything fails.

The script lint, the width gate and the test files run side by side; each one's output is printed when it is done."""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(args):
    r = subprocess.run([sys.executable, "-X", "utf8", *args], cwd=ROOT, encoding="utf-8",
                       errors="replace", stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print(f"{Path(args[-1]).name}\n{r.stdout}", end="", flush=True)
    return r.returncode


if __name__ == "__main__":
    files = sorted((ROOT / "tests").glob("test_*.py"))
    with ThreadPoolExecutor(4) as ex:
        codes = list(ex.map(run, [["tools/batches.py", "lint"], ["tools/width_gate.py"],
                                  *(["-m", "pytest", "-q", str(f)] for f in files)]))
    sys.exit(1 if any(codes) or not files else 0)
