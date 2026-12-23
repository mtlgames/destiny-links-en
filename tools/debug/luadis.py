"""luadis.py: lists the bytecode of one of the game's Lua 5.1 scripts, constants written out.

    python -X utf8 tools/debug/luadis.py lua/menu/shopgame.lua [WORD]    only the functions that use the constant WORD
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gfxtext  # noqa: E402

OPS = ("MOVE LOADK LOADBOOL LOADNIL GETUPVAL GETGLOBAL GETTABLE SETGLOBAL SETUPVAL SETTABLE NEWTABLE SELF ADD SUB MUL DIV "
       "MOD POW UNM NOT LEN CONCAT JMP EQ LT LE TEST TESTSET CALL TAILCALL RETURN FORLOOP FORPREP TFORLOOP SETLIST CLOSE "
       "CLOSURE VARARG").split()


class Reader:
    """Chunk header 1B 4C 75 61 51 00 01 04 04 04 08 00: 4-byte ints and sizes, 8-byte numbers."""

    def __init__(self, d):
        self.d, self.p, self.found = d, 12, []

    def take(self, fmt):
        v = struct.unpack_from(fmt, self.d, self.p)
        self.p += struct.calcsize(fmt)
        return v

    def u32(self):
        return self.take("<I")[0]

    def text(self):
        n = self.u32()
        self.p += n
        return self.d[self.p - n:self.p - 1].decode("cp932", "replace") if n else ""

    def constant(self):
        t = self.take("<B")[0]
        return None if t == 0 else bool(self.take("<B")[0]) if t == 1 else self.take("<d")[0] if t == 3 else self.text()

    def function(self, name="main"):
        self.text()
        line = self.take("<2I4B")[0]
        code_at = self.p + 4
        code = self.take(f"<{self.u32()}I")
        ks = [self.constant() for _ in range(self.u32())]
        self.found.append((name, line, code_at, code, ks))
        for i in range(self.u32()):
            self.function(f"{name}.{i}")
        lines = self.u32()  # not in one line: += reads p before u32() moves it
        self.p += 4 * lines
        for _ in range(self.u32()):
            self.text()
            self.p += 8
        for _ in range(self.u32()):
            self.text()


def listing(code, ks):
    def r(x):
        return repr(ks[x - 256]) if x >= 256 else f"r{x}"
    for i, c in enumerate(code):
        op, a, cc, b, bx = OPS[c & 63], c >> 6 & 255, c >> 14 & 511, c >> 23, c >> 14
        if op in ("LOADK", "GETGLOBAL", "SETGLOBAL"):
            yield f"{i} {op} r{a} {ks[bx]!r}"
        elif op in ("JMP", "FORLOOP", "FORPREP"):
            yield f"{i} {op} r{a} -> {i + 1 + bx - 131071}"
        elif op in ("CALL", "TAILCALL", "RETURN", "MOVE", "GETUPVAL", "LOADBOOL", "NEWTABLE", "CLOSURE"):
            yield f"{i} {op} r{a} {b} {cc}"
        elif op in ("EQ", "LT", "LE"):
            yield f"{i} {op} {a} {r(b)} {r(cc)}"
        else:
            yield f"{i} {op} r{a} {r(b)} {r(cc)}"


if __name__ == "__main__":
    reader = Reader(gfxtext.disk(sys.argv[1]))
    reader.function()
    for name, line, at, code, ks in reader.found:
        if len(sys.argv) < 3 or sys.argv[2] in ks:
            print(f"## {name}, source line {line}, code at {at:#x}")
            print("\n".join(listing(code, ks)))
