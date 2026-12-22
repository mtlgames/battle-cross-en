# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started. Last build: identical to the original (2026-12-22).
- **Done:** Phase 0. Repo wired, MesenCE qa-3 and asar v1.91 in `tools/`, `--selfcheck` passes on the dump, guard hook
  blocks the canary, pre-commit rejects a failing test, smoke reaches the main menu.
- **Next:** Phase 1. Text encoding, pointers, control codes, compression, free space, graphics-text survey, earlier
  patches (one web search found none; romhacking.net not checked). Start from the hostess's text box on the main menu
  (`tools/routes/boot.txt`): いらっしゃいませ。/ きょうもたのしんで ね。
  Graphics text seen so far: main-menu buttons ばとる, ぐるんぷり, うでだめし, おぷしょん; the attract intro's
  full-screen words (野望, 熱く, 燃える, しい...: caught mid-animation) and its ゴォ〜 sound effect. The title screen is
  already English.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). The key map in
  `tools/emu-config/` is arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select.
- **Waiting on the user:** nothing.
