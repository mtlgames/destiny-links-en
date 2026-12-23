"""dbrec.py: read the DATABASEINFO tables inside <INF (.bxi) files. Format notes: docs/re/archive.md.

    python -X utf8 tools/dbrec.py                 list every table: archive entry, name, rows x columns
    python -X utf8 tools/dbrec.py TABLE [ENTRY]   print a table as TSV (first copy, or the one in archive entry ENTRY)
"""
import re
import struct
import sys
from pathlib import Path

BRP = Path(__file__).resolve().parents[1] / "work" / "unpacked" / "brp"
TABLE = re.compile(rb"<CLASSNAME>DATABASEINFO</><INFONAME>([^<]+)</>")
PART = re.compile(rb"#*<IMPORT><ID>(\w+)</><SIZE>(\d+)</><DATA>")
STR_TAG = 0x7374  # "ts" in the high half of a cell: the low half is a string number


def tables(d):
    """(name, rows) for every table of one decompressed .bxi; a cell is an int or bytes."""
    for m in TABLE.finditer(d):
        part, p = {}, m.end()
        while t := PART.match(d, p):
            s = -(-t.end() // 32) * 32
            p = s + int(t[2])
            part[t[1].decode()] = d[s:p]
            p += 6
        if not {"S32", "STR"} <= part.keys():
            continue
        st = part["STR"]
        offs = struct.unpack_from(f"<{struct.unpack_from('<I', st)[0]}I", st, 4)
        strs = [st[o:st.index(0, o)] for o in offs]
        rows, cols = struct.unpack_from("<2I", part["S32"])
        cells = struct.unpack_from(f"<{rows * cols}i", part["S32"], 8)
        cells = [strs[c & 0xFFFF] if c >> 16 == STR_TAG else c for c in cells]
        yield m[1].decode(), [cells[i * cols:(i + 1) * cols] for i in range(rows)], strs[:cols]


def show(c):
    return c.decode("cp932", "backslashreplace") if isinstance(c, bytes) else str(c)


def main(args):
    for f in sorted(BRP.glob(f"{int(args[1]):04d}_*.bin" if len(args) > 1 else "*.bin")):
        d = f.read_bytes()
        if b"DATABASEINFO" not in d:
            continue
        for name, rows, head in tables(d):
            if not args:
                print(f.stem[:4], name, f"{len(rows)}x{len(head)}", " ".join(map(show, head)), sep="\t")
            elif name == args[0]:
                print("\t".join(map(show, head)))
                for r in rows:
                    print("\t".join(map(show, r)))
                return 0
    return 1 if args else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
