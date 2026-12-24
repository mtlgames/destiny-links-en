"""A sheet is carried over only when every picture on it was passed before."""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import qa_carry  # noqa: E402
import qa_sheets  # noqa: E402


def sheets(folder, **colours):
    folder.mkdir()
    rows = []
    for name, shades in colours.items():
        shots = [(f"f{i:06d}", Image.new("RGB", (256, 384), (s, s, s))) for i, s in enumerate(shades)]
        rows += qa_sheets.pages(shots, *qa_sheets.SHEET, folder, name)
    (folder / "index.tsv").write_text("".join(f"{n}\t{' '.join(f)}\n" for n, f in rows))


def test_carry(tmp_path):
    sheets(tmp_path / "old", a=[1, 2], b=[3, 4])
    sheets(tmp_path / "new", same=[1, 2], moved=[2, 1], failed=[3, 4], changed=[1, 9], short=[2])
    with ThreadPoolExecutor(2) as ex:
        old, new = (qa_carry.load(tmp_path / d, False, ex) for d in ("old", "new"))
    assert qa_carry.carried(old, new, {"a": "ok", "b": "issue"}) == ["moved", "same", "short"]
