"""The facts docs/re/ states about the archive and the text, checked against the ROM itself."""
import sys
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import brp  # noqa: E402
import mess  # noqa: E402

ROM = ROOT / "rom" / "Destiny Links (Japan).nds"
pytestmark = pytest.mark.skipif(not ROM.is_file(), reason="needs the dump")


@pytest.fixture(scope="module")
def archive():
    rom = ndspy.rom.NintendoDSRom.fromFile(str(ROM))
    return bytes(rom.getFileByName("files.brp"))


@pytest.fixture(scope="module")
def text(archive):
    """{id: {raw strings}} and block count over every .bxi entry."""
    out, count = {}, 0
    for h, off, end, kind, size in brp.entries(archive):
        if b"<INF" not in archive[off:off + 9]:  # both LZ and stored entries show their first 4 bytes literally
            continue
        _, data, _ = brp.unpack_one((h, archive[off:end], kind, size))
        if data[:4] != b"<INF":
            continue
        for b in mess.blocks(data):
            count += 1
            covered = sorted({(o, o + len(mess.string_at(b.body, o)) + 2) for o in b.offsets})
            assert covered[0][0] == 0 and covered[-1][1] == len(b.body), b.name
            assert all(x[1] == y[0] for x, y in zip(covered, covered[1:])), f"gap or overlap in {b.name}"
            for i, s in mess.strings(b):
                out.setdefault(i, set()).add(s)
    return out, count


def test_archive_index(archive):
    es = brp.entries(archive)
    hashes = [e[0] for e in es]
    assert len(es) == 4413 and hashes == sorted(hashes)
    for path in ("lua/corestart.lua", "system/common/INTEGRATE.bxi", "menu/title/_once.nrp"):
        assert brp.name_hash(path) in hashes, path


def test_text_blocks(text):
    ids, count = text
    assert count == 221
    assert len(ids) == 8924
    assert all(len(v) == 1 for v in ids.values()), "copies of one id differ"
    assert len({s for v in ids.values() for s in v}) == 6996


def test_known_string(text):
    # seen on the character colour screen, work/qa/newgame/f002000.png
    assert text[0][50] == {"カラーをえらんでください".encode("cp932")}
