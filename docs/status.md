# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started. Phases 0 (setup) and 1 (recon) are done. No build yet.
- **Done:**
  - Archive, text blocks, control codes, font and field sizes are documented in `docs/re/`; the script is 8,924 ids,
    6,996 distinct strings, about 282,000 Japanese characters.
  - Graphics survey: 89 rows in `docs/re/graphics.tsv`, nearly all menu labels, plus area banners and boss cards.
- **Next:**
  - Phase 2: warp tool. The game runs on Lua 5.1 bytecode with readable names (`GAMECORE.RAMGET`/`RAMSET`, `NOWAREA`,
    `CREW`, `lua/corestart.lua` loaded from arm9 `0x02000D08`), so look for the stage-change call there before hunting
    RAM addresses. `tools/routes/boot.txt` reaches the title menu; new game is Start, then A through class, colour and
    name entry.
  - String viewer: hook the string lookup near `0x02066D50` or the page scanner at `0x02066DB4` (string pointer in r1).
  - While there: read the graphics rows marked `low` on the real screen, and check the message windows, which the
    survey could only see as loose tiles.
- **Watch out for:** text blocks `Q43`, `Q308` and `Q259` hold 62 KB of a 64 KB limit (docs/re/text.md), so English may not fit
  without a reader patch: settle this in phase 5.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. For information: keyboard input in the emulator window was not tried by hand
  (scripted input works); `dwc/utility.bin`, Nintendo's own Wi-Fi setup program, is planned to stay Japanese.
