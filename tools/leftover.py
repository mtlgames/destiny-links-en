"""leftover.py: Japanese still in the text blocks of the built ROM. Exit 1 when there is any.

    python -X utf8 tools/leftover.py [ROM]

The archive is compressed, so the skill's jp_left.py sees none of it. script/unused.json (labels no player sees) is left out.
"""
import json
import re
import sys

import ndspy.rom

import mess
from check_rom import ROOT

JAPANESE = re.compile(r"[ぁ-ゖァ-ヺ一-鿿]")


def main(rom):
    unused = {int(e["id"], 16) for e in json.loads((ROOT / "script/unused.json").read_text(encoding="utf-8"))}
    archive = bytes(ndspy.rom.NintendoDSRom.fromFile(rom).getFileByName("files.brp"))
    seen, left = set(), {}
    for _, f in mess.files(archive):
        for block in mess.blocks(f):
            for i, raw in mess.strings(block, 4):
                seen.add(i)
                text = mess.decode(raw)
                if i not in unused and JAPANESE.search(text):
                    left[i] = text
    for i, text in sorted(left.items()):
        print(f"{i:04X}\t{text!r}")
    print(f"{rom}: {len(seen)} strings, {len(left)} with Japanese")
    return 1 if left or not seen else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "build/destiny-links_en.nds"))
