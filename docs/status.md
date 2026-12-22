# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract, not started. Last build: identical to the original (2026-12-22).
- **Done:** Phase 0 (setup). Phase 1 (recon): text codes, all 250 strings, label tables, LZ format, ROM map, free space and
  the graphics-text survey are in `docs/re/`; `tests/test_recon.py` guards them. No earlier patch turned up in two web
  searches (romhacking.net itself not checked). Phase 2 (debug tool): `tools/debug/warp.lua` reaches all 85 scenes of
  `scenes.tsv` from a cold boot (menus, options, battle, party mode, betting, grand prix wins and losses, every story
  picture, trial, credits, missing pad) and shows every string in the story box; how the screens work is in `docs/re/screens.md`.
  Phase 3 (identity build): `tools/build.py` takes text, label tables and LZ blocks apart and writes them back, byte-identical
  (`tests/test_identity.py`). `tools/bank93.py` holds all strings, labels and pointer tables of bank `$93` and re-points
  tables at text that moved; `lz.pack` packs as the original did.
- **Next:** Phase 4. Extract the strings and label tables to `script/` (nothing there yet), with a roundtrip test
  (`jptext.encode(decode())`, already exact in memory) and a coverage test. The raw tilemaps with text (`0x3CE47`,
  `0x3D647`, `0xE4057`, credits block `$41`; `docs/re/text.md`) are not in `bank93.py`; the build leaves the raw ones as they are.
  - `bank93.write` only moves text inside its original room and raises when it is too long: English needs a new bank (phase 5).
  - Phase 5 will move text pointers: `warp.lua`'s viewer reads them from the game's tables (`TABLES`, `$92:BF74`), so a build
    that relocates or re-widths the tables needs the same change there.
  - English pages take longer to type: give scenes in `scenes.tsv` more frames when a final shot shows half a page.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). The key map in
  `tools/emu-config/` is arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select.
- **Waiting on the user:** nothing.
