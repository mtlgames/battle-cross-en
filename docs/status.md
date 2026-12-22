# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release: not started. Last build: 2 MB, all text and drawn text in English (2026-12-23).
- **Done:** Phase 0 (setup). Phase 1 (recon): text codes, all 250 strings, label tables, LZ format, ROM map, free space and
  the graphics-text survey are in `docs/re/`; `tests/test_recon.py` guards them. No earlier patch turned up in two web
  searches (romhacking.net itself not checked). Phase 2 (debug tool): `tools/debug/warp.lua` reaches all 90 scenes of
  `scenes.tsv` from a cold boot (menus, options, battle, party mode, betting, grand prix wins and losses, every story
  picture, trial, credits, missing pad) and shows every string in the story box; how the screens work is in `docs/re/screens.md`.
  Phase 3 (identity build): `build.build()` takes text, label tables and LZ blocks apart and writes them back, byte-identical
  (`tests/test_identity.py`). Phase 4 (extract): `script/*.json` holds 283 entries (`tools/extract.py`, layout in
  `docs/re/text.md`); `tests/test_extract.py` checks the roundtrip and sweeps the ROM for text outside it.
  Phase 5 (engine): pages are drawn at build time in Jersey 10 (proportional, about 42 letters in a 240 px row) and shown by
  `asm/text.asm`; labels and map lines are 8x16 letters (`docs/re/text.md` "English engine"). Every box is measured
  (`docs/boxes.tsv`, gate `tools/boxgate.py`); `tools/pagecheck.py` compared all 250 string pages on screen with the ROM.
  Phase 6 (translate): all 283 entries of `script/*.json` are English, reviewed for accuracy and read as a story chapter by
  chapter (`work/qa/story/`); names, voices and staff in `glossary.md`. Every row of the graphics survey
  (`docs/re/graphics.md`) is redrawn by `tools/gfx.py`, `gfx_story.py` (pictures) and `gfx_screens.py` (whole screens, on
  `gfx.Screens`), reviewed on Japanese/English pairs of emulator shots; `tests/test_graphics.py` guards the survey.
  All 89 scenes were re-shot from the English build (`work/states/`; the passcode and praise letters changed once more after
  that) and `tools/pagecheck.py` found all 249 pages of the viewer right.
  Phase 7 (checks): `tools/check.py` runs tests, script lint and box widths side by side; `tests/test_writes.py` allows
  writes only in named ranges and compares every packed block unpacked. The build now fixes the header checksum (it was the
  Japanese one). `docs/polish.md` is all ticked, each change seen in an emulator shot; the viewer's shots are of this build.
  The findings of both phase-7 reviews are fixed and re-shot; the second added the scene `bet_faces` (all six rider conditions,
  which `bet` picks by chance).
  Phase 8 (QA in the emulator): all 95 scenes re-shot from a cold boot, 169 sheets beside their Japanese twins read by the review
  agent until none had an open issue; all 283 strings seen on screen; `tools/qacheck.py` is the gate. New scenes: pause panel,
  leaving a trial, longest trial numbers, five-player betting, party-mode prompts with a multitap. Fixed: story text has a dark
  edge (the audience's hair made "Hayato" look like "Nayato"), leftover strokes in two pictures, HOORAY, TOO EASY, WE WIN, the TV
  heading, the passcode's O, party-mode rows ("1 Players"), a few line breaks.
- **Next:** Phase 9 (release): `tools/release.py` from the skill's `assets/release.py`, README, agent playtest of every chapter on
  the release candidate (`tools/debug/warp.lua` with `--var WIN=1` ends races), then the zip. Use `--passes 2` with `vqa.py`
  there. After any code, font or art change: `scene_states.py regen`, `tools/tour.py`, verdicts for what `qa_gate.py todo` lists.
  - Emulator slots are shared with other sessions on this machine: long scenes can wait minutes for one.
  - Tags for `en` are in the docstring of `tools/vwf.py`. Fewer line ends than the box has rows are fine, more are an error.
  - Label and map lines: one letter a cell, leading spaces count; at most 205 different half letters (tiles) over all labels.
  - `gfx.Screens.save()` says "N tiles short" when a screen has more different tiles than its block has room for: shorten the
    text or name blank tiles in `spare`. Blocks that outgrow their place move to `build.ART` by themselves.
- **Japanese shots** for comparison: `work/states_jp/` (one per scene, one per string of the viewer); not in git.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). The key map in
  `tools/emu-config/` is arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select.
- **Waiting on the user:** nothing.
