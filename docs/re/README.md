# Reverse-engineering notes

One file per subsystem. Mark every finding with how far it is proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| archive.md | cartridge layout, free space, `files.brp`, `.nrp` packs, `.bxi` files, Lua | verified; Lua and non-text `.bxi` records only surveyed |
| text.md | text blocks, encoding, control codes and macros, font, field sizes, text outside the blocks | verified; macro meanings and font width handling are guesses |
| graphics.md, graphics.tsv | every graphic with Japanese drawn in it | 89 rows; those marked low need an on-screen reading |
| debug.md | warps, scene list, string viewer, game state by name | verified |

Prior work: no earlier patch, partial translation or format notes for this game were found (web search, 2026-12-24).

Tools: `tools/unpack.py` (ROM to `work/unpacked/`), then `tools/brp.py` (archive), `tools/gfx.py` and
`tools/gfx_sheets.py` (pictures), `tools/mess.py` (text blocks), `tools/dbrec.py`
(data tables), `tools/luafold.py` (Lua scripts to readable source), `tools/debug/` (warps, string viewer).
