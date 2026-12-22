# Graphics blocks, ROM map, free space

## LZ format (verified: `tools/lz.py` is a port of `$80:9DB9`; all 62 table blocks unpack and butt against each other)

`+0` u16 offset (from +0) of the literals, `+2` u16 offset (from +2) of the match bits, `+4` tag bytes. Tag bit 1 (high
bit first) = copy one literal. 0 = match: length, then distance, both prefix-coded in 16-bit little-endian words read
high bit first, with the code tables at `$80:9FEB-A13F`. Length code `$FF` ends the block. Longest match 255 bytes.

Block pointers may cross banks: the reader steps `$FFFF` to the next bank's `$8000`.

- Loader table `$93:FB41`: 0x43 entries of `u16 WRAM address, u24 source` (`$26`, `$32` and a few others are empty).
  `$92:E056` unpacks entry X to `$7F`, `$92:E084` to `$7E`; `$92:DFA6` then DMAs entry X of `$9D:FBC8` (7 bytes: DMA
  registers `$4300-4306`) to VRAM word `$36`.
- The intro sprite block at 0x20000 is loaded by `$81:A5B3` directly.
- `lz.py --scan` finds blocks by structure: 65 in the ROM. No pointer to 0x3E047, 0xAADFE, 0xAE3AA (identical to the live
  0xE0000) or 0xB010C was found: unused leftovers.
- `lz.pack` gives the original bytes for all 65 blocks (`tests/test_identity.py`), so an edited block is as small as the
  game's own would be. The original packer: plain greedy, longest then nearest match, up to 4095 back (the format reaches
  4096), no lazy step. A match that fills its 254-byte limit is stored as 253, except a run of one byte, which goes to
  255. Three zero bits follow the end code, so a block can end in an empty word: with it, neighbours butt exactly.
- Codes: length - 1 is Elias gamma up to 127, then seven 0s and 7 bits; distance - 1 is a prefix of 6 to 14 bits
  (`lz.DIST`).
- A packed block is at most 64 KB: the two header offsets are 16-bit.

## ROM map (file offsets)

| Range | Content |
|---|---|
| `0x00000-0x17FFF` | code, sound driver |
| `0x18000-0x3DFFF` | tables, raw tilemaps, course data |
| `0x20000-0x274F8`, `0x3E047-0x3FFC4` | LZ blocks (race sprites, credits) |
| `0x40000-0x5DFFF` | racer sprites, raw 4bpp |
| `0x68000-0x8FFFF` | course tilesets, raw 4bpp (no Japanese) |
| `0x90000-0x97FFF` | bank `$92`: menu, story and text code |
| `0x98000-0x9FFFF` | bank `$93`: text, label tables, loader tables |
| `0xA0000-0xCFE87` | LZ blocks back to back |
| `0xD0000-0xDFFFF` | code and tables (guess: read only as tile sheets); the long 00/FF stripes near the end hold stray bytes, so not free |
| `0xE0000-0xEFF05` | LZ blocks, raw maps, palettes |
| `0xF0000-0xFFFFF` | sound samples (guess: noise-like, no tiles) |

## Free space (candidates: `FF` runs; none tested with a trap byte yet)

`$80:A140-FFAF` (0x5E70), `$81:C22A-FFFF` (0x3DD6), `$82:D000-FFFF` (0x3000), `$8C:E000-FFFF` (0x2000),
`$86:F000-FFFF` (0x1000), `$83:F0CF-FFFF` (0xF31), `$84:F4FB-FFFF` (0xB05).

Preferred: expand to 2 MB (header size byte `0x7FD7` from `$0A` to `$0B`) and use banks `$A0-$BF`, which the game never
touches. The header says FastROM and the reset code sets `$420D`. Dialogue is read through a hardwired bank `$93`
(`$92:E59E`), so moved text needs that routine patched.
