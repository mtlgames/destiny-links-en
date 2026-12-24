"""textgroups.py: which kind of box every text id is drawn in -> docs/re/textgroups.tsv (id, groups). docs/boxes.tsv has the sizes.

    python -X utf8 tools/textgroups.py        needs work/unpacked (tools/brp.py) and work/lua (tools/luafold.py)

Sources, in order: the data table column that holds the id; the script that loads a constant id, and the next text field it
draws or notice helper it calls; the entry's own `box` in script/.
"""
import re
import sys
from collections import defaultdict

import dbrec
import extract
from check_rom import ROOT

OUT = ROOT / "docs" / "re" / "textgroups.tsv"
UNPACKED = ROOT / "work" / "unpacked"
ITEMS = ("DBMATERIAL", "DBWEAPON", "DBACCESSORIES", "DBITEM", "DBKEYITEM")
COLUMNS = {  # (table, column) -> group
    **{(t, "NAMENO"): "ITEMNAME" for t in ITEMS}, **{(t, "TEXTNO"): "ITEMTEXT" for t in ITEMS},
    ("DBWEAPON", "NAMENO"): "WEAPONNAME",
    **{(t, "NAMENO"): "SKILLNAME" for t in ("DBACTIVESKILL", "DBPASSIVESKILL")},
    **{(t, c): "SKILLTEXT" for t in ("DBACTIVESKILL", "DBPASSIVESKILL") for c in ("TEXTNO", "EFFECTNO")},
    ("DBMONSTER", "NAMENO"): "MONSTERNAME", ("DBMONSTER", "PLACENO"): "MONSTERPLACE", ("DBMONSTER", "TEXTNO"): "MONSTERTEXT",
    ("DBACHIEVEMENTS", "TEXTNO"): "ACHIEVEMENT",
    ("DBEVENTBAR", "MES1ID"): "EVENT", ("DBEVENTBAR", "MES2ID"): "MAILTO", ("DBEVENTBAR", "MES3ID"): "MAILTEXT",
    ("DBEVENTBAR", "MES4ID"): "MAILFROM",
    ("DBQUEST", "TITLE"): "QUESTTITLE", ("DBEVENTBARQUEST", "TITLE"): "QUESTTITLE",
    ("DBQUESTSTEP", "TITLE"): "QUESTSTEP", ("DBQUESTSTEP", "TALK"): "TALK", ("DBQUESTSTEP", "NPCNAME"): "PERSON",
    ("DBMERCENARY", "NAMENO"): "PERSON", ("DBMERCENARY", "TEXTNO"): "TALK", ("DBMERCENARY", "EXERCISENO"): "MERCENARY",
    ("DBMERCENARYACTION", "TEXTNO"): "MERCENARY",
    ("DBCREW", "TEXTNO"): "CREWTEXT", ("DBCREW", "APPEALNO"): "CREWTALK", ("DBCREW", "NAME"): "PERSON",
    ("DBSTAGEPARAM", "DISPNAMEID"): "STAGENAME", ("DBSHIPBUILD", "NAMENO"): "SHIPNAME", ("DBSHIPBUILD", "TEXTNO"): "WINDOW",
    **{("DBSHIPBUILD", f"SHOP{n}NAMENO"): "FACILITY" for n in range(1, 9)},
    **{("DBSHIPBUILD", f"SHOP{n}TEXTNO"): "WINDOW" for n in range(1, 9)},
}
FIELDS = [  # text field name -> group
    (r"TALKTEXT|SYSTEMTEXT", "TALK"), (r"TALKNAMETEXT", "PERSON"), (r"SELECTCH", "SELECT"),
    (r"NOTICETEXT", "NOTICE"), (r"HELPTEXT_A", "HELPLINE"), (r"HELPTEXT|TEXTWINTEXT|MENUWINTEXT", "WINDOW"),
    (r"CHOICETEXT|MENUC\dTEXT|SYSTEMCH", "CHOICE"), (r"ERRORTEXT", "ERROR"), (r"EVENTTEXT", "EVENT"),
    (r"LINE", "CREDITS"), (r"MISSIONTEXT", "MISSION"), (r"MERCENARYTEXT", "MERCENARY"), (r"TITLECH", "CHOICE"),
    (r"CATETEXT", "CATEGORY"), (r"ACHIEVETITLE", "ACHIEVEMENT"), (r"AREANAMETEXT|PLACENAMETEXT", "STAGENAME"),
    (r"\w+", "LABEL"),
]
BOXES = {"TALK": "TALK", "SELECT": "SELECT", "NAME": "PERSON", "STAGEDISPNAME": "STAGENAME", "ENDCREDIT": "CREDITS",
         "QUESTTITLE": "QUESTTITLE", "QUESTSTEP": "QUESTSTEP", "AREANAME": "STAGENAME", "AREATEXT": "WINDOW",
         "DEFAULTMESS": "TALK", "TALKCOMMON": "TALK", "CREWMESS": "TALK", "EVENTBAR": "EVENT", "ERROR": "ERROR"}
