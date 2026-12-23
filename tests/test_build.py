"""The build: no English gives the dump; English arrives in every kind of place, with the font and code patches."""
import struct
import sys
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import brp  # noqa: E402
import build  # noqa: E402
import extract  # noqa: E402
import font  # noqa: E402
import mess  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="needs the dump")
EN = {"0032": "Choose a color", "misc1": "Total", "misc2": " Members ", "misc4": "Destiny Links\nBANDAI NAMCO",
      "misc5": "Name"}


@pytest.fixture(scope="module")
def orig():
    return build.ROM.read_bytes()


def test_no_english(orig):
    assert build.build(orig, {}, [dict(e, en="") for e in extract.load()]) == orig


def test_refuses_angle_brackets(orig):
    with pytest.raises(ValueError, match="0032"):
        build.build(orig, {}, [{"id": "0032", "jp": "", "en": "a <b"}])


def test_english(orig):
    entries = extract.load()
    old = ndspy.rom.NintendoDSRom(orig)
    rom = ndspy.rom.NintendoDSRom(build.build(orig, {}, [dict(e, en=EN.get(e["id"], "")) for e in entries]))
    d = bytes(rom.getFileByName("files.brp"))
    texts = {i: s for _, f in mess.files(d) for b in mess.blocks(f) for i, s in mess.strings(b, 4)}
    assert texts[0x32] == b"Choose a color"
    assert mess.decode(texts[0x33]) == next(e["jp"] for e in entries if e["id"] == "0033")
    by_name = {n: build.unpacked(d, brp.name_hash(n))
               for n in ("lua/menu/shopscoreboard.lua", "lua/menu/shopnetwork.lua", font.ENTRY)}
    assert by_name["lua/menu/shopscoreboard.lua"].count(build.lua_string("Total")) == 1
    assert by_name["lua/menu/shopnetwork.lua"].count(build.lua_string(" Members ")) == 2
    assert "Name\0".encode("utf-16le") in rom.arm9
    assert bytes(rom.iconBanner).count("Destiny Links\nBANDAI NAMCO".encode("utf-16le")) == 6
    changed = {0x02000000 + i & ~3 for i, (x, y) in enumerate(zip(old.arm9, rom.arm9)) if x != y}
    assert {a for a in changed if a < 0x020FCCA0} == {a for a, _, _ in build.ARM9}  # then the default name (misc5)
    for a, _, new in build.ARM9:
        assert struct.unpack_from("<I", rom.arm9, a - 0x02000000)[0] == new
    adv = font.advances(by_name[font.ENTRY])
    assert len(adv) == 95 and adv[" "] == font.SPACE and adv["i"] == 2 and all(2 <= x <= 6 for x in adv.values())
