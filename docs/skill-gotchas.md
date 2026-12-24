# Skill gotchas met in this project

One line each: the skill reference file it belongs in, then the fact.

- platform-nds.md: Shift-JIS games can use the IBM extension codes `FA80`-`FA99` as macros (player name, quest title); Python's cp932 decodes them but encodes to `EDxx`, so extract raw bytes, never decode and re-encode.
- platform-nds.md: BEC games may keep everything in one `BNRP` archive (`RBNL` hashes, `RBAC` offsets) with a CRC-32 path hash: MSB first, init 0, inverted. Paths inside the data name most entries.
- pipeline.md §Identity: when plain greedy LZ is not byte-exact, log for each original token whether it is the longest match and which tie it takes; here "farthest on a tie, never distance 1" matched every token, and leftmost `bytes.find` finds it directly.
- pipeline.md §Identity: a slot one block larger than the data needs is a sizing rule (header word still counted), not garbage: compare the slot with the used size mod the alignment.
- platform-nds.md: LZ11 entries can lack the 4-byte header word; type and size then sit in the archive's index.
- graphics.md: stage maps drawn without their tileset look like noise, and reviewers rightly refuse to call them text-free; find the tileset name in the stage's own parameters and assemble the maps before dispatching reviewers.
- graphics.md: hash and PNG-encode in the worker processes when rendering thousands of pictures; with it in the parent one run needed 148 s and still crashed, in the workers the same set took 7 s.
- emulator-qa.md: when a game runs Lua, a small ARM stub in `luaL_loadbuffer` that swaps in our own source by script name makes the whole debug tool: warps, flags and the string viewer are then a few lines of the game's own API, with no exec hooks.
- emulator-qa.md: with other projects running, `emu.py` waits for a free slot, so a 20-second route can outlast a 2-minute foreground limit; run it in the background.
- pipeline.md §Extract: look for speaker data before writing the script format; stage records here (`NPCINFO` name id, `QUESTINFO` choice and reply ids) name the speaker, quest and step of every dialogue id, which gives translators one file per quest instead of one per stage.
- pipeline.md §Extract: scan leftover constants for every two-byte string, not only kana and kanji: a kana-only scan at recon missed a table of full-width numbers.
- pipeline.md §Identity: a tagged file whose payloads are aligned can still have unaligned records; after a resize keep each later position mod 32 as it was, don't force it to 0.
- translation.md §Batches: `batches.py fix` writes a correction to every entry with the same Japanese, so a fix made for one scene broke the same question in two others. It now lists the other ids it changes (`--dry` too); give those their own row in the fix file, and regenerate the story chapters after every fix.
- platform-nds.md: a window cell (NCER) can list its tiles twice, a dark copy 2 px off as a drop shadow. A redraw tool that maps each see-through pixel to the object below writes the words into the shadow's tiles; leave the shadow copy out of the layout, then check the picture composed from the new tiles, not only the old ones.
- emulator-qa.md §Text coverage: a string viewer that logs an id at the lookup counts it as shown even when its box never opened (about 180 pages here, passed by two rounds). Check every viewer shot for the box itself, e.g. the share of paper-coloured pixels in the text area.
