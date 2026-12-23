"""Unpack, repack with no edits: every container and compressor gives the original bytes back."""
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import brp  # noqa: E402
import build  # noqa: E402

needs_dump = pytest.mark.skipif(not build.ROM.is_file(), reason="needs the dump")


@pytest.mark.parametrize("data", [b"", b"a", b"aaaa", bytes(70000), b"abc" * 100,
                                  bytes(random.Random(1).choices(b"abcd", k=9000))],
                         ids=["empty", "one", "run", "long run", "period", "random"])
def test_lz11_roundtrip(data):
    assert brp.unlz(brp.lz11(data), 0x11, len(data))[0] == data


@pytest.fixture(scope="module")
def orig():
    return build.ROM.read_bytes()


@pytest.fixture(scope="module")
def unpacked(orig):
    """{hash: unpacked bytes} of every archive entry."""
    d = bytes(ndspy.rom.NintendoDSRom(orig).getFileByName("files.brp"))
    with ProcessPoolExecutor(6) as ex:
        jobs = ((h, d[o:e], k, s) for h, o, e, k, s in brp.entries(d))
        return {h: data for h, data, _ in ex.map(brp.unpack_one, jobs, chunksize=64)}


@needs_dump
def test_rom(orig, unpacked):
    assert len(unpacked) == 4413
    assert build.build(orig, {}) == orig
    # Every entry handed in as an edit: nothing is copied over, all of it goes through the packer.
    assert build.build(orig, unpacked) == orig


@needs_dump
def test_nrp_packs(unpacked):
    packs = [d for d in unpacked.values() if d[:4] == b"BNRP"]
    assert len(packs) == 1816
    for d in packs:
        assert brp.nrp_pack(brp.nrp_entries(d)) == d


@needs_dump
def test_edit_changes_only_its_entry(orig, unpacked):
    """A longer entry moves the ones after it; all of them still read back."""
    h = brp.name_hash("system/common/INTEGRATE.bxi")
    new = unpacked[h] + bytes(random.Random(2).randbytes(5000))
    d = bytes(ndspy.rom.NintendoDSRom(build.build(orig, {h: new})).getFileByName("files.brp"))
    before = brp.entries(bytes(ndspy.rom.NintendoDSRom(orig).getFileByName("files.brp")))
    after = brp.entries(d)
    assert [e[0] for e in after] == [e[0] for e in before]
    moved = 0
    for a, b in zip(after, before):
        if a[0] == h:
            assert brp.unpack_one((h, d[a[1]:a[2]], a[3], a[4]))[1] == new
        else:
            assert a[3:] == b[3:] and a[2] - a[1] == b[2] - b[1]
            moved += a[1] != b[1]
    assert moved
