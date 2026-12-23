"""script/ holds all of the game's text, and writing it back gives the original bytes."""
import re
import sys
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import brp  # noqa: E402
import build  # noqa: E402
import dbrec  # noqa: E402
import extract  # noqa: E402
import mess  # noqa: E402

needs_dump = pytest.mark.skipif(not build.ROM.is_file(), reason="needs the dump")
KANA = re.compile(rb"(?:\x82[\x9f-\xf1]|\x83[\x40-\x7e\x80-\x96]|\x81[\x5b\x40\x41\x42]){3,}")
LUA_JP = re.compile(rb"\x04(..)\0\0((?:[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc]|[\x20-\x7e])+)\0", re.S)


@pytest.fixture(scope="module")
def entries():
    return extract.load()


@pytest.fixture(scope="module")
def script(entries):
    """{id: Japanese as raw bytes}"""
    return {int(e["id"], 16): mess.encode(e["jp"]) for e in entries if not e["id"].startswith("misc")}


@pytest.fixture(scope="module")
def orig():
    return build.ROM.read_bytes()


@pytest.fixture(scope="module")
def archive(orig):
    return bytes(ndspy.rom.NintendoDSRom(orig).getFileByName("files.brp"))


@pytest.fixture(scope="module")
def text_files(archive):
    return dict(mess.files(archive))


def read(d):
    return {i: s for b in mess.blocks(d) for i, s in mess.strings(b)}


@pytest.mark.parametrize("bad", ["＃", "＠", "{FA8}", "{", "a\r\nb", "ﬁ"])
def test_encode_refuses(bad):
    with pytest.raises(ValueError):  # UnicodeEncodeError is one
        mess.encode(bad)


def test_every_id_once(entries):
    ids = [e["id"] for e in entries]
    assert len(ids) == len(set(ids)) == 8924 + len(extract.MISC)


@needs_dump
def test_text_roundtrip(script, text_files):
    ids = set()
    for d in text_files.values():
        for i, raw in read(d).items():
            ids.add(i)
            assert mess.encode(mess.decode(raw)) == raw
            assert script[i] == raw, f"{i:04X}: jp in script/ is not the game's"
    assert ids == script.keys()


@needs_dump
def test_blocks_roundtrip(script, text_files):
    """Every block rebuilt from script/ gives its file's original bytes."""
    assert sum(len(list(mess.blocks(d))) for d in text_files.values()) == 221
    for h, d in text_files.items():
        assert mess.replace(d, script) == d, hex(h)


@needs_dump
def test_resized_blocks(script, text_files):
    """Text of another length: it reads back, and every other record is unchanged and still on its boundary."""
    new = {i: (b"%d " % i) * (i % 4) + s[:len(s) // 4 * 2 if i % 3 and mess.decode(s).isalpha() else None]
           for i, s in script.items()}
    rest = re.compile(rb"<CLASSNAME>MESSDATAINFO</>.*?</></></>#*(?=<INFO>|\Z)", re.S)
    for h, d in text_files.items():
        try:
            out = mess.replace(d, new)
        except ValueError as e:  # the three 62 KB blocks
            assert "64 KB" in str(e)
            continue
        assert read(out) == {i: new[i] for i in read(d)}
        assert (len(out) - len(d)) % 32 == 0
        assert [m.start() % 32 for m in re.finditer(rb"<INFO><CLASSNAME>", out)] == \
               [m.start() % 32 for m in re.finditer(rb"<INFO><CLASSNAME>", d)]
        assert rest.sub(b"", out) == rest.sub(b"", d), hex(h)
        assert list(dbrec.tables(out)) == list(dbrec.tables(d))


@needs_dump
def test_no_text_elsewhere(entries, archive):
    """Japanese outside the text blocks: only misc.json, the name-entry characters and a placeholder."""
    known = {mess.encode(e["jp"]) for e in entries if e["id"].startswith("misc")} | {"メッセージ本文".encode("cp932")}
    found = set()
    for h, off, end, kind, size in brp.entries(archive):
        head = archive[off:off + 9]
        if b"BNRP" in head:
            continue
        d = brp.unpack_one((h, archive[off:end], kind, size))[1]
        if d[:4] == b"\x1bLua":
            for m in LUA_JP.finditer(d):
                s = m[2]
                if int.from_bytes(m[1], "little") == len(s) + 1 and len(s) > 2 and any(c > 0x80 for c in s):
                    found.add(s)
        elif d[:4] == b"<INF":
            for b in reversed(list(mess.blocks(d))):
                s, z = b.spans["MESS"]
                d = d[:s] + d[s + z:]
            runs = [m[0].decode("cp932") for m in KANA.finditer(d)]
            assert not [r for r in runs if len(set(r)) > 2], f"{h:08x}"  # tile data repeats one value: ャャャ
    found = {s for s in found if not s.decode("cp932").isdigit()}  # codes 01-49 of the message inserts
    assert found <= known,[s.decode("cp932", "replace") for s in found - known]
    assert len(found) == 4


@needs_dump
def test_build(orig, entries):
    """No English: the dump. English: every kind of entry arrives in the built ROM."""
    blank = [dict(e, en="") for e in entries]
    assert build.build(orig, {}, blank) == orig
    en = {"0032": "Choose a color", "misc1": "Total", "misc2": " Members ", "misc4": "Destiny Links\nBANDAI NAMCO",
          "misc5": "Name"}
    rom = ndspy.rom.NintendoDSRom(build.build(orig, {}, [dict(e, en=en.get(e["id"], "")) for e in entries]))
    d = bytes(rom.getFileByName("files.brp"))
    texts = {}
    for _, f in mess.files(d):
        texts.update(read(f))
    assert texts[0x32] == b"Choose a color"
    assert mess.decode(texts[0x33]) == next(e["jp"] for e in entries if e["id"] == "0033")
    lua = {h: brp.unpack_one((h, d[o:e], k, s))[1] for h, o, e, k, s in brp.entries(d)
           if h in map(brp.name_hash, ("lua/menu/shopscoreboard.lua", "lua/menu/shopnetwork.lua"))}
    assert lua[brp.name_hash("lua/menu/shopscoreboard.lua")].count(build.lua_string("Total")) == 1
    assert lua[brp.name_hash("lua/menu/shopnetwork.lua")].count(build.lua_string(" Members ")) == 2
    assert "Name\0".encode("utf-16le") in rom.arm9
    assert bytes(rom.iconBanner).count("Destiny Links\nBANDAI NAMCO".encode("utf-16le")) == 6
