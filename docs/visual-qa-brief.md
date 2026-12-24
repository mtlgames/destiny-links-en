# Visual-QA reviewer brief - Destiny Links

You review contact sheets from a translated build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- Optional: the original ROM's sheets (`work/qa/tour_jp/`, same ids) and `glossary.md`.

## How to look
- Read each sheet whole first. If you can't read a line letter by letter, the sheet is too small: `issue`
  "unreadable at sheet scale", so it gets re-shot, rather than a guess at the text. Where text is small, zoom into it with
  `python -X utf8 $SKILL/scripts/sheet.py SHEET.png --crop x,y,w,h --zoom 3 --out <scratch>/<your chunk>/crop.png` and read that. Keep every file you write in
  your chunk's own folder: parallel reviewers overwrote each other's helper scripts in a shared one.
- When something looks wrong, open the same id from `tour_jp/` (`sheet.py EN.png --compare JP.png`). If the
  original shows the same thing, it is the game's own behaviour: `ok`, with a note.
- Zoom into every Yes/No prompt, selection box, menu row and speech bubble: a few pixels of misalignment don't show
  at sheet scale. To measure one: `python -X utf8 $SKILL/scripts/inkbox.py SHOT.png x,y,w,h`.

## Judge
An `issue` is any of:
- Japanese still visible;
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: an option in its selection box or cursor brackets, a label, a bubble;
- garbage tiles, wrong or missing glyphs, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a page ending mid-sentence, a one-word last line;
- an empty box where text belongs;
- layout a player reported after release, every one passed by sheet reviewers: a cursor or icon covering a letter;
  two choices joined on one line or under one cursor; a page whose first row is blank; text left over from the
  previous entry or screen (a name plate or line end not erased); a credits or list line cut at a page edge;
  Japanese pixels left beside English;
- a list whose entries open a detail view (mail, quest, item or card description, log page) with no opened entry
  on the sheet: the tour never showed that box, so nobody has checked it (`issue`: "detail view not toured");
- a name that differs from `glossary.md`.

A defect that repeats across lines or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor"
or "nit" is never a reason for `ok`: a systematic defect is the most important kind to report.

Standing non-bugs, `ok` (the controller adds the game's own below):
- text still typing out, a box mid-fade or mid-scroll, a cursor caught mid-blink;
- a map or scene still loading after a warp;
- anything identical in the original's sheet.
- the unreadable brown marks on the parchment map behind the title screen, and the squiggles on shop notice boards;
- the plain black bar under "Links" in the logo (the kana reading that stood on it was removed, the logo itself is
  English), and the opening movie (`movie*`), where the logo keeps its small kana line: the video is not re-encoded;
- `wifi_setup`: Nintendo's own Wi-Fi setup program, which stays Japanese;
- "One-Handed Weapons" / "Two-Handed Weapons" on shop buttons: "Make" does not fit;
- a big place or boss title that ends close to the right screen edge, as the original's do, when no letter is cut;
- the first or last frame of a cursor sweep or of a menu sliding in or out (a bar across a label, a label partly off
  screen while its whole row moves);
- list screens on which no entry is opened: other scenes of the tour open one of every kind (quest_detail, letter_*,
  monster_detail, achieve_list, status_item, stress_weapons / materials / accessories / items / keyitems,
  stress_shop_*, stress_sell_*);
- `text_*` sheets: every string of the game shown in the dialogue box by a debug viewer, equal pictures once. Item
  names, menu labels, credits and other short strings are centred there although the game draws them elsewhere, and tiles
  next to each other need not belong together. A page that ends mid-sentence goes on in the next tile (next page of the
  same id). Name plates and "OK" buttons there are left over from the debug scene and never match the speaker. The crew
  members' lines have a broken box in the viewer only (map showing through, black band; the real one is in `crew1` to `crew42`).
  "@" in quotes is where the game inserts a quest or record title, an empty box is a string that holds only an
  insert (a friend's name or message) the debug scene has no value for, and "UU" is an unused label. Judge the letters, spelling, line breaks, clipping and names;
- wording that is the original's own: Basking Wood and Bashing Wood are two items, Burrowfish Soil comes from rockfish,
  Grass Ratmeat comes from the Meadow Rat, the Momes say "Klokwurk" and "Survay Party", the quest "Flowerz";
- names spelled as the original's Latin letters have them ("Kenji Nakumura");
- place titles that fly in piece by piece: the pieces are 16 px wide, so one can cut a letter until all have landed;
- weather (`field*`, `town*`): speckles, brighter or darker ground, light and rain come and go at random, in the original too;
- "& more" in four "Found:" lines, where "& elsewhere" is wider than the box; "Steller Meal", an item of its own beside
  "Steller Medal"; "KiLLeD", a child's muddled spelling in the original too;
- credits names in capitals with the family name first (ONISHI TOSHIFUMI): the original writes them so in Latin letters;
- on `text_*` sheets, a tile that starts with the last line of the tile before it (longer windows are shown in two parts);
- the green selection cursor that touches the "Reward" label in the challenge list, as it does in the original;
- `lottery_*`: the line under the row won changes between thin red and thick orange, in the original too;
- `talk_info`, `talk_lottery`, `talk_common`: shopkeepers' lines spoken by a lost villager, a choice of the debug scene;
- `staffroll` without names (`credits_all*` shows them);
- the first sheets of a scene that show only the map, or only the main menu: the screen opens on the scene's later sheets
  (`_2`, `_3`..), which you may not have;
- `staffroll*`, `credits*`: 1 to 4 black rows at the bottom edge of either screen while the picture scrolls, in the original too
  (bottom screen: its `credits_all_8` and `_21`); thin black vertical lines at random places, an old-film scratch effect (62 of 122
  frames of the original have them, so a pair seldom shows the same ones); staff names keep the original's own Latin spelling
  (`Takeuti`);
- the pale blue description window of items, weapons, skills and monsters: a full line runs over the zigzag at both sides, as
  a third of the original's own lines do (its `stress_materials_4` and `_6`); an `issue` only if a letter is cut or unreadable;
- "p", "g", "q", "y" with a tail of only 1 or 2 px below the line: the small font draws them so everywhere;
- `crew_call*`: attack banners cut after 20 letters while they type out (the next frame has them whole);
- the green HP gauge of a dungeon beside the first letter of a full line: it covers the box's frame, not the letter;
- `stress_*`: the name "WWWWWWWW", eight of the widest letter with 1 px between them;
- "Klokwurk" for ハツジョー and "clockwork" for 発条; "Dragonoboar Cub" (the item) beside "baby Dragonoboar" (in talk); "Fladal's Ship"
  (the place) beside "the Fladal" (the ship's name);
- "テスト" (the debug tool's player name) and the made-up shop, friend and crew data of the debug tool.

## Verdicts
Write your verdict file once you have read every sheet, one line per id in the chunk:
`id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, which text, what is wrong).
Then return a short summary: counts, and the issues one per line.
