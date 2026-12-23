"""A review fix names every other entry it changes through a shared Japanese line (tools/batches.py merge)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import batches

JP = "アィディオンって？"


def test_fix_lists_the_copies_it_makes(monkeypatch, capsys):
    script = [{"id": "A", "jp": JP, "en": "Where?"}, {"id": "B", "jp": JP, "en": "What does it mean?"}]
    written = []
    monkeypatch.setattr(batches, "docs", lambda: [("x.json", {}, script)])
    monkeypatch.setattr(batches, "twin", lambda e: e["jp"])
    monkeypatch.setattr(batches, "write_doc", lambda path, doc: written.append(path))

    batches.merge({"A": "Where is it?"}, True, dry=True)
    assert "also changes B: 'What does it mean?'" in capsys.readouterr().out
    assert not written and script[1]["en"] == "What does it mean?"

    batches.merge({"A": "Where is it?", "B": "What does it mean?"}, True)
    assert "also changes" not in capsys.readouterr().out
    assert [e["en"] for e in script] == ["Where is it?", "What does it mean?"]
