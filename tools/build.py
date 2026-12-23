"""build.py: build/destiny-links_en.nds from the dump. No edits yet, so the output equals the dump."""
import hashlib
import sys

import ndspy.rom

import brp
import ndsrom
from check_rom import ROOT, check

ROM = ROOT / "rom" / "Destiny Links (Japan).nds"
OUT = ROOT / "build" / "destiny-links_en.nds"


def build(orig, edits):
    """The ROM image with the unpacked files.brp entries in edits = {path hash: bytes} replaced."""
    rom = ndspy.rom.NintendoDSRom(orig)
    rom.setFileByName("files.brp", brp.rebuild(rom.getFileByName("files.brp"), edits))
    return ndsrom.save(rom, orig)


def main():
    check()
    out = build(ROM.read_bytes(), {})
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(out)
    print(OUT.relative_to(ROOT), len(out), "bytes, sha1", hashlib.sha1(out).hexdigest())


if __name__ == "__main__":
    sys.exit(main())
