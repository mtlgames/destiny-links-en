# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release (not started). Phases 0 to 8 are done.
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
  - Phase 8: 231 scenes and all text blocks shot on the current build, sheets reviewed beside the original's; no open issue on
    959 scene sheets and 411 text sheets (`tools/qa_check.py`). The last 10 findings were the original's own behaviour or the
    font's, now in the non-bug list of `docs/visual-qa-brief.md`. Centred boxes measured with `inkbox.py`, 0 to 2 px off.
- **Next:** phase 9: agent playtests on the release candidate (`docs/playtester-brief.md`, reports into `docs/bugs.md`), README
  with the base ROM hashes, `tools/release.py --version X.Y` (exists, not run yet on this build).
  A change to the build needs a new QA round (`docs/re/debug.md` §QA round).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. For information: keyboard input in the emulator window was not tried by hand
  (scripted input works); `dwc/utility.bin`, Nintendo's own Wi-Fi setup program, stays Japanese; D9 to D11 in
  `docs/decisions.md` are the agent's calls. In the repo folder, `--help/` and `brp.tsv` are strays of an earlier session (a copy of
  `work/unpacked/brp`, untracked): they can be deleted, and must not be committed.
