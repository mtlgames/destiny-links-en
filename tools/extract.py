"""extract.py: write script/ from the dump. Refuses to run over an existing script/, so it never drops English.

    python -X utf8 tools/extract.py         needs work/lua (tools/luafold.py) for the speakers of the story demos

script/quest/qNNN.json   everything said or shown for one quest, in id order
script/npc.json          greetings and small talk outside quests
script/names.json        names of people
script/demo/<block>.json story demos, by text block
script/data/<block>.json items, skills, menus..., by text block
script/unused.json       developer labels no table refers to
script/misc.json         text outside the text blocks (docs/re/text.md); its ids are not text ids
"""
import json
import re
import sys
from collections import defaultdict

import ndspy.rom

import dbrec
import mess
from check_rom import ROOT, check

ROM = ROOT / "rom" / "Destiny Links (Japan).nds"
SCRIPT = ROOT / "script"
NPC = re.compile(rb"<CLASSNAME>NPCINFO</><INFONAME>(\w+)</>((?:<\w+>[^<]*</>)*)")
QUEST = re.compile(rb"<CLASSNAME>QUESTINFO</><INFONAME>(\w+)</>(.*?)(?=<CLASSNAME>|\Z)", re.S)
FIELD = re.compile(rb"<(\w+)>(\d+)</>")
DEMOTALK = re.compile(r'"lua/components/demotalkproc\.lua", (\d+), (\d+)\)')
MISC = [
    ("lua/menu/shopscoreboard.lua", "合計", ""),
    ("lua/menu/shopnetwork.lua", " 参加リスト ", "title of a player list, two uses"),
    ("lua/components/talkproc.lua", " >>>容姿変更カスタム", "looks like a debug entry"),
    ("banner", "デスティニー リンクス\nバンダイナムコゲームス", "game title and publisher in the DS menu"),
    ("arm9", "なまえ", "UTF-16, at most 7 characters; guess: the default wireless name"),
    ("lua/menu/shopgame.lua", " " * 10, "room for the monster icon before its name; our half-width space is narrower, the full-width one is not"),
]


def fields(rx, d):
    return {k.decode(): int(v) for k, v in rx.findall(d)}


