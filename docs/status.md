# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, not started. Phases 0 (setup), 1 (recon), 2 (debug tool), 3 (identity build)
  and 4 (extract) are done.
- **Done:**
  - Archive, text blocks, control codes, font and field sizes are documented in `docs/re/`.
  - Graphics survey: 89 rows in `docs/re/graphics.tsv`, nearly all menu labels, plus area banners and boss cards.
  - Debug tool (`docs/re/debug.md`): 122 scenes from a cold boot (every story demo, boss entrance, shop, menu page,
    voyage, town, error screen, title and credits), states and proof shots in `work/states/`. It patches RAM only, so it
    needs nothing in the build.
  - String viewer: `tools/debug/strings.py` shows any id in the game's dialogue box (`--rom build/...` for our build).
  - Identity build: every archive entry unpacks and packs again byte for byte.
  - Script: `script/` holds all 8,924 text ids plus 5 lines from outside the text blocks, one file per quest (120), demo
    and text block, with box, speaker, quest step and item name filled in from the game's data (docs/re/text.md).
    `tests/test_extract.py` proves the round trip of every string and block, and that no other text is left in the
    `.bxi` and Lua files.
  - Build: `tools/build.py` writes the `en` fields into every copy of an id, the Lua constants, the banner and arm9. A line
    without English keeps its Japanese, so today's build still equals the dump.
- **Next (phase 5):**
  - Font: does the renderer use the 6 px advance of the font's ASCII? One line, two halves: `strings.py` on a test build.
  - 64 KB limit: `Q43`, `Q308`, `Q259` hold 62 KB, and `mess.pack` stops the build when an offset passes 64 KB. One-byte ASCII
    may be enough; if not, patch the reader. Also check that the game's RAM buffers take larger blocks.
  - Marker build (every line shows its id), then a measured box per group for `boxes.py`. `box` in the script is a first
    grouping only: quest-log lines and replies can appear in more than one window.
  - Name entry: its characters are single constants in `charamake.lua` and `shopmessageinput.lua`, tied to the drawn
    keyboards; they are not in `script/`. `setreplacemessage.lua` has a non-Japanese branch with twice the name length.
  - Graphics rows still marked `low` (9) need a screen the scene list does not stop on yet: monster details, item
    details, ship and quest lists, Wi-Fi status, score results. Add a `route` to the scene in `tools/debug/scenes.lua`.
- **For phase 6:** `script/unused.json` (370 developer labels) needs no English: skip it in `batches.py`.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. For information: keyboard input in the emulator window was not tried by hand
  (scripted input works); `dwc/utility.bin`, Nintendo's own Wi-Fi setup program, is planned to stay Japanese.
