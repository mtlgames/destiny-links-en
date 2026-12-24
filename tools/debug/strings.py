"""strings.py: show any string id in the game's own dialogue box, from a cold boot (warp.lua VIEW, game/viewer.lua).

    python -X utf8 tools/debug/strings.py WHAT.. [--rom ROM] [--out DIR] [--hold N] [--jobs N]
WHAT: hex id (0x26D2), text block (Q43, DEMO0897), part of a .bxi name (block1911), or "all" (one run per file).
One emulator run per file; DIR/<archive entry>/t<hex id>_<page>.png per page, and TEXT lines in log.txt.
Exit 1 when a run fails or an id with text was never shown.
"""
import argparse
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import mess  # noqa: E402

UNPACKED = ROOT / "work" / "unpacked"


def files():
    """{entry: (.bxi name, [block])} of every file with text in it."""
    out = {}
    paths = {int(p.name[:4]): p for p in (UNPACKED / "brp").iterdir()}  # one listing: a glob per entry took 18 s
    for row in (UNPACKED / "brp.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        col = row.split("\t")
        if col[7] == "3c494e46":
            d = paths[int(col[0])].read_bytes()
            if b"MESSDATAINFO" in d:
                out[int(col[0])] = (col[8], list(mess.blocks(d)))
    return out


def pick(all_files, what):
    """{entry: ids} for one WHAT; ids and blocks that sit in several files are shown from the first."""
    if what.lower().startswith("0x"):
        i = int(what, 16)
        hits = {e: {i} for e, (_, bs) in all_files.items() if any(i in b.ids for b in bs)}
        return dict(list(hits.items())[:1])
    if what == "all":
        seen, out = {0x270F, 0x2DA9}, {}  # the credits: 192 pages for the staff roll's own fields (scene credits_all)
        for e, (_, bs) in all_files.items():
            ids = {i for b in bs for i in b.ids} - seen
            seen |= ids
            if ids:
                out[e] = ids
        return out
    hits = {e: {i for b in bs if b.name == what for i in b.ids} for e, (_, bs) in all_files.items()}
    hits = {e: ids for e, ids in hits.items() if ids}
    if hits:
        return dict(list(hits.items())[:1])
    return {e: {i for b in bs for i in b.ids} for e, (name, bs) in all_files.items() if what.lower() in name.lower()}


def ranges(ids):
    """Sorted ids as [first, last, first, last, ...]."""
    out = []
    for i in sorted(ids):
        if out and out[-1] == i - 1:
            out[-1] = i
        else:
            out += [i, i]
    return out


def show(a, emu, entry, name, ids, texts):
    """One run; returns a problem or None."""
    out = Path(a.out).resolve() / f"{entry:04d}"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("t*.png"):  # a text with fewer pages than before kept its old last page
        old.unlink()
    view = out / "view.lua"
    # A stage's text shows on that stage, which has it loaded: two big stage files at once hang the game.
    stage = re.fullmatch(r"stageinfo/(block\d{4})/INTEGRATE\.bxi", name)
    host = stage and stage[1].upper()
    if host and re.fullmatch(r"BLOCK0[1-8]93", host):  # the arrival events' stages never open the box: a small stage does
        stage, host = None, "BLOCK1080"
    loaded = stage or name.startswith("stagebaseinfo/port/")  # the viewer's own stage is a port: a second copy blacks it out
    load = "nil" if loaded else repr(name.rpartition("/")[0] + ".bxi")  # the game's name for a folder's merged file
    view.write_text(f"FILE={load} MENU={str(name.startswith('menu/')).lower()} IDS={{{','.join(map(str, ranges(ids)))}}}", encoding="ascii")
    r =subprocess.run([sys.executable, "-X", "utf8", emu, a.rom, "--out", str(out), "--script", "tools/debug/warp.lua",
                        "--var", f"VIEW='{view.relative_to(ROOT).as_posix()}'", "--var", f"HOLD={a.hold}",
                        *(["--var", f"STAGE='{host}'"] if host else []),
                        "--frames", str(1000 + 60 * len(ids))],
                       cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = out / "log.txt"
    shown = {int(x, 16) for x in re.findall(r"^TEXT (\w+) ", log.read_text(encoding="utf-8", errors="replace"), re.M)} \
        if log.exists() else set()
    missed = sorted(i for i in ids if texts[i] and i not in shown)
    print(f"{entry:04d} {name}: {len(shown)}/{len(ids)} ids shown -> {out}", flush=True)
    if r.returncode:
        return f"{name}: emu.py exit {r.returncode}: " + " | ".join((r.stdout + r.stderr).strip().splitlines()[-2:])
    if missed:
        return f"{name}: never shown: " + " ".join(f"{i:x}" for i in missed[:20])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", nargs="+")
    ap.add_argument("--rom", default="rom/Destiny Links (Japan).nds")
    ap.add_argument("--out", default="work/qa/strings")
    ap.add_argument("--hold", type=int, default=2, help="extra frames each page stays up")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    skill = subprocess.run([sys.executable, str(ROOT / "tools" / "skill.py")], capture_output=True, text=True,
                           check=True).stdout.strip()
    all_files, todo = files(), {}
    for what in a.what:
        hits = pick(all_files, what)
        if not hits:
            sys.exit(f"nothing matches {what}")
        for e, ids in hits.items():
            todo.setdefault(e, set()).update(ids)

    def job(e):
        name, bs = all_files[e]
        return show(a, f"{skill}/scripts/emu.py", e, name, todo[e], {i: t for b in bs for i, t in mess.strings(b)})
    with ThreadPoolExecutor(a.jobs) as ex:
        problems = [p for p in ex.map(job, todo) if p]
    for p in problems:
        print("MISS", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
