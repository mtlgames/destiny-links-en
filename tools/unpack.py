"""unpack.py: dump arm9/arm7, overlays (decompressed) and the NitroFS tree of the ROM to work/unpacked/, print an inventory."""
import collections
import os
import sys
from pathlib import Path

import ndspy.codeCompression
import ndspy.rom

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Destiny Links (Japan).nds"


def main(out=ROOT / "work" / "unpacked"):
    r = ndspy.rom.NintendoDSRom.fromFile(str(ROM))
    print(r.name, r.idCode, r.developerCode, "arm9", len(r.arm9), hex(r.arm9RamAddress), "arm7", len(r.arm7),
          "files", len(r.files))
    (out / "ov").mkdir(parents=True, exist_ok=True)
    arm9 = ndspy.codeCompression.decompress(r.arm9)
    print("arm9 decompressed", len(arm9))
    (out / "arm9.bin").write_bytes(arm9)
    (out / "arm7.bin").write_bytes(r.arm7)
    for i, o in r.loadArm9Overlays().items():
        (out / "ov" / f"ov{i:03d}.bin").write_bytes(o.data)
        print("ov", i, hex(o.ramAddress), len(o.data), "compressed", o.compressed)
    groups = collections.defaultdict(lambda: [0, 0])
    for i, data in enumerate(r.files):
        name = r.filenames.filenameOf(i)
        if not name:
            continue  # overlay files have no name
        path = out / "fs" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        g = groups[os.path.dirname(name), os.path.splitext(name)[1], bytes(data[:4])]
        g[0] += 1
        g[1] += len(data)
    lines = [f"{k[0]}\t{k[1]}\t{k[2]!r}\t{v[0]}\t{v[1]}" for k, v in sorted(groups.items())]
    (out / "inventory.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(len(lines), "groups in inventory.tsv")


if __name__ == "__main__":
    sys.exit(main())
