# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `SKILL.md` Step 0: a phase check written with `$SKILL` or `$(python tools/skill.py)` depends on the shell the harness re-runs it in. `tools/skill.py` here also runs a skill script (`tools/skill.py doctor.py ...`), as sibling repos do; the skill's own copy lacks this.
