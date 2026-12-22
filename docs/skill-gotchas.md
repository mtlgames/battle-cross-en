# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `SKILL.md` Step 0: a phase check written with `$SKILL` or `$(python tools/skill.py)` depends on the shell the harness re-runs it in. `tools/skill.py` here also runs a skill script (`tools/skill.py doctor.py ...`), as sibling repos do; the skill's own copy lacks this.
- `pipeline.md` Recon: `relsearch.py` finds nothing when dakuten letters have codes of their own after the plain kana. Read the word's tile numbers off the VRAM tilemap, turn them into font-cell numbers, and search the ROM for that difference pattern: one hit at once.
- `graphics.md` Survey: an LZ block whose streams lie back to back can be found by structure (each stream must end where the next starts), so a whole-ROM scan needs no pointer table; abort a candidate as soon as one stream runs into the next (over 2 minutes became 21 s).
- `graphics.md` Survey: 16x16 sprites stored as four tiles in a row read as noise in a 16-column sheet. Render sprite blocks a second time in 2x2 cells (it showed a scrolling お休み中 sign).