class Script:
    def __init__(self, archive):
        self.text, self.home, self.tables = {}, defaultdict(set), {}
        self.names, self.quest, self.box, self.eventbars = set(), {}, {}, []
        self.speaker, self.note = defaultdict(set), {}
        for _, d in mess.files(archive):
            for b in mess.blocks(d):
                for i, raw in mess.strings(b):
                    self.text[i] = mess.decode(raw)
                    self.home[i].add(b.name)
            for name, rows, head in dbrec.tables(d):
                head = [h.decode("ascii") for h in head]
                self.tables.setdefault(name, [dict(zip(head, r)) for r in rows])
            self.talk(d)
        self.database()
        for p in sorted((ROOT / "work" / "lua").rglob("*.lua")):
            for m in DEMOTALK.finditer(p.read_text(encoding="utf-8")):
                self.say(int(m[1]), int(m[2]))

    def say(self, i, who):
        self.speaker[i].add(who)
        self.names.add(who)

    def of_quest(self, i, number, box=None, note=None):
        """The first quest that uses an id keeps it."""
        if i and number <= 120 and self.quest.setdefault(i, number) == number and note:
            self.note.setdefault(i, note)
        if i and box:
            self.box[i] = box

    def talk(self, d):
        """NPCINFO: who stands on a stage and the greetings. QUESTINFO: the player's choice (SELECT) and the reply."""
        who = {}
        for m in NPC.finditer(d):
            f = fields(FIELD, m[2])
            who[m[1]] = f["NAME"]
            for k in range(1, 5):
                self.say(f[f"HELLO{k}"], f["NAME"])
                self.box[f[f"HELLO{k}"]] = "TALK"
        for m in QUEST.finditer(d):
            for q in m[2].split(b"<QUEST><NUMBER>")[1:]:
                f = fields(FIELD, b"<NUMBER>" + q.split(b"<CHECK>")[0].split(b"<GET>")[0])
                name = who[m[1]]
                step = f"step {f['STEP']}"
                self.say(f["TEXT"], name)
                self.of_quest(f["TEXT"], f["NUMBER"], "TALK", step)
                self.of_quest(f["SELECT"], f["NUMBER"], "SELECT", f"{step}, choice when talking to {self.text[name]}")
                self.note.setdefault(f["SELECT"], f"choice when talking to {self.text[name]}")
                self.eventbars.append((f["NUMBER"], f["EVENTBAR"]))

    def database(self):
        t = self.tables
        for q in t["DBQUEST"]:
            n = q["UNIQID"]
            self.of_quest(q["TITLE"], n, note="quest title")
            self.eventbars.append((n, q["EVENTBAR"]))
            for k in range(1, 9):
                if q[f"STEP{k}"]:
                    s = t["DBQUESTSTEP"][q[f"STEP{k}"] - 1]
                    self.of_quest(s["TITLE"], n, note=f"step {k} goal")
                    self.of_quest(s["TALK"], n, note=f"step {k} talk, repeated in the quest log")
                    self.say(s["TALK"], s["NPCNAME"])
        for n, e in sorted(self.eventbars):
            for k in range(1, 5):
                if e:
                    self.of_quest(t["DBEVENTBAR"][e - 1][f"MES{k}ID"], n, note="event bar message")
        for c in t["DBCREW"]:
            self.say(c["APPEALNO"], c["NAME"])
            self.note[c["TEXTNO"]] = f"about {self.text[c['NAME']]}"
        for rows in t.values():  # an item's description names its item
            for r in rows:
                for col in r:
                    if col.endswith("NAMENO") and r.get(col.replace("NAMENO", "TEXTNO")):
                        self.note.setdefault(r[col.replace("NAMENO", "TEXTNO")], f"about {self.text.get(r[col], '')}")

    def path(self, i):
        home = self.home[i]
        stage = {b for b in home if re.fullmatch(r"Q\d+", b)}
        if i in self.quest:
            return f"quest/q{self.quest[i]:03d}"
        if i in self.names:
            return "names"
        if home <= {"QUESTTITLE", "QUESTSTEP"}:
            return "unused"
        if stage:
            return "npc"
        block, = home
        return ("demo/" if block.startswith("DEMO") else "data/") + block

    def entry(self, i):
        e = {"id": f"{i:04X}", "jp": self.text[i], "en": ""}
        if who := " / ".join(sorted(self.text[w] for w in self.speaker[i] if w)):
            e["speaker"] = who
        e["box"] = "NAME" if i in self.names else self.box.get(i) or min(self.home[i])
        if self.note.get(i):
            e["note"] = self.note[i].replace("\n", " ")
        return e

    def files(self):
        out = defaultdict(list)
        for i in sorted(self.text):
            out[self.path(i)].append(self.entry(i))
        out["misc"] = [{"id": f"misc{n}", "jp": jp, "en": "", "box": where, "note": note}
                       for n, (where, jp, note) in enumerate(MISC, 1)]
        return out


def load():
    """Every entry of script/, misc.json included."""
    return [e for p in sorted(SCRIPT.rglob("*.json")) for e in json.loads(p.read_text(encoding="utf-8"))]


def main():
    check()
    if SCRIPT.exists():
        sys.exit(f"{SCRIPT} exists: move it away first, its English would be lost")
    if not (ROOT / "work" / "lua").is_dir():
        sys.exit("work/lua is missing: run tools/luafold.py")
    files = Script(bytes(ndspy.rom.NintendoDSRom.fromFile(str(ROM)).getFileByName("files.brp"))).files()
    for name, entries in files.items():
        p = SCRIPT / f"{name}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(entries, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(sum(map(len, files.values())), "entries in", len(files), "files")


if __name__ == "__main__":
    main()
