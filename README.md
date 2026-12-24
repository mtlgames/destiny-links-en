# Destiny Links English translation

Unofficial English fan translation of **Destiny Links** (Nintendo DS, Namco Bandai Games, 2009): the source text and tools
that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue, quests, cutscenes | Translated |
| Menus, items, monster guide, records, system messages | Translated |
| Graphics with text (titles, signs, buttons, banners) | Translated; the title logo was already in English |
| Name entry | Translated; the keyboard opens on Letters, the Japanese tabs are still there |
| Staff roll | Translated |
| Opening movie | Not re-encoded: its logo keeps a small kana line |
| Nintendo's Wi-Fi setup program | Left in Japanese |

Known issues: see [Issues](../../issues).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `gfx/` | Text drawn as graphics: what is redrawn, where and in which style. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/destiny-links-en
cd destiny-links-en
# copy your dump to: rom/Destiny Links (Japan).nds
#   (67,108,864 bytes, CRC32 DD24011F, MD5 603d97d9fb16c7aa7554d0f25d03baad,
#   SHA-1 befdcc136026015e9b896d732df907c728c0eb47; the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py                          # -> build/destiny-links_en.nds
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Namco Bandai Games' and is included only so
the translation can be checked against it. Destiny Links is (c) Namco Bandai Games; this project is not affiliated with them.
Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
