# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| the game's own font (`system/common/INTEGRATE.bxi`) | the original ROM | the game's | only the changed bytes are in the patch | all text; small labels in graphics | ASCII made proportional, `j` redrawn (`tools/font.py`) |
| `fonts/LilitaOne-Regular.ttf` | https://fonts.google.com/specimen/Lilita+One, 1.002 | OFL 1.1 (`fonts/LilitaOne-OFL.txt`) | yes, as rendered glyphs | titles, signs and buttons (`gfx/styles*.tsv`) | - |
| `fonts/MPLUSRounded1c-ExtraBold.ttf` | https://fonts.google.com/specimen/M+PLUS+Rounded+1c, 1.060 | OFL 1.1 (`fonts/OFL-mplus.txt`) | yes, as rendered glyphs | tabs, labels and buttons (`gfx/styles*.tsv`) | - |

In `fonts/` but read by no style, so in no patch: `RobotoCondensed-Bold.ttf` (3.008) and `LiberationSansNarrow-Bold.ttf`
(1.07.5, GPL 2 with the font exception).
