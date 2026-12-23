"""The real build: every English line is in the ROM, and nothing changed that the build does not mean to change."""
import json
import re
import sys
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import brp  # noqa: E402
import build  # noqa: E402
import font  # noqa: E402
import layout  # noqa: E402
import mess  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="needs the dump")


@pytest.fixture(scope="module")
def made():
    orig = build.ROM.read_bytes()
    entries, pictures = layout.load(), build.graphics(orig)
    return ndspy.rom.NintendoDSRom(orig), ndspy.rom.NintendoDSRom(build.build(orig, pictures, entries)), entries, pictures


def test_only_the_archive_changed(made):
    old, new, _, _ = made
    changed = [i for i, (a, b) in enumerate(zip(old.files, new.files)) if a != b]
    assert len(old.files) == len(new.files) and changed == [old.filenames.idOf("files.brp")]
    assert old.arm7 == new.arm7 and len(old.arm9) == len(new.arm9)


def test_changed_entries_are_ours(made):
    """Same entries in the archive; only text blocks, the font, the redrawn packs and misc.json's scripts differ."""
    old, new, entries, pictures = made
    a, b = (bytes(r.getFileByName("files.brp")) for r in (old, new))
    ea, eb = ({h: d[off:end] for h, off, end, _, _ in brp.entries(d)} for d in (a, b))
    assert ea.keys() == eb.keys()
    ours = {h for h, _ in mess.files(a)} | {brp.name_hash(font.ENTRY)} | set(pictures)
    ours |= {brp.name_hash(e["box"]) for e in entries if e["id"].startswith("misc")}
    ours |= {brp.name_hash(path) for path, *_ in build.LUA}
    assert not {f"{h:08x}" for h in ea if ea[h] != eb[h]} - {f"{h:08x}" for h in ours}
    for h, want in pictures.items():
        assert build.unpacked(b, h) == want


def test_every_line_is_in_the_rom(made):
    _, new, entries, _ = made
    copies = {}
    for _, f in mess.files(bytes(new.getFileByName("files.brp"))):
        for block in mess.blocks(f):
            for i, s in mess.strings(block, 4):
                copies.setdefault(i, set()).add(s)
    wrong = [e["id"] for e in entries if e["en"] and not e["id"].startswith("misc")
             and copies.get(int(e["id"], 16)) != {mess.encode(e["en"])}]
    assert not wrong


def test_no_line_without_english(made):
    unused = {e["id"] for e in json.loads((ROOT / "script" / "unused.json").read_text(encoding="utf-8"))}
    # a line that is only run-time inserts ({FA80}: the player's name) needs none
    assert not [e["id"] for e in made[2] if not e["en"] and e["id"] not in unused
                and re.sub(r"\{[^}]*\}", "", e["jp"]).strip()]
