"""heapwalk.py: free memory per heap in a main RAM dump (ramdump.lua). Notes: docs/re/text.md, "Memory".

    python -X utf8 tools/heapwalk.py RAM.bin..
"""
import struct
import sys

BASE = 0x02000000
TABLE = 0x02138A48  # seven records of 0x14 bytes: heap handle, size, ...
NAMES = ["up to 16 B", "up to 32 B", "up to 64 B", "general", "main", "fixed", "files"]


def walk(d):
    """[(name, size, free bytes, largest free block)]"""
    def u32(a):
        return struct.unpack_from("<I", d, a - BASE)[0]

    def inside(a):
        return BASE <= a < BASE + len(d) - 16
    for n, name in enumerate(NAMES):
        handle, size = u32(TABLE + 0x14 * n), u32(TABLE + 0x14 * n + 4)
        if not inside(handle) or d[handle - BASE:][:4] != b"HPXE":  # the magic of an expandable heap, little-endian
            yield name, size, None, None
            continue
        free, block, seen = [], u32(handle + 0x24), set()
        while inside(block) and block not in seen:
            seen.add(block)
            free.append(u32(block + 4))
            block = u32(block + 12)
        yield name, size, sum(free), max(free, default=0)


if __name__ == "__main__":
    for path in sys.argv[1:]:
        print(path)
        for name, size, free, largest in walk(open(path, "rb").read()):
            print(f"  {name:12} {size:8}", "no block list" if free is None else f"free {free:8}  largest {largest:8}")
