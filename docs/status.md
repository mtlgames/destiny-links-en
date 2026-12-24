# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release: done. v1.0 was published on 2026-12-25 (public repo, GitHub release `v1.0`). All phases are done.
- **Done:**
  - Archive, text blocks, control codes, font and field sizes are documented in `docs/re/`.
  - Debug tool (`docs/re/debug.md`): warps to every scene in `tools/debug/scenes.tsv` from a cold boot. It patches RAM only,
    so it needs nothing in the build. `tools/tour.py` runs all scenes, or the routes of `tools/debug/*_routes.tsv`.
  - Script: 8,560 entries translated, reviewed in 91 batches and read again by chapter (21 story reviews).
    `script/unused.json` (370 developer labels) stays Japanese on purpose.
  - Graphics: every row of `docs/re/graphics.tsv` is drawn by `tools/gfxtext.py` from `gfx/*.tsv`.
    `gfx/menus.tsv` and `gfx/hit.tsv` are generated: edit `gfx/menus_gen.py` and `gfx/hit_gen.py`.
  - Build: `tools/build.py` puts in text, font, graphics, one arm9 word (256 KB text blocks) and a few Lua bytes (keyboards open
    on Letters, the scoreboard's indent).
  - Font: proportional ASCII by the font's own width table; full-width Latin letters, which the keyboard types, use the same glyphs.
  - Phase 8: 232 scenes and all text blocks shot on the release build, sheets reviewed beside the original's; no open issue on
    950 scene sheets and 409 text sheets (`tools/qa_check.py`). Findings that were the original's own behaviour are in the
    non-bug list of `docs/visual-qa-brief.md`. Centred boxes measured with `inkbox.py`, 0 to 2 px off.
  - Phase 9: two playtest waves by agents (rc1 all chapters, rc2 with quests open through `tools/debug/queststates.py`), every
    finding fixed or ruled in `docs/bugs.md`; every line changed since the story pass read again (`tools/story_recheck.py`).
    `release/Destiny_Links_EN_v1.0.zip` built and verified by `tools/release.py --version 1.0` (`release/` is gitignored).
    The v1.0 build (sha1 c5fd6c60) differs from rc2 in wording only; it was toured, and the user played it for about 8 minutes
    without filing a report (save and text log: `work/qa/human/`; start a session: `humanqa.py serve --orca --rom build/destiny-links_en.nds
    --play-arg=--strings=build/strings.tsv --play-arg=--hook=tools/debug/textlog.lua`).
- **Next:** player bug reports (GitHub issues).
  A change to the build needs a new QA round (`docs/re/debug.md` §QA round) and a new version.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. `tools/clean.py --yes` ran after the release: fetch xdelta3 again (the skill's
  `fetch_emu.py`) and build before the next fix (`work/unpacked/` and the box shots are already back). That cleanup also deleted `work/qa/text_gate/` by mistake (manifest
  and verdicts of the 409 text sheets; the sheets are still in `work/qa/text/`), so `tools/qa_check.py` and `tools/release.py` fail until
  the text sheets are reviewed again, which the QA round for the next build does anyway. `tools/clean.py` keeps that folder now.
  Not reached by any playtester: the fight of quest 97 and the rewards of quests 79, 80, 92 and 97. For information:
  `dwc/utility.bin`, Nintendo's own Wi-Fi setup program, stays Japanese; D9 to D11 in `docs/decisions.md` are the agent's calls.
