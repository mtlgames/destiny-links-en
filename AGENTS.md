# Destiny Links (Nintendo DS) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: the SKILL.md in the folder `python tools/skill.py` prints). Read it before ROM, text or QA work.

## Commands (run from repo root)
- Setup:    `git config core.hooksPath tools/hooks`; `python -X utf8 tools/unpack.py`, then `python -X utf8 tools/brp.py` fill `work/unpacked/`
- Build:    `python -X utf8 tools/build.py`        -> build/destiny-links_en.nds (from phase 3; checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Smoke:    `python -X utf8 tools/smoke.py`  (cold boot of the build, or of the dump while there is no build)
- Warp:     `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/destiny-links_en.nds --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='<name>'" --frames 900 --sheet` (from phase 2; scenes: `tools/debug/scenes.tsv`; never ask the user to play to a scene)
- Strings:  `python -X utf8 tools/debug/strings.py 0x26D2 | Q43 | block1911 | all [--rom ROM]` shows text ids in the game's own box (docs/re/debug.md)
- Widths:   `python -X utf8 tools/width_gate.py` (every English line against its box, `docs/boxes.tsv`); `tools/marker.py` + `tools/tour.py` measure the boxes (docs/re/text.md)
- QA gate:  `python -X utf8 tools/qa_check.py` (all of phase 8; how to do a round: docs/re/debug.md §QA round)
- Release:  `python -X utf8 tools/release.py` (from phase 9; patch + verify; never publish without the user)
- Clean:    `python -X utf8 tools/clean.py` (lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original ROM: `rom/Destiny Links (Japan).nds` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Emulator: this repo's own copy in `tools/desmume/` (release `qa-5`, https://github.com/mtlgames/desmume/releases/download/qa-5/desmume-qa-f676d0d-win64.zip; gitignored). Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: 221 blocks in the archive, one global id table; `script/**/*.json` is the source, English goes in `en` (format: docs/re/text.md). Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Keep text as raw codes: `{FA80}` (player name) and the other `FAxx` macros do not survive a cp932 round trip. Every copy of a string id must be written. A text block holds at most 64 KB.
- Emulator slots are shared with other projects on this machine: run emulator jobs in the background and don't raise `EMU_SLOTS`.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
