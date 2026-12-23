# ROM layout and the files.brp archive

## Cartridge (verified: header read with ndspy)
- Title `DSLINKS`, game code `YL9J`, maker `AF` (Namco Bandai; developer BEC). 64 MB cart, data ends at `0x24CD004`,
  the rest is 0xFF: about 27 MB free, so nothing has to fit in its old size on the cart.
- arm9 1,040,920 bytes at `0x02000000`, not compressed. Five uncompressed overlays: 0-2 at `0x0213ACE0`, 3-4 at
  `0x021678E0`. The word at ROM `0x1000` is 0 (ndspy writes there: build with `ndsrom.save`).
- Files: `files.brp` (all game data), `DS_links_sound.sdat`, `opening.mods` (Mobiclip opening movie),
  `dwc/utility.bin` (Nintendo's Wi-Fi setup program, Japanese; standard library data, not game text),
  `files.bpk` (4 bytes), `zendofrom/saferom.dat` (4 bytes; purpose unknown).
- Banner title in all six language slots: `デスティニー リンクス / バンダイナムコゲームス` (UTF-16, to translate).

## files.brp (verified: every entry unpacks to its stated size; `tools/brp.py`, `tests/test_recon.py`)
Little-endian, NITRO-style header `BNRP`, BOM, size, header size 0x10, 2 blocks.

| Block | Content |
|---|---|
| `RBNL` at 0x10 | size, count (4413), then `u32 hash[count]`, ascending (the game can binary-search it) |
| `RBAC` after it | size, count, `u32 offset[count]` from the start of the file, `u32 info[count]` |

- `info`: low byte = compression (0 stored, 0x11 LZ11), upper 24 bits = unpacked size. The data itself has **no** LZ
  header word. Entries start on 0x200 boundaries.
- **Packer rules** (verified: repacking all 4,413 entries gives the original bytes, `tests/test_identity.py`). LZ11 is greedy:
  the longest match in the last 0x1000 bytes, the farthest one on a tie, never at distance 1. A compressed slot is
  sized with the dropped 4-byte header word still counted, so a body that nearly fills its last 0x200 gets one more.
  All padding is zero.
- **Hash:** CRC-32 of the path as written (case-sensitive), polynomial `0x04C11DB7` MSB first, initial value 0,
  result inverted. All 2,985 paths named inside the data match. The routine is at `0x0201748C`, its table is built at
  `0x02017404`. `HASHCODE` values inside ASQINFO records use another, unidentified hash.
- Entry kinds: 2,338 `.bxi` data files, 1,816 `.nrp` graphics packs, 259 Lua 5.1 bytecode files (`.lua`).
- 3,382 entries have a known path (`work/unpacked/brp.tsv` after `tools/brp.py`); the other 1,031 are `.bxi`/`.lua`
  whose path is built at run time. All graphics packs are named.

## .nrp packs (verified: 2,491 pictures render, `tools/gfx.py`)
The same container with names instead of hashes: `RBNL` holds `count` NUL-ended names, and `RBAC` offsets count from
the `RBAC` magic, followed by one plain size word per entry (never compressed). Files start on 0x20 boundaries; `brp.nrp_pack`
rebuilds all 1,816 packs byte for byte. Contents are standard NCGR/NCLR/NSCR/NCER/NANR files. Tiles often sit in the sibling
`_once.nrp`; stage maps take theirs from `stagechrgroup/<CHRGROUP>` (named in the stage's DBSTAGEPARAM).

## .bxi files (verified for the text blocks, guess for the rest)
Tagged ASCII: `<TAG>value</>`, records `<INFO><CLASSNAME>..</><INFONAME>..</>..</>`. Binary payloads:
`<IMPORT><ID>x</><SIZE>n</><DATA>` + filler up to a 32-byte boundary of the file + n bytes + `</></>`. The filler is
`#` or a count-up 00 01 02...; between records it is `#`.

## Lua (verified header; not decompiled)
Lua 5.1, little-endian, 4-byte int/size_t/instruction, header `1B4C7561 51 00 01 04 04 04 08 00`. Names are intact,
for example `LINKS.CHARACTER`, `SYSTEM.FILELISTAPPENDLOAD`, `GAMECORE.RAMGET('DBRAMNAMEGAME', 'NOWAREA')`. This is the way
in for the phase-2 warp: `lua/corestart.lua` is loaded from arm9 `0x02000D08`.
