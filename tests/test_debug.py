"""The debug tool's static parts; the scenes themselves are proven by scene_states.py regen."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEBUG = ROOT / "tools" / "debug"
sys.path.append(str(DEBUG))
import strings  # noqa: E402


def test_ranges():
    assert strings.ranges({5, 3, 4, 9}) == [3, 5, 9, 9]
    assert strings.ranges(set()) == []


def test_scene_list():
    rows = [line.split("\t") for line in (DEBUG / "scenes.tsv").read_text(encoding="utf-8").splitlines()
            if line and line[0] != "#"]
    flag = re.search(r"local FLAG = (\w+)", (DEBUG / "warp.lua").read_text(encoding="utf-8"))[1]
    assert {r[1] for r in rows} == {f"{flag}=0x01"}
    names = [r[0] for r in rows]
    assert len(names) == len(set(names))
    demos = re.findall(r'\{ "(\w+?)(?:demo)?", "\d{4}", \d+, \d+(?:, "[^"]*")? \}',
                       (DEBUG / "scenes.lua").read_text(encoding="utf-8").split("-- Boss fights")[0])
    assert demos and {"demo_" + d for d in demos} <= set(names)
