# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `SKILL.md` Step 0: a phase check written with `$SKILL` or `$(python tools/skill.py)` depends on the shell the harness re-runs it in. `tools/skill.py` here also runs a skill script (`tools/skill.py doctor.py ...`), as sibling repos do; the skill's own copy lacks this.
- `pipeline.md` Recon: `relsearch.py` finds nothing when dakuten letters have codes of their own after the plain kana. Read the word's tile numbers off the VRAM tilemap, turn them into font-cell numbers, and search the ROM for that difference pattern: one hit at once.
- `graphics.md` Survey: an LZ block whose streams lie back to back can be found by structure (each stream must end where the next starts), so a whole-ROM scan needs no pointer table; abort a candidate as soon as one stream runs into the next (over 2 minutes became 21 s).
- `graphics.md` Survey: 16x16 sprites stored as four tiles in a row read as noise in a 16-column sheet. Render sprite blocks a second time in 2x2 cells (it showed a scrolling お休み中 sign).
- `pipeline.md` Identity: to match an LZ packer, log the original's matches and list only where plain greedy longest-nearest differs. Here that left two rules (window one short of the format's reach; 254+ stored as 253 unless a one-byte run), and gaps between neighbouring blocks showed the padding bits. 65 of 65 blocks exact.
- `pipeline.md` Identity: a byte-identical test passes for a build that copies. Wipe every range the build claims to write first, then compare.
- `emulator-qa.md` Hooks: `L.shot(name)` needs a name that ends in `.png`; without it the raw frame lands in a file `sheet.py` can't read.
- `emulator-qa.md` Debug tool: when each mode is a task or a screen loop, warp by driving the real menus from Lua (`L.press`) and poke only the variables of the next stage in an exec hook on its entry. The game then loads each screen's art itself.
- `emulator-qa.md` Debug tool: end a race or battle with the attract demo's own timer; it goes through the normal exit, so the results screens follow by themselves. Set the ranking in an exec hook just after the exit copies it.
- `emulator-qa.md` Debug tool: a warp that skips a screen also skips what it sets up. Here a page typed itself blank because an earlier page sets the text speed, and a prompt cut off mid-string broke the next string's counters.
- `emulator-qa.md` Long runs: `EMU_SLOTS` is shared by every session on the machine, so many short scenes queue. Put pages that follow each other (intro, credits, string groups) in one scene with a shot per page.
- `pipeline.md` Extract: when the font sits in VRAM and text is a tilemap, turn every letter's shape record into tile numbers and sweep the ROM and all unpacked blocks for top row + bottom row (32 cells on). Two seconds, and it found two Japanese texts that recon by eye had missed (party-mode prompts, a no-pad page). Skip runs with consecutive tile numbers: those are pictures.
- `emulator-qa.md` Debug tool: warp to the "no controller" page of every screen that has one; an on_read hook that returns 0 for the pad-present byte does it. Here a cold boot without a pad shows a full page of Japanese no tour reached.
- `platform-snes.md` Recon: `dis65816.py` is linear; a routine follower that keeps M/X through branches, `PHP`/`PLP` and the game's task yield (`tools/flow.py` here, 70 lines) read the whole flow in one pass.
