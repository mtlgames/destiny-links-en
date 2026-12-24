# Debug tool: warps and string viewer

State: **verified** by `scene_states.py regen tools/debug/scenes.tsv` (every scene from a cold boot; states and proof
shots in `work/states/`) unless a line says otherwise.

## How it works
- The game is Lua 5.1 bytecode driving a named command API (`be.com("GAMECORE", "RAMSET", ...)`). `tools/luafold.py`
  writes readable versions of all 259 scripts to `work/lua/`; `tools/dbrec.py` prints the data tables.
- Every script passes through `luaL_loadbuffer(L, buf, size, name)` at arm9 `0x0202DF00`, which also accepts source text.
- `tools/debug/warp.lua` writes an ARM stub (`stub.py`) to unused RAM at `0x023FE000` at frame 1 and patches the word
  at `0x0202DF04` to jump to it. The stub compares the chunk name with a table at `0x023FE100` and loads our source
  (`0x023FA000`-`0x023FDFF0`) instead. The ROM is not touched, so the same tool runs on the dump and on every build
  whose script loader has not moved (it stops with an error if it has).
- Replaced scripts (`tools/debug/game/`):

| Game script | Served | Does |
|---|---|---|
| `lua/menu/license.lua`, first after `corestart.lua` | `boot.lua` | starts a new game, sets story step, spawn point, class and items, then jumps |
| `lua/stage/initkey.lua`, last step of a stage's start-up | `initkey.lua` | runs the original (served as event290), then `daemon.lua` (as event299) |
| `event299` | `daemon.lua` | runs the scene's `post`, then reports whether its `runs` script is running |

  Event-bar notices 290 (difficulty changed) and 299 therefore can't be shown as themselves in a warp.

- The scripts report through the save field `NEWGAMEDATE`, which no other script reads. `warp.lua` finds the
  `DBRAMNAMEGAME` record by `boot.lua`'s signature there (the record is on the heap).
- `0x023FE1F0` is the scene flag: 1 while the scene is on screen. `scenes.tsv` uses it for every scene.

## Game state worth knowing
- Next stage: `STAGENO_TRG` in `DBRAMNAMEGAME`, set by name. Names: `python -X utf8 tools/dbrec.py DBGAMECORELIST 2557`
  (281 stages; `BLOCK0198 ` really ends in a space).
- Story step: `DEMOCHECKID`, 0 to 150; each `lua/demo/*demo.lua` ends by writing the next one.
  `lua/components/demosetting.lua` switches the triggers and people on for a step.
- Spawn point: `POSID` = number of a trigger zone (`MATn`/`POINTn` in the stage's `.bxi`).
- Quest n: `QUESTRAM[n-1]`, step in the high byte (99 = cleared), counter in the low byte.

## Use
- One scene: `emu.py ROM --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='shop_weapon'" --frames 900 --sheet`.
  Any stage: `--var "STAGE='BLOCK0101'"`, with `DEMO`, `LOOKS`, `MASHA` and `RUN` as in the header of `warp.lua`.
- All states: `scene_states.py regen` as in `docs/status.json`, phase 2. `--resume` skips scenes that already have a state
  newer than the ROM, so move `work/states/` away after changing the warp scripts.
- `error_wifi` shows a stand-in script (`game/errorwifi.lua`): the original waits for a live Wi-Fi connection.
- New scene: a row in `scenes.lua` and a line in `scenes.tsv`. If a story demo does not start, the step is wrong: read
  its stage in `demosetting.lua`.
- Any text: `python -X utf8 tools/debug/strings.py 0x26D2 | Q43 | block1911 | all [--rom BUILD]` shows ids through the
  game's own lookup and dialogue box, one shot per page, and fails if an id with text never appears. A stage's text is
  shown on that stage: loading a second big stage file on top of another hung the game (block0192, 98 KB).
  "Shown" means looked up: on the arrival stages (block0193 to block0893) the box never opened although every id was
  logged, so their text goes on the small stage BLOCK1080. The crew's lines (scenes `crew1` to `crew42`) and three shopkeeper
  lines (`talk_*`) are only drawn right in their own windows: `tools/debug/flow_routes.tsv`.
- Two loaded `.bxi` files with the same layout name hang the game. Menus share names such as `BG_B` with
  `interface/interfacecommon.bxi`, so the viewer unloads that file first. In Lua a folder's merged `INTEGRATE.bxi` goes
  by the folder's name (`menu/error.bxi`). The game's Lua has no `string` library.

## QA round
After any change to the build, in this order (about 40 minutes, most of it emulators and reviewers):
1. `tools/tour.py build/destiny-links_en.nds work/qa/frames/en`, then again with `--routes` for each of `boxes_`, `flow_` and
   `stress_routes.tsv`; `tools/debug/strings.py all --rom build/destiny-links_en.nds --out work/qa/strings_en --jobs 6`.
   Not more than two of these at once: with four, Windows refused to start more emulators (0xC0000142).
2. Copy `work/qa/tour` and `work/qa/text` aside, then `tools/qa_sheets.py` for the scenes (English, then the original's with
   `--like`) and with `--strings` for the texts. It stops when a text page has no box to read it in.
3. `tools/qa_carry.py` writes "ok" for sheets whose every picture passed before.
4. The skill's `qa_gate.py init .. --new-round` and `todo` for both manifests (`work/qa/manifest.tsv`, `work/qa/text_gate/manifest.tsv`),
   the carried verdicts into their `verdicts/`, `tools/vqa_fast.py` on the chunks, then `tools/qa_check.py`.
