# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate, not started. Last build: 2 MB, English engine, every string still a marker (2026-12-22).
- **Done:** Phase 0 (setup). Phase 1 (recon): text codes, all 250 strings, label tables, LZ format, ROM map, free space and
  the graphics-text survey are in `docs/re/`; `tests/test_recon.py` guards them. No earlier patch turned up in two web
  searches (romhacking.net itself not checked). Phase 2 (debug tool): `tools/debug/warp.lua` reaches all 89 scenes of
  `scenes.tsv` from a cold boot (menus, options, battle, party mode, betting, grand prix wins and losses, every story
  picture, trial, credits, missing pad) and shows every string in the story box; how the screens work is in `docs/re/screens.md`.
  Phase 3 (identity build): `build.build()` takes text, label tables and LZ blocks apart and writes them back, byte-identical
  (`tests/test_identity.py`). Phase 4 (extract): `script/*.json` holds 283 entries (`tools/extract.py`, layout in
  `docs/re/text.md`); `tests/test_extract.py` checks the roundtrip and sweeps the ROM for text outside it.
  Phase 5 (engine): pages are drawn at build time in Jersey 10 (proportional, about 42 letters in a 240 px row) and shown by
  `asm/text.asm`; labels and map lines are 8x16 letters (`docs/re/text.md` "English engine"). Every box is measured
  (`docs/boxes.tsv`, gate `tools/boxgate.py`); `tools/pagecheck.py` compared all 250 string pages on screen with the ROM.
- **Next:** Phase 6: glossary, then translate into the `en` fields of `script/*.json`.
  - Tags for `en` are in the docstring of `tools/vwf.py`; speaker names are tags (`<hayato>` ..), spelled and coloured in
    `vwf.NAMES` (Hepburn for now: settle them in `glossary.md` first). `<center>` centres a line; do that for the race
    announcements, whose Japanese centres with spaces. `<speed15> <speed4>` is a pause, as in the Japanese.
  - Fewer line ends than the box has rows are fine, more are an error. Menu help: the first line stays empty.
  - Trial pages no longer share lines: each entry is its own page.
  - Label and map lines: one letter a cell, leading spaces count, no padding needed at the end. Which cells are free is in the
    notes of `docs/boxes.tsv`. At most 205 different half letters (tiles) over all labels: the build fails beyond.
  - An entry without English shows its marker, so a build is always playable.
  - Redrawn graphics blocks that pack larger than the original need a new place: `build.put_block` raises; point the loader
    table (`$93:FB41`, 24-bit addresses) at the added megabyte.
  - `tools/batches.py` isn't here yet (copy it from the skill's assets and fill its adapter: widths from `vwf.width`).
- **Japanese shots** for comparison: `work/states_jp/` (one per scene, one per string of the viewer); not in git.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). The key map in
  `tools/emu-config/` is arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select.
- **Waiting on the user:** nothing.
