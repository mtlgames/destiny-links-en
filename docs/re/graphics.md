# Graphics text survey

**The list is `graphics.tsv`** (one row per Japanese graphic, every pack that holds a copy). Set its last column to
`done` when the English version is in the build and seen in a cold-boot shot.

How it was made: `tools/gfx.py` renders every picture of every pack (2,491 distinct) and `tools/gfx_sheets.py` puts them
on labelled sheets; read-only reviewers read all of them, unclear labels again at 3x; local OCR ran over every picture
as a second pass and added nothing new.

- **Everything is in `interface/` and `menu/`**, plus the dungeon card `大発条` in `demo/daihatu*`. All are standard NCGR
  tiles with NCER/NSCR layouts.
- **Rows marked `low`** were read from worn pixels or from a render whose tile order is wrong. Read them on the real
  screen once the phase-2 warp reaches it, before drawing English.
- **Nothing to do:** the title logo, `new game`, `continue`, `press start`, company logos and hit counters are already in
  English. The marks on shop notice boards are squiggles. The title map (`menu/titlea`, `menu/titleb`) has unreadable
  5 px lettering that stays (decision D9).
- **Stages have no writing** (checked by assembling all 112 stages that have NPCs or are ships, with their real tilesets).
- **Sprites have no Japanese.** One doubtful spot: a tiny mark on a treasure ship's sail in `ship/`, possibly 宝, too small
  to read in the game.
- **Not covered:** 191 screens and cells whose tiles come from a shared pack (minimaps `maparea/`, message windows
  `interface/messwin`, some bullets and motions). The first survey missed the main menu labels here. All 147 sheets of
  `interface/`, `menu/`, `demo/` and `icon/` without a layout of their own were read again in phase 6: only the main menu,
  buttons and keyboards have writing, all redrawn. The opening movie was only sampled at a few frames, and no text was seen.
