# Text engine

Addresses are CPU (LoROM, `$80+` mirror). `tools/jptext.py` decodes everything below; `tests/test_recon.py` guards it.
`tools/bank93.py` reads and writes all strings, labels and their pointer tables; `tests/test_identity.py` guards that.
`tools/extract.py` moves the text between the dump and `script/`; `tests/test_extract.py` guards it and its coverage.

## script/ (283 entries: 250 strings, 14 labels, 19 map lines)

One JSON list per group: `id` (`<group>_<index>`), `box` (which kind of window), `jp`, `en` (empty = the build uses `jp`), `also`
(other table entries that point at the same string). `<n>` is a line end (`FF`), `　` a blank cell, `<..>` the codes below,
`[top:bottom]` two tile numbers no letter explains. Spaces at both ends count: label and map lines have a fixed cell count.

- `story00`-`story17` are numbered by string table, not by chapter. Chapters `00-07` use the same number, `08-0D` tables
  09-14, `0E-11` tables 15 and 16 (`story16_00` is string 8 of those chapters, see `$C208` below), `12-15` table 08,
  `16-19` table 17.
- Label groups `course`, `yesno`, `trial_menu`; map groups `course_card`, `party`, `party_prompt`, `no_pad`.
- Text drawn with other art than the font (faces, praise, betting tips, passcode board, credits) is not here: `graphics.md`.

## Encoding (verified: the greeting and the passcode, story and menu pages read the same on screen)

One byte = one letter, in gojuon order: `00-2D` あ-ん, `2E-36` small kana, `37-4F` が-ぽ, `50-86` katakana, `87-9F` ガ-ポ,
`A0-A9` 1-9 then 0, `AA-C3` A-Z, `C4+` symbols, `D0` space, `D7-DE` whole speaker names (はやと, おやぢ, えりか, つよし,
あなうんさぁ, うさぎまん, テレビ, ちらし) as one code each. Dakuten letters have codes of their own. Full table: `CODES`.

| Code | Effect |
|---|---|
| `FF` | line end: pads the cursor to the next row (+`$40` tilemap words = 2 tile rows) |
| `FC` / `FE` / `FD` | 1 / 4 / 15 frames per letter from here on (`$1C8C`); `FD D0 FE` is a pause |
| `FB` / `FA` | draw at once / back to typed (`$1C86` = 0 / 4) |

There is no end code: a string ends when it has drawn its caller's number of rows, so **every string needs exactly that
many `FF`s**. The string index `$1C7B` is 8-bit: at most 256 bytes a string.

## Drawing (verified by disassembly and exec logs)

- `$92:E591` draws one letter per call. State: `$1C7A` active, `$1C7B` index, `$1C7C` cursor (VRAM word), `$1C7E` line
  start, `$1C80` text pointer (bank `$93` hardwired), `$1C82` columns, `$1C84` rows, `$1C8A` tilemap attribute.
- Letter shapes: `$93:E420`, 223 16-bit pointers to records `ROWS COLS tile..`. Kana are 2x2 tiles, dakuten kana 2x3
  (24 px wide), symbols 2x1. `$92:E661 + code` is ORed into the attribute byte (tile-number high bits, name palette).
- `$80:9930` queues one record (A = index, `$48` = table, `$45` bank, `$47` attribute, `$36` VRAM word) at `$03BA`;
  `$80:996F` writes the queue in vblank. Nothing is rendered: the font sits in VRAM and text is a tilemap.
- Font: LZ block `$2D` = 2bpp, 768 tiles, BG3 at VRAM `$8000`. A-Z and 0-9 exist only as 16x16 script-style letters,
  plus a bold set at tile `$100+`. English at 16 px a letter gives 15-16 letters a line: phase 5 needs an 8 px or
  proportional font. BG3 can address 1,024 tiles; the font uses 768 and `$B000-$BFFF` is empty on the menu (guess for
  other screens: check each before using it).

## English engine (`asm/text.asm`, `tools/vwf.py`, `tools/build.py` `english()`)

Pages are drawn at build time in a proportional font (`docs/fonts.md`), one tile sheet per string. The game's text task,
tilemap queue, waits and box set-up stay; only the "draw one code" step is replaced.

- **ROM:** 2 MB (`$7FD7` = `$0B`). `$A0` code, `$A1` string codes, `$A2+` page tiles. The pointer tables in bank `$93` stay
  where they are and hold addresses in `$A1`; two strings are named by code (`$92:E8D9` pad, `$92:90D9` greeting). The
  Japanese strings are overwritten with `FF`.
- **String:** tile address (3 bytes), tile bytes (2), then codes: `00-78` cell n (8x16) of the page, `A0+n` skip n cells,
  `F0+n` palette n, `FA-FF` as in the original. Every code takes one step of the text task, so a slow space (`FD`) is a wait.
- **Hooks:** `$92:E574` text task (draw a code, then wait half as long as the original: a cell is half a kana wide);
  `$80:908E` vblank (after the tilemap queue, up to `$400` bytes of page tiles).
- **VRAM:** the kana's tiles are free once text is English: `$01-$CD` letters of the labels (shared, 8x16, `vwf.cell`),
  `$CE-$1BF` page buffer: 120 cells and an empty one at `$100`, which the game's number labels and the box clear use as blank.
