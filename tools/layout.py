"""layout.py: breaks the English of script/ into the lines and pages of its box. The script holds plain sentences.

In an `en` field `\\n` is a break that must stay (lists, a title on its own line) and `{page}` a page the writer wants.
Everything else is wrapped here: as few lines as possible, evenly filled (most boxes are centred). Dialogue that needs
more than the box's lines goes on to a new page, at the end of a sentence if it can: the game counts the pages of a
dialogue text itself (GETPAGECOUNT in talkproc.lua). Every other box has one page, so too much text is an error there.
"""
import functools
import re

import extract
import marker
import textgroups
import width_gate

PAGED = {"TALK"}  # boxes that can take a page more than the Japanese has
WORD = re.compile(r"(?:＜[^＞\n]{1,20}＞|Medicine \d+|\S)+")  # what a line break must not split
SENTENCE = re.compile(r"(?<=[.!?~\"')])\s+(?=[\"'(A-Z0-9{])")


@functools.cache
def measures():
    """(boxes, advances, groups per id)"""
    return marker.boxes(), marker.advances(), textgroups.load()


def box(entry):
    """(px, lines, paged) of the tightest box this entry is drawn in; None for script/misc.json."""
    boxes, _, groups = measures()
    if entry["id"].startswith("misc"):
        return None
    names = groups[entry["id"]]
    return min(boxes[g][0] for g in names), min(boxes[g][1] for g in names), set(names) <= PAGED


def width(line):
    return width_gate.width(line, measures()[1])


def wrap(text, px):
    """`text` in as few lines of px pixels as it needs, the lines as even as they can be. A word wider than px stays."""
    words = WORD.findall(text)
    n = len(words)
    best = [(0, 0, 0)] + [None] * n  # per word count: (lines, sum of squared gaps, start of the last line)
    for end in range(1, n + 1):
        for start in range(end - 1, -1, -1):
            w = width(" ".join(words[start:end]))
            if w > px and start < end - 1:
                break
            lines, cost, _ = best[start]
            # a sentence's first "A" alone at the end of a line reads badly
            loose = (px // 4) ** 2 if end < n and end - start > 1 and words[end - 1] == "A" else 0
            option = lines + 1, cost + max(0, px - w) ** 2 + loose, start
            if best[end] is None or option < best[end]:
                best[end] = option
    out, end = [], n
    while end:
        start = best[end][2]
        out.insert(0, " ".join(words[start:end]))
        end = start
    return out or [""]


def rows(text, px):
    return [r for part in text.split("\n") for r in wrap(part, px)]


def pages(text, px, lines):
    """One page of the script as the pages it needs."""
    if len(rows(text, px)) <= lines or "\n" in text:
        got = rows(text, px)
        return ["\n".join(got[i:i + lines]) for i in range(0, len(got), lines)]
    out, page = [], ""
    for s in SENTENCE.split(text):
        both = f"{page} {s}".strip()
        if len(wrap(both, px)) <= lines:
            page = both
            continue
        if page:
            out.append(page)
        page = s
        while len(got := wrap(page, px)) > lines:  # one sentence longer than a page
            out.append(" ".join(got[:lines]))
            page = " ".join(got[lines:])
    return ["\n".join(wrap(p, px)) for p in out + [page]]


def fit(entry, en=None):
    """The English of an entry as the build writes it."""
    en = entry["en"] if en is None else en
    size = box(entry)
    if not en or not size:
        return en
    if measures()[2][entry["id"]] == ["FACILITY"]:
        return " " + en  # the list's cursor covers the first 2 px
    if measures()[2][entry["id"]] == ["SELECT"] and width(" " + en) <= size[0]:
        return " " + en  # the cursor touches the first letter
    if size[1] == 1:
        return en
    px, lines, paged = size
    if paged:
        return "{page}".join(p for page in en.split("{page}") for p in pages(page.strip(), px, lines))
    return "{page}".join("\n".join(rows(page.strip(), px)) for page in en.split("{page}"))


def load():
    """extract.load() with the English laid out."""
    return [{**e, "en": fit(e)} for e in extract.load()]
