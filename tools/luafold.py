"""luafold.py: decompile the game's Lua 5.1 bytecode and fold the register shuffling into readable one-line calls.

    python -X utf8 tools/luafold.py [OUTDIR]      default work/lua; needs java and work/dl/unluac/unluac.jar

unluac (https://sourceforge.net/projects/unluac/, tested with 2025_12_23) prints one register move per line because the
scripts carry no debug names. Folding is textual and for reading only: `be.com("X", ...)` is printed as `X(...)`.
"""
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JAR = ROOT / "work" / "dl" / "unluac" / "unluac.jar"
REG = re.compile(r'"(?:[^"\\]|\\.)*"|\b[LA]\d+_\d+\b')


def sub(expr, env, used):
    def one(m):
        t = m.group()
        if t in env:
            used.add(t)
            v = env[t]
            return v if re.fullmatch(r'[\w.\-"{}]+|"[^"]*"|[\w.]+\(.*\)', v) else f"({v})"
        return t
    return REG.sub(one, expr)


def fold(text):
    out, env, used, indent = [], {}, set(), ""

    def emit(s):
        s = re.sub(r'\bbe\.com\("(\w+)"(?:, )?', r"\1(", s)
        out.append(indent + s)

    def flush():
        for r, v in env.items():
            if r not in used:
                emit(f"{r} = {v}")
        env.clear()
        used.clear()

    for line in text.splitlines():
        s = line.strip()
        if not s or re.fullmatch(r"local [LA\d_, ]+", s):
            continue
        indent = line[:len(line) - len(line.lstrip())]
        m = re.fullmatch(r"(?:local )?([LA]\d+_\d+) = (.*)", s)
        if m and not m[2].startswith("function"):
            v = sub(m[2], env, used)
            if m[1] in env and m[1] not in used and "(" in env[m[1]]:
                emit(env[m[1]])  # a call whose result nobody read
            used.discard(m[1])
            env.pop(m[1], None)
            env[m[1]] = v
            continue
        m = re.fullmatch(r"([\w., ]+) = (.*)", s)
        if m and not m[2].startswith("function"):
            v, dst = sub(m[2], env, used), m[1]
            for r in re.findall(r"[LA]\d+_\d+", dst):
                env.pop(r, None)
            emit(f"{dst} = {v}")
            continue
        if re.match(r"(if|elseif|while|until|for|else|end|goto|::|return|break|function|repeat|do)\b|::", s):
            if s.startswith("function"):
                env.pop(re.match(r"function ([\w.]*)", s)[1], None)
            else:
                s = sub(s, env, used)
            flush()
            emit(s)
            continue
        emit(sub(s, env, used))
    flush()
    return "\n".join(out) + "\n"


def one(job):
    src, dst = job
    r = subprocess.run(["java", "-jar", str(JAR), str(src)], capture_output=True, text=True, encoding="utf-8")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(fold(r.stdout), encoding="utf-8")
    return dst.name if r.returncode or not r.stdout else None


def main(out):
    up = ROOT / "work" / "unpacked"
    jobs = []
    for line in (up / "brp.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        c = line.split("\t")
        if c[7] == "1b4c7561":
            jobs.append((up / "brp" / f"{int(c[0]):04d}_{c[1]}.bin", out / (c[8].removeprefix("lua/") or f"unnamed/{c[0]}.lua")))
    with ThreadPoolExecutor(6) as ex:
        bad = [b for b in ex.map(one, jobs) if b]
    print(len(jobs), "scripts,", len(bad), "failed", *bad)
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "work" / "lua"))
