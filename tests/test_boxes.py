"""Text boxes: every id has a group, every group a size, and the pixel lint and marker lines count alike."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import extract  # noqa: E402
import marker  # noqa: E402
import textgroups  # noqa: E402
import width_gate  # noqa: E402

ADV = {c: 6 for c in map(chr, range(0x20, 0x7F))} | {"i": 2, "|": 2, " ": 3}


def test_every_id_has_a_measured_kind_of_box():
    groups, boxes = textgroups.load(), marker.boxes()
    assert groups.keys() == {e["id"] for e in extract.load() if not e["id"].startswith("misc")}
    assert {g for gs in groups.values() for g in gs} == boxes.keys()


def test_marker_line_fills_the_box():
    for px in (44, 120, 240):
        s = marker.line("[0A3F]", px, ADV)
        assert s.startswith("[0A3F]") and s.endswith("|")
        assert px - 1 <= sum(ADV[c] for c in s) <= px


def test_lint():
    boxes = {"ONE": (30, 1), "TWO": (60, 2)}
    groups = {"0001": ["TWO"], "0002": ["ONE", "TWO"]}

    def bad(i, en):
        return len(list(width_gate.problems([{"id": i, "en": en}], groups, boxes, ADV)))
    assert bad("0001", "abcdefghij\nabcdefghij{page}abc") == 0
    assert bad("0001", "abcdefghijk") == 1            # too wide
    assert bad("0001", "a\nb\nc") == 1                # too many lines on one page
    assert bad("0002", "abcdef") == 1                 # fits TWO only
    assert bad("0001", "{FA80}abc") == 1              # a full-length player name counts
    assert bad("0001", "") == 0
