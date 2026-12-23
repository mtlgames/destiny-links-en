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


def read(d, unit=1):
    return {i: s for b in mess.blocks(d) for i, s in mess.strings(b, unit)}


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
        out = mess.replace(d, new, unit=4)
        assert read(out, 4) == {i: new[i] for i in read(d)}
        assert (len(out) - len(d)) % 32 == 0
        assert [m.start() % 32 for m in re.finditer(rb"<INFO><CLASSNAME>", out)] == \
               [m.start() % 32 for m in re.finditer(rb"<INFO><CLASSNAME>", d)]
        assert rest.sub(b"", out) == rest.sub(b"", d), hex(h)
        assert list(dbrec.tables(out)) == list(dbrec.tables(d))


def test_block_limit():
    big = {i: b"x" * 100 for i in range(700)} | {i: b"%d" % i + b"x" * 99 for i in range(700)}
    with pytest.raises(ValueError, match="64 KB"):
        mess.pack("big", range(700), big)
    offsets, body = mess.pack("big", range(700), big, unit=4)
    assert len(body) > 0x10000 and len(offsets) == 1400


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
