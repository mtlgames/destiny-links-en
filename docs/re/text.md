# Text

## Where it is (verified: `tests/test_recon.py` covers every byte of every block)
All game text is in 221 `MESSDATAINFO` blocks inside `.bxi` files (`tools/mess.py`): 18,703 slots, 8,924 string ids,
6,996 distinct strings, about 282,000 Japanese characters. Ids are **global**: the same id appears in several files
(each stage carries the lines its NPCs need) and every copy is identical, so the script is one table keyed by id and the
build must write every copy.

`<COUNT>n</>` then three payloads (32-byte aligned, see archive.md):

| Payload | Content |
|---|---|
| `LIST` | `u16 id[n]`, ascending (looked up by binary search, code at `0x02066D50` onwards) |
| `OFFSET` | `u16 offset[n]` into `MESS`; ids with equal text share an offset |
| `MESS` | the strings back to back, no gaps |

**Limit:** offsets are 16-bit, so one block holds at most 64 KB. The largest today are `Q43` (62,175 bytes, entry
0256), `Q308` and `Q259` (62,157 each), then `Q310` and `Q299` (51,028); the English text of the big quest blocks must stay under that, or the block's reader needs a patch.
`LIST` order matters for the search; string order in `MESS` does not.

**Writer** (`mess.pack`, `mess.replace`; verified: all 221 blocks rebuilt from `script/` are byte-identical,
`tests/test_extract.py`). The game's tool wrote the strings in id order and stored equal texts once. When a block changes
size, its `MESS` payload stays on a 32-byte boundary and `#` padding after the block moves the rest of the file by whole
32s: 113 blocks are in files with no padding between records, where the next record sits on no boundary at all.

## The script files (`tools/extract.py`)
`script/` was written once from the dump and is now the source; the tool refuses to overwrite it. Each entry has `id`
(hex), `jp`, `en`, `box` (`TALK`, `SELECT`, `NAME`, else its text block), and where known `speaker` and `note`. The text is
plain, with `\n` for a new line, `{page}` for a page break and raw macro codes.

Who says what comes from the game's own data (verified: every one of the 3,520 ids in the `Q<n>` blocks is named by a
record, each with one speaker and at most one quest):
- `NPCINFO` in a stage file: `NAME` id, and the four greetings `HELLO1`-`HELLO4`.
- `QUESTINFO` in a stage file, per NPC: quest `NUMBER`, `STEP`, `SELECT` (the player's choice), `TEXT` (the reply),
  `EVENTBAR`. Numbers from 1001 up are small talk, not quests.
- `DBQUEST`: the number is `UNIQID`, not the row; `STEP1`-`STEP8` are 1-based rows of `DBQUESTSTEP` (`TITLE` goal, `TALK`,
  `NPCNAME`). `EVENTBAR` n is row n-1 of `DBEVENTBAR` (all 120 "quest added" messages carry the right title).
- Demos: `demotalkproc.lua` is called with (text id, name id).

`script/unused.json` holds 370 developer labels (`…通常会話`, `タイトル`) from `QUESTTITLE` and `QUESTSTEP` that no table
refers to (guess: never shown; they need no English unless the marker build shows one).

Largest groups by id count: quest lines `Q<n>` 3,518, `EVENTBAR` 803, `QUESTSTEP` 674, `MATENAME`/`MATETEXT` 382 each,
`STAGEDISPNAME` 319, `QUESTTITLE` 244, `ACTIVESKILL` 228, `WEAPONNAME`/`WEAPONTEXT` 210 each.

## Encoding (verified: id 50 `カラーをえらんでください` read on the colour screen)
Shift-JIS, two-byte characters; 18 ASCII spaces are the only ASCII in the script.

| Bytes | Meaning | Proof |
|---|---|---|
| `81 97` ＠ | end of string | code at `0x02066F54`; blocks have no other terminator |
| `81 94` ＃ | page break (wait, clear, go on) | code at `0x02066DF0` skips n of them to reach page n |
| `0D 0A` | new line | code at `0x02066F24` counts them |
| `FA 80`..`FA 99` | insert run-time string 0..25 | code at `0x02066E68` indexes a pointer table at `[[obj+0x20]+8]` |

**Extract raw codes.** Python's cp932 decodes `FA80` to 兤 but encodes 兤 as `ED63`, so a plain decode/encode round trip
corrupts every macro. Write them as `{FA80}`.

| Macro | Inserts (guess, from context) |
|---|---|
| `FA80` | player name (557 strings) |
| `FA81`-`FA83`, `FA85`-`FA87`, `FA89`-`FA8B` | three-slot lists: friend messages (port, friend, incoming, action) |
| `FA8D`-`FA8F`, `FA91`-`FA93`, `FA95`-`FA97` | lines 1, 2 and 3 of those same messages |
| `FA98` | quest title | 
| `FA99` | exploration-record title |

Used Japanese layout: dialogue up to 20 characters a line, 2 lines a page (3 in some windows).

## Font (verified header and cmap; how the renderer uses widths is a guess until phase 5)
One font: `font.NFTR` inside `system/common/INTEGRATE.bxi` (entry 2557) at `0x55E0`, 20,268 bytes. Cell 11x11, 1 bpp,
911 glyphs, Shift-JIS codes. It already has ASCII `20`-`7E` at 6 px advance; everything else advances 12 px. Two
characters of the script are missing from it (`濃`, `灰`, ids 171 and 172). The class names `WIDEFONT4`/`WIDEFONT8`
suggest a doubled drawing mode.

Text fields are `FONTINFO` records (`WIDTH`x`HEIGHT` in 8 px tiles, `ALIGN`): `TALKTEXT` 32x4 (dialogue, 256x32 px),
`TEXTWINTEXT` 32x6/32x10/32x20, list cells 16x2 (128 px), `QUESTTITLETEXT` 24x2, `STEPnTEXT` 24x4, `NAMETEXT` 12x2 to
16x2. They are data, so a field can be widened without code if its window allows it.

## Text outside those blocks (verified by scanning every Lua constant, `.bxi`, arm9 and overlays)
The lines to translate are in `script/misc.json`; `tests/test_extract.py` fails if a `.lua` or `.bxi` holds any other.
- `lua/components/setreplacemessage.lua` and `shopmessageinput.lua` hold full-width numbers `０１`-`３１`, `４０`-`４９`: codes
  of the message inserts, not text.
- `setreplacemessage.lua` also cuts friends' texts by a `countryname` constant, `"JPN"`: name 8 characters, port and mercenary
  16, talk 20. The branch for any other country allows twice that (16, 32, 40): a ready-made switch for English.
- `lua/menu/charamake.lua` and `lua/menu/shopmessageinput.lua`: the name-entry characters (269 constants each: kana,
  full-width letters, digits), matching the drawn keyboard in graphics.tsv.
- `lua/menu/shopnetwork.lua` ` 参加リスト `, `lua/menu/shopscoreboard.lua` `合計`, `lua/components/talkproc.lua`
  ` >>>容姿変更カスタム` (looks like a debug entry) and `メッセージ本文` (placeholder, also in `demotalkproc.lua`).
- arm9 has one UTF-16 `なまえ` at `0x020FCCA0` (guess: the default wireless name). No other game text in code.
- `ENDCREDIT` (ids 9999, 11689) holds the credits, already in full-width Latin letters.
