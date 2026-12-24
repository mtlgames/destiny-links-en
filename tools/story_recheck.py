"""story_recheck.py: the lines changed since a story pass, old and new English, inside the lines around them.

    python -X utf8 tools/story_recheck.py COMMIT > work/recheck.md

COMMIT is the script the last story pass read. Writes work/qa/story/chapters afresh (as `batches.py chapters` does) and reads it.
A reviewer rereads this instead of the whole chapter; its verdicts go into work/qa/story/verdicts/."""
import json
import re
import subprocess
import sys

from batches import ROOT, chapters, docs, escaped

AROUND = 7


def before(commit):
    """{id: English} for every script file at that commit."""
    names = subprocess.run(["git", "ls-tree", "-r", "--name-only", commit, "script"], cwd=ROOT, check=True,
                           capture_output=True, encoding="utf-8").stdout.split()
    out = {}
    for name in names:
        if name.endswith(".json"):
            text = subprocess.run(["git", "show", f"{commit}:{name}"], cwd=ROOT, check=True, capture_output=True,
                                  encoding="utf-8").stdout
            out.update((e["id"], escaped(e)["en"]) for e in json.loads(text) if "en" in e)
    return out


def main(commit):
    old = before(commit)
    changed = {e["id"]: old.get(e["id"], "") for _, _, entries in docs() for e in entries
               if e["en"] != old.get(e["id"], "")}
    chapters(ROOT / "docs/synopsis.md", ROOT / "work/qa/story/chapters")  # else the reviewer reads an older English
    seen = set()
    for path in sorted((ROOT / "work/qa/story/chapters").glob("*.txt")):
        blocks = [b.rstrip() for b in re.split(r"(?m)^(?=>> )", path.read_text(encoding="utf-8"))]
        ids = [b[3:].split(" ", 1)[0] if b.startswith(">> ") else "" for b in blocks]
        hits = [n for n, i in enumerate(ids) if i in changed]
        if not hits:
            continue
        seen.update(ids[n] for n in hits)
        print(f"\n# {path.stem}: {len(hits)} changed")
        last = -1
        for n in sorted({m for h in hits for m in range(max(0, h - AROUND), min(len(blocks), h + AROUND + 1))}):
            if n != last + 1:
                print("...")
            last = n
            if n in hits:
                print(f"** CHANGED, was: {changed[ids[n]]!r}")
            print(blocks[n])
    missed = sorted(set(changed) - seen)
    print(f"\n{len(changed)} changed, {len(missed)} in no chapter: {' '.join(missed)}")
    return bool(missed)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