- **RAM:** `$1CE0-$1CE7`. Write watch on the original over five long scenes: only the reset clears `$1CC0-$1D28` (task stacks
  start below `$1D33`).
- **Vblank:** the queue starts at line 232 and must end before 261 (`tools/debug/vblank.lua`). A queued cell costs about 1.4
  lines, `$400` bytes 6, so instant text is held to 10 cells a frame. The original's own box clear ends at 261-262.
- **Rows:** `docs/boxes.tsv` gives the width of every row the game draws. The menu help asks for 4 rows although its strings
  have 3 line ends (the original runs on into the next string's blank first line); the English has all 4.
- **Edge:** on the story stage (`build.OUTLINED`) letters have a one-pixel edge in colour 1, which the build turns black in the
  stage's text palettes 0-4 (ROM `0x3AE09` + 8n; only the Japanese font's smoothing used it). Without it the audience's shiny hair
  filled the H of "Hayato" to an N. Other boxes have a plain panel, and their palettes keep the grey.
- **Label and map lines** are one letter a cell; in maps each letter takes the colour of the nearest Japanese letter.

## Strings: 250, all in bank `$93`

| Group (`jptext.py`) | Pointer table | Set up at | Columns x rows | What |
|---|---|---|---|---|
| menu | `$93:B8A0` (5) | `$92:91E2`, greeting `$92:90D8` | 15 x 3-4 | main-menu help, greeting (`$93:DFC8`) |
| grandprix | `$93:C07A` (9) | `$92:BFE0` | 16 x 4 | passcode, character select and stats, pad error |
| story00-17 | 27 at `$92:BF74`, by `$1C2F` | `$92:BF53` | 32 x 4 | 18 tables, 202 strings: stories, endings, announcer |
| trial | `$93:DFDF` (21) | `$92:F63F` (2 rows), `$92:F892` (4 rows) | 32 x 2 or 4 | tutorial pages; 0 and 16-19 are score comments |
| race | `$93:E1DA` (13) | `$92:C44D` | 32 x 4 | race announcements |
| pad | `$93:DF59` | `$92:E8D8` | 20 x 3 | "plug the pad in" |

- Strings `$93:C240-DDFA` are covered with no gap but one spare `FF` at `$D667`. Trial strings overlap: page N's second
  half is page N+1's first half, so relocated English needs one string per page.
- Story scripts (`$93:BE60`) name the string of each page: ops in [screens.md](screens.md). Table `$C1F8` (chapters 0E-11)
  runs on through `$C208`: 24 entries, so the 27th word of the table list is a second name for its middle, not a chapter.

## Label tables (`$80:9930` records, not strings; verified by rendering each with `tools/blit.py`)

| Table | Content | Tiles |
|---|---|---|
| `$93:B8AA` (10) | course names かいがん かいぞく さるさん ねこさん おおかみ ゆきだるま おしろ とけいだい ぴえろ かくし | font |
| `$93:E400` (2) | ないよ, あるよ | font |
| `$93:FAB1` (2) | うでだめし, せつめい | font |
| `$93:FAFF` (5) | お し ま い ♥ (the end) | credits font, block `$37` |
| `$93:F270` (7) | betting tips: ながしだ! はかくじつ! でゆめみろ! はだめだ! !!!!! !　がな だな | betting art, block `$02` (0xE0000) |
| `$93:F142` (9) | the six condition faces with their labels | betting art 0xE0000 |
| `$93:F8F2` (4) | board praise: にほんいち よかったね わりとよい よいよい | passcode art 0xAD42D |
| `$93:DE89` (16) | passcode letters, value 0-15 = いろはにほへとちりぬるをわかよた | passcode art 0xAD42D |
| English already | `BC42` RESULT/1st-6th/DRIVER n/TOTAL RESULT, `BA80` 1st-25th, `DDFB` STEREO/MONAURAL, `DE43` OPTION/MUSIC/S E | font |
| Digits, frames | `B9EA B9FE DF09 E37C F23E F2B7 F976 FA02 BD5C F4BF`, `$9D:FF17` (12x8 picture frame) | |

## Raw text tilemaps (2 bytes a cell, font tiles; verified by rendering with `tools/bgmap.py`)

| ROM offset | Content |
|---|---|
| `0x3CE47` | "RACE / ねこさん コ〜ス / LAP" (course card; the name is overwritten from `$93:B8AA`) |
| `0x3D647` | DRIVER 1-6, RACE MATCH, COM LEVEL (English) |
| `0xE4057` | ぱぁてぃもぉど: 人 であそぶ / レース あそぶ / レース スタート / マルチプレイヤー5 ないよ / コントローラー  こ |
| `0xE8963` | party-mode prompts in the box under the menu (`party_setup`): あそぶにんずう を / きめてちょうだい, レースかいすう を / きめちゃってください, レースが スタートするよ！ |
| LZ block `$42` (0xEF9ED) | "no pad" page, 7 lines, BG3 map at VRAM `$0C00`; `$92:EC02` shows it when no pad answers (`$0155` = 0) in the intro or on the winner stage (scene `intro_no_pad`). Other screens show an English PAD ERROR instead |
| LZ block `$41` | staff credits, 3 pages (`docs/re/graphics.md`) |

Not ruled out: tile numbers built in code as `LDA #tile` chains. The marker build (phase 5) shows any that are left.
