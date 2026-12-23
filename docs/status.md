# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate, not started. Phases 0 (setup), 1 (recon), 2 (debug tool), 3 (identity build), 4 (extract) and
  5 (engine spike and marker build) are done.
- **Done:**
  - Archive, text blocks, control codes, font and field sizes are documented in `docs/re/`.
  - Graphics survey: 89 rows in `docs/re/graphics.tsv`, nearly all menu labels, plus area banners and boss cards.
  - Debug tool (`docs/re/debug.md`): warps to every scene in `tools/debug/scenes.tsv` from a cold boot, states and proof shots
    in `work/states/`. It patches RAM only, so it needs nothing in the build.
  - String viewer: `tools/debug/strings.py` shows any id in the game's dialogue box (`--rom build/...` for our build).
  - Script: `script/` holds all 8,924 text ids plus 5 lines from outside the text blocks (docs/re/text.md).
  - Build: `tools/build.py` writes the `en` fields into every copy of an id. A line without English keeps its Japanese.
    It refuses ASCII `<`, `>` and `\` (the game ends a string at an angle bracket).
  - Font: proportional ASCII, by the font's own width table (about 5 px a letter, 48 letters in a dialogue line). No code patch.
  - Text blocks hold 256 KB instead of 64 KB (one patched word in arm9). Text at twice the Japanese size still loads.
  - Marker build (`tools/marker.py`): every box shows its id. All 36 kinds of text box are measured with a proof shot
    (`docs/boxes.tsv`); `docs/re/textgroups.tsv` says which box each id is drawn in, `tools/width_gate.py` checks the English.
- **Next (phase 6):**
  - Glossary first (`glossary.md`), then `batches.py`. Give translators the px and line limit of each id's box
    (`docs/boxes.tsv`): `width_gate.py` counts pixels, not letters.
  - Tightest boxes: `ELEMENT` 48 px, `LABEL` 92, `WEAPONNAME` and `SHIPNAME` 96, `FACILITY` 100, `ITEMNAME` 102 px.
  - `script/unused.json` (370 developer labels) needs no English: skip it in `batches.py`.
- **For phase 7:**
  - Name entry: its characters are single constants in `charamake.lua` and `shopmessageinput.lua`, tied to the drawn
    keyboards; they are not in `script/`. `setreplacemessage.lua` has a non-Japanese branch with twice the name length.
  - Graphics rows still marked `low` in `docs/re/graphics.tsv`: `tools/debug/boxes_routes.tsv` now opens monster and item details,
    ship and quest lists, the Wi-Fi counter and score results, so they can be checked there.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. For information: keyboard input in the emulator window was not tried by hand
  (scripted input works); `dwc/utility.bin`, Nintendo's own Wi-Fi setup program, is planned to stay Japanese.