SHORT = {"GAMEDATA": "MISSION", "LINKFRIENDACTION": "MERCENARY", "LINKFRIENDNAME": "PERSON", "SHOPMESSAGEINPUT": "CHOICE"}
STEP = re.compile(r'MESS\("GETMESSAGE", (\d+),|FONT\("SET", \(?"(\w+)"|\bfunc(choice|notice)proc\w*\(\w+, \w+(?:, (\d+), (\d+))?')


def tables():
    for p in (UNPACKED / "brp").iterdir():
        d = p.read_bytes()
        if d[:4] == b"<INF":
            yield from dbrec.tables(d)


def from_scripts():
    """{id: groups} for the constant ids in the game's scripts."""
    out = defaultdict(set)
    for p in (ROOT / "work" / "lua").rglob("*.lua"):
        waiting = []
        for m in STEP.finditer(p.read_text(encoding="utf-8")):
            if m[1]:
                waiting.append(int(m[1]))
                continue
            group = "NOTICE" if m[3] else next(g for rx, g in FIELDS if re.match(rx, m[2]))
            for i in waiting:
                out[i].add(group)
            waiting = []
            for i in filter(None, (m[4], m[5])):
                out[int(i)].add("CHOICE")
    return out


def main():
    groups = defaultdict(set)
    for name, rows, head in tables():
        for k, col in enumerate(head):
            if group := COLUMNS.get((name, col.decode("ascii"))):
                for r in rows:
                    if r[k]:
                        groups[r[k]].add(group)
    traced, guessed = from_scripts(), defaultdict(list)
    lines = []
    for e in sorted(extract.load(), key=lambda e: e["id"]):
        if e["id"].startswith("misc"):
            continue
        i = int(e["id"], 16)
        g = groups.get(i) or traced.get(i)
        if e["box"] in ("TALK", "SELECT", "NAME"):  # known from the stage data; a table can add a second box
            g = (g or set()) | {BOXES[e["box"]]}
        if not g:
            g = {"TALK" if e["box"].startswith("DEMO") else BOXES.get(e["box"], "")}
            if g == {""}:  # a computed id: explanations are 3-line windows, the rest short labels
                g = {"WINDOW" if "\n" in e["jp"] else SHORT.get(e["box"], "LABEL")}
                guessed[e["box"]].append(f"{e['id']} {g} {e['jp']!r}")
        rows = e["jp"].count("\n") + 1
        if e["id"] == "05B1":  # "quit", which talkproc.lua adds to the choices
            g = {"SELECT"}
        if e["id"] == "22DE":  # "Saving", with the turning gears over the right end of the window
            g = {"SAVING"}
        if e["box"] == "MENU4MONSTER" and "属性" in e["jp"]:
            g = {"ELEMENT"}
        if e["box"] == "SHOPSCOREBOARD" and "WINDOW" in g:
            g = {"SCORE"}  # one row of the score window, with its number on the same row
        if e["box"] == "SHOPNETWORK" and (g == {"WINDOW"} or rows > 3 or rows > 1 and "HELPLINE" in g):  # its own windows
            g = {"NETWINDOW" if "WINDOW" in g else "NETNOTICE"}
        lines.append(f"{e['id']}\t{' '.join(sorted(g))}\n")
    OUT.write_text("# id<TAB>groups (tools/textgroups.py)\n" + "".join(lines), encoding="utf-8", newline="\n")
    for box, l in guessed.items():
        print(box, len(l), *(x[:46] for x in l[:4]), sep=" | ")
    return 0


def load():
    """{id: [group]}"""
    return {i: g.split() for i, g in (line.split("\t") for line in OUT.read_text(encoding="utf-8").splitlines()
                                      if line[0] != "#")}


if __name__ == "__main__":
    sys.exit(main())
