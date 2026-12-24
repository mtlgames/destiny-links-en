"""build.py: build/destiny-links_en.nds from the dump and script/. A line without English keeps its Japanese."""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

import ndspy._common
import ndspy.rom

import brp
import extract
import font
import mess
import ndsrom
from check_rom import ROOT, check

ROM = ROOT / "rom" / "Destiny Links (Japan).nds"
OUT = ROOT / "build" / "destiny-links_en.nds"
ARM9 = [  # (address, original word, new word)
    # Text lookup: add r0, r2, r0 -> add r0, r2, r0, lsl #2. Text offsets count 4-byte steps, so a block holds 256 KB.
    (0x02066D94, 0xE0820000, 0xE0820100),
]
LUA = [  # (script, file offset, original instruction, new one)
    # keybrdmode = 1 -> 3: the name and message keyboards open on Letters instead of Hiragana
    ("lua/menu/charamake.lua", 0xCA4, 0x00004001, 0x000DC001),
    ("lua/menu/shopmessageinput.lua", 0x14EC, 0x00004001, 0x002D8001),
    # the string "  " before each row -> one full-width space: it keeps its 12 px, ASCII spaces are 3 px now
    ("lua/menu/shopscoreboard.lua", 0x40A8, 0x00202000, 0x00408100),
]


def build(orig, edits, entries=()):
    """The ROM image with the unpacked files.brp entries in edits = {path hash: bytes} replaced, then the script's."""
    rom = ndspy.rom.NintendoDSRom(orig)
    archive = bytes(rom.getFileByName("files.brp"))
    edits = dict(edits)
    if cut := [e["id"] for e in entries if set("<>\\") & set(e["en"])]:
        raise ValueError(f"the game ends a string at an ASCII < or >, and \\ is not for text: {cut[:9]}")
    if any(e["en"] for e in entries):
        texts = {int(e["id"], 16): mess.encode(e["en"] or e["jp"]) for e in entries if not e["id"].startswith("misc")}
        for h, d in mess.files(archive):
            d = edits.get(h, d)
            if (new := mess.replace(d, texts, unit=4)) != d:
                edits[h] = new
        arm9 = bytearray(rom.arm9)
        for addr, old, new in ARM9:
            if arm9[addr - 0x02000000:][:4] != struct.pack("<I", old):
                raise ValueError(f"arm9 {addr:#x} is not the word the patch expects")
            struct.pack_into("<I", arm9, addr - 0x02000000, new)
        rom.arm9 = bytes(arm9)
        for path, off, old, new in LUA:
            h = brp.name_hash(path)
            d = bytearray(edits.get(h) or unpacked(archive, h))
            if struct.unpack_from("<I", d, off)[0] != old:
                raise ValueError(f"{path} {off:#x} is not the instruction the patch expects")
            struct.pack_into("<I", d, off, new)
            edits[h] = bytes(d)
        h = brp.name_hash(font.ENTRY)
        edits[h] = font.proportional(edits.get(h) or unpacked(archive, h))
        for e in entries:
            if e["id"].startswith("misc") and e["en"]:
                misc(rom, archive, edits, e["box"], e["jp"], e["en"])
    rom.setFileByName("files.brp", brp.rebuild(archive, edits))
    return ndsrom.save(rom, orig)


def unpacked(archive, h):
    _, off, end, kind, size = next(x for x in brp.entries(archive) if x[0] == h)
    return brp.unpack_one((h, archive[off:end], kind, size))[1]


def graphics(orig):
    """The redrawn pictures of gfx/, as edits for build()."""
    import gfxtext
    archive = bytes(ndspy.rom.NintendoDSRom(orig).getFileByName("files.brp"))
    known = {x[0] for x in brp.entries(archive)}

    def read(path):
        h = brp.name_hash(path)
        return unpacked(archive, h) if h in known else None
    return {brp.name_hash(p): d for p, d in gfxtext.edits(read).items()}


def misc(rom, archive, edits, where, jp, en):
    """One line of script/misc.json."""
    if where == "banner":
        b = bytearray(rom.iconBanner)
        title = en.encode("utf-16le")
        if len(title) > 0xFE:
            raise ValueError(f"banner title too long: {en!r}")
        for lang in range(6):
            b[0x240 + lang * 0x100:0x340 + lang * 0x100] = title.ljust(0x100, b"\0")
        struct.pack_into("<H", b, 2, ndspy._common.crc16(b[0x20:0x840]))
        rom.iconBanner = bytes(b)
    elif where == "arm9":
        old, new = (s.encode("utf-16le").ljust(16, b"\0") for s in (jp, en))
        if len(new) > 16 or new[-2:] != b"\0\0" or rom.arm9.count(old) != 1:
            raise ValueError(f"arm9 text does not fit or is not there: {en!r}")
        rom.arm9 = rom.arm9.replace(old, new)
    else:
        h = brp.name_hash(where)
        d = edits.get(h) or unpacked(archive, h)
        if lua_string(jp) not in d:
            raise ValueError(f"{where} has no constant {jp!r}")
        edits[h] = d.replace(lua_string(jp), lua_string(en))


def lua_string(s):
    """A string constant in Lua 5.1 bytecode."""
    raw = mess.encode(s)
    return struct.pack("<BI", 4, len(raw) + 1) + raw + b"\0"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--qa", metavar="JSON", help="{id: text} lines that replace the script's, for a test build")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    check()
    import layout  # it measures with the font this module writes
    entries = layout.load()
    if a.qa:
        qa = json.loads(Path(a.qa).read_text(encoding="utf-8"))
        if unknown := qa.keys() - {e["id"] for e in entries}:
            sys.exit(f"--qa: no such ids: {sorted(unknown)[:9]}")
        if a.out == OUT:
            sys.exit("--qa needs --out: it must not replace the real build")
        entries = [e | {"en": qa.get(e["id"], e["en"])} for e in entries]
    orig = ROM.read_bytes()
    out = build(orig, graphics(orig), entries)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_bytes(out)
    # For textcover.py: the viewer logs text ids, so an id is its own address. misc lines are not in the id table.
    ids = sorted({e["id"] for e in entries if e["jp"] and not e["id"].startswith("misc")})
    (a.out.parent / "strings.tsv").write_text("".join(f"{i}\t{i}\n" for i in ids), encoding="ascii", newline="\n")
    print(a.out, len(out), "bytes, sha1", hashlib.sha1(out).hexdigest())


if __name__ == "__main__":
    sys.exit(main())
