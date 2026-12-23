# Graphics brief - Destiny Links (Nintendo DS)

You redraw Japanese text drawn as graphics (banners, plates, menu sheets) in English for a fan patch.
Work only on the group named in your dispatch. Do all the drawing yourself; do not dispatch subagents.

## Read first
1. `work/gfx/<group>.txt` - your rows: picture (all copies), the Japanese in it, and the English to draw.
2. The docstring of `tools/gfxtext.py` - the row format, `show`, `draw` and `index`. Never edit this file.
3. `gfx/pilot.tsv`, `gfx/buttons.tsv`, `gfx/styles.tsv` - finished rows and styles. Copy their approach.

## How
- `python -X utf8 tools/gfxtext.py show PACK:PICTURE --zoom 3 --out work/gfx/<group>_a.png`, then Read the picture. The rulers
  give x and y in game pixels. `index PACK:PICTURE CELL x y w h` prints palette indices: use it to find the colours of the
  original letters (body, light edge, dark edge) and of the background.
- Write rows to `gfx/<group>.tsv`, and your own styles to `gfx/styles_<group>.tsv` (names must start with `<group>_`).
- `python -X utf8 tools/gfxtext.py draw <group> --zoom 3` draws, checks, and writes JP above EN to `work/gfx/out/<group>/`.
  It must end with "0 problems". Read every output picture.
- Several cells of a picture often share tiles: draw the same row in all cells that show it (`0,2,5` or `*`).
  A cell that only shows slices of a picture drawn elsewhere gets a `shared` row.
- Clear all of the Japanese: glow and shadow too. Choose `row`, `right`, `col`, an index or a copied strip (`x-N`) so the
  background pattern continues without a visible patch.

## You may write only
`gfx/<group>.tsv`, `gfx/styles_<group>.tsv` and files under `work/gfx/`. No build, no emulator, no commit. If you need a change
to shared code, describe it in your report.

## Style
- Fonts: `fonts/LilitaOne-Regular.ttf` for lettering of 22 px and up; `fonts/MPLUSRounded1c-ExtraBold.ttf` for 13-20 px;
  `game` (the game's own font, 11 px high, about 5 px a letter) for small labels. `RobotoCondensed-Bold.ttf` only from 14 px up:
  below that its t and i fall apart.
- Match the original's colours, outline or glow, and its place (left, centre, right).
- Full words. Make the style narrower (`xscale` down to 80) or smaller before you shorten. If it still doesn't fit, use the
  shortest natural wording and report it.
- Every letter must be readable at 1x: look at i, t, e and a.

## Report (your final message)
Rows done, rows not done and why, wording you changed, shared-code changes you need.
