# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started. Last build: identical to the original (2026-12-22).
- **Done:** Phase 0 (setup). Phase 1 (recon): text codes, all 250 strings, label tables, LZ format, ROM map, free space and
  the graphics-text survey are in `docs/re/`; `tests/test_recon.py` guards them. No earlier patch turned up in two web
  searches (romhacking.net itself not checked).
- **Next:** Phase 2. Write `tools/debug/warp.lua` and `scenes.tsv`. Leads:
  - Story chapter = `$1C2F` (index into `$92:BF74`), string index in `$26`, picture art by `$92:BA49`.
  - Code that unpacks each screen's art (`LDX #block, JSR $E056/$E084`): intro `$92:83C7-8F92`, story stage and passcode
    `$92:A217` and `$92:C0A7`, game over `$92:B352` and `$92:B446`, betting `$92:D436`, options `$92:DE98`, ending and
    credits `$92:EF2D`, trial `$92:F687-F6BB` and `$92:FF01-FF43`. Text state is `$1C7A-$1C8C` (`docs/re/text.md`), enough for a string viewer:
    set pointer, columns, rows, cursor, then `$1C7A` = 1.
  - Scenes nobody has seen on screen: betting, results, party mode (map 0xE4057), game over, endings, credits. Their shots
    settle the rows marked "read in ..." in `docs/re/graphics.md`.
  - Controls: B or Start confirms on the main menu (A does nothing); B turns story pages.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). The key map in
  `tools/emu-config/` is arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select.
- **Waiting on the user:** nothing.
