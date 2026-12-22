# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, not started. Last build: identical to the original (2026-12-22).
- **Done:** Phase 0 (setup). Phase 1 (recon): text codes, all 250 strings, label tables, LZ format, ROM map, free space and
  the graphics-text survey are in `docs/re/`; `tests/test_recon.py` guards them. No earlier patch turned up in two web
  searches (romhacking.net itself not checked). Phase 2 (debug tool): `tools/debug/warp.lua` reaches all 86 scenes of
  `scenes.tsv` from a cold boot (menus, options, battle, party mode, betting, grand prix wins and losses, every story
  picture, trial, credits, missing pad) and shows every string in the story box; how the screens work is in `docs/re/screens.md`.
  Phase 3 (identity build): `tools/build.py` takes text, label tables and LZ blocks apart and writes them back, byte-identical
  (`tests/test_identity.py`). `tools/bank93.py` holds all strings, labels and pointer tables of bank `$93` and re-points
  tables at text that moved; `lz.pack` packs as the original did.
  Phase 4 (extract): `script/*.json` holds 283 entries and the build takes its text from there (`tools/extract.py`, layout
  in `docs/re/text.md`). `tests/test_extract.py` checks the roundtrip, that bank `$93` has no unexplained bytes, and sweeps
  the ROM and all LZ blocks for font-tile text. The sweep found two texts recon had missed: the party-mode prompts and the
  "no pad" page (new scene `intro_no_pad`).
- **Next:** Phase 5: font decision (8 px or proportional), English text in a new bank, marker build, box widths.
  - `bank93.write` only moves text inside its original room and raises when it is too long: English needs a new bank.
  - `extract.put_strings` wants the original number of `<n>` in each string and the same text for lines that trial pages
    share; `put_tiles` wants the original number of cells in a label or map line. Phase 5 replaces these limits.
  - Phase 5 will move text pointers: `warp.lua`'s viewer reads them from the game's tables (`TABLES`, `$92:BF74`), so a build
    that relocates or re-widths the tables needs the same change there.
  - English pages take longer to type: give scenes in `scenes.tsv` more frames when a final shot shows half a page.
  - The marker build must also show text whose tile numbers sit in code (`LDA #tile` chains): the sweep can't see those.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). The key map in
  `tools/emu-config/` is arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select.
- **Waiting on the user:** nothing.
