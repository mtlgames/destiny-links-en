# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build, not started. Phases 0 (setup), 1 (recon) and 2 (debug tool) are done. No build yet.
- **Done:**
  - Archive, text blocks, control codes, font and field sizes are documented in `docs/re/`; the script is 8,924 ids,
    6,996 distinct strings, about 282,000 Japanese characters.
  - Graphics survey: 89 rows in `docs/re/graphics.tsv`, nearly all menu labels, plus area banners and boss cards.
  - Debug tool (`docs/re/debug.md`): 122 scenes from a cold boot (every story demo, boss entrance, shop, menu page,
    voyage, town, error screen, title and credits), states and proof shots in `work/states/`. It patches RAM only, so it
    needs nothing in the build.
  - String viewer: `tools/debug/strings.py` shows any id in the game's dialogue box.
- **Next:**
  - Phase 3: rebuild `files.brp` and the ROM unchanged with `tools/build.py`, byte-identical where possible, and prove it
    with a test. `tools/brp.py` reads the archive; the writer (LZ, offsets, sizes) is still to be written.
  - Graphics rows still marked `low` (9) need a screen the scene list does not stop on yet: monster details, item
    details, ship and quest lists, Wi-Fi status, score results. Add a `route` to the scene in `tools/debug/scenes.lua`.
- **Watch out for:** text blocks `Q43`, `Q308` and `Q259` hold 62 KB of a 64 KB limit (docs/re/text.md), so English may not fit
  without a reader patch: settle this in phase 5.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. For information: keyboard input in the emulator window was not tried by hand
  (scripted input works); `dwc/utility.bin`, Nintendo's own Wi-Fi setup program, is planned to stay Japanese.
