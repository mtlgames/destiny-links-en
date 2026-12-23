# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator (not started). Phases 0 to 7 are done.
- **Done:**
  - Archive, text blocks, control codes, font and field sizes are documented in `docs/re/`.
  - Debug tool (`docs/re/debug.md`): warps to every scene in `tools/debug/scenes.tsv` from a cold boot. It patches RAM only,
    so it needs nothing in the build. `tools/tour.py` runs all scenes, or the menu routes of `tools/debug/boxes_routes.tsv`.
  - Script: 8,560 entries translated, reviewed in 91 batches and read again by chapter (21 story reviews).
    `script/unused.json` (370 developer labels) stays Japanese on purpose. The phase 6 review's findings (1477, 1DDA, 1B02,
    silent copies in `batches.py fix`) are fixed; chapters 05, 09 and 18 have new verdicts.
  - Graphics: every row of `docs/re/graphics.tsv` is drawn by `tools/gfxtext.py` from `gfx/*.tsv`.
    `gfx/menus.tsv` is generated: edit `gfx/menus_gen.py`. The second phase 6 review's findings (Contract Fee, Atk. Type,
    five shop signs, leftover pixels) are fixed; `tests/test_gfx.py` checks the labels as composed and the signs' names.
  - Build: `tools/build.py` puts in text, font, graphics, one arm9 word (256 KB text blocks) and two Lua bytes (the name and
    message keyboards open on Letters).
  - Font: proportional ASCII by the font's own width table; full-width Latin letters, which the keyboard types, use the same glyphs.
- **Next:** phase 8. Tour the build, have the sheets reviewed (`docs/visual-qa-brief.md`), then stress saves and text coverage.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. For information: keyboard input in the emulator window was not tried by hand
  (scripted input works); `dwc/utility.bin`, Nintendo's own Wi-Fi setup program, is planned to stay Japanese; D9 and D10 in
  `docs/decisions.md` are the agent's calls.
