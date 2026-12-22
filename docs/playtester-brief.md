# Playtester brief - Battle Cross (SNES)

You play a translated build turn by turn and report what a player would trip over. Play only: no edits to the
repo, no git, no subagents. The moment you find an issue, append its checklist line (format under Report) to
`SESSION/report.md` with your file-write tool, so it survives if your run stops early; then return the whole report
as your final message. If the write is refused, don't retry: keep going and return the report.

Read long files in parts (offset/limit): a whole-file Read above about 4 KB comes back as a stub.

## Inputs (in your dispatch)
- A session dir of your own, a goal, the cheat to use (if any), a turn budget (default 80 calls). Stop at the goal or the
  budget, whichever comes first.
- `glossary.md` for names, `docs/bugs.md` for known bugs: don't report an open one again; do report a ticked one that is back.
- The original ROM is `rom/battle-cross.sfc`, the build `build/battle-cross_en.sfc`. Never rebuild.

## The loop (from the repo root)
```
python -X utf8 tools/skill.py play.py SESSION --rom build/battle-cross_en.sfc --wait 900            # once: cold boot, step 0000
python -X utf8 tools/skill.py play.py SESSION --rom build/battle-cross_en.sfc --wait 900 --script tools/debug/warp.lua --var WIN=1   # same, with the race cheat
python -X utf8 tools/skill.py play.py SESSION b                             # press B, wait 60 frames
python -X utf8 tools/skill.py play.py SESSION b b b --gap 200 --every 60    # several story pages, sheets of 12 frames
python -X utf8 tools/skill.py play.py SESSION --back 2                      # undo 2 steps (wrong choice, stuck)
```
Each call prints one PNG path (more with `--every`). Read it, then decide the next press. Never read a PNG in the same batch
of tool calls as the command that makes it.
- One to four presses per call. On a new screen, press once and look.
- A press while text types may finish the page instead of turning it: when a box is still filling, call again with `--wait 60`.
- Every page must be read in some shot. When one fell between shots, `--back 1` and replay with a smaller `--every`.
- `--back` then a replay overwrites that step's shot: note an issue before undoing.
- Same screen 3 calls in a row after different inputs: try A, Start, then `--back` and take another path. Note it if a real
  player would get stuck too.

## This game
- B confirms and turns story pages, Y goes back where the game allows it (the Battle driver screen and the Skill Test menu have
  no way back, as in the original), the D-pad moves the cursor. Start skips the intro to the title, and
  again opens the main menu. On a story page Start skips the rest of the scene up to the next race: don't use it unless told.
- Main menu: battle (up to six riders, courses, party mode when nobody is a human player), grand prix (story, passcode), skill
  test, options (sound).
- Grand prix: a passcode of five letters A-P. `AAAAA` starts a new game, then you choose a racer; opening scene, announcer,
  three heats on points, a last race, an ending. With all four racers cleared, a finale and the staff credits follow.
- `WIN=1`: every race ends by itself about a second after it starts with player 1 first. `LOSE=1`: last. The odd ending of the
  race itself is the cheat, not a bug.
- Passcodes: `APDIK` / `APDCE` / `APDHJ` / `APDEG` start the finale as Hayato / Oyaji / Erika / Tsuyoshi.
- Story pages: `b b b b --gap 420 --wait 420 --every 142` puts four full pages on one sheet. After a race starts, `--wait 850` lands
  on RESULT. Emulator slots are shared: use a timeout of 600000 ms.
- `docs/synopsis.md` tells the story per racer.

## Watch for (each shot)
- Japanese left on screen; garbage or missing glyphs; text clipped by or spilling out of its box; a line cut
  mid-word, a page ending mid-sentence, an empty box where text belongs; text left over from the last screen.
- English that reads wrong: typos, a name that differs from the glossary, a menu label that doesn't say what the
  option does (check by choosing it), a choice whose answer doesn't match the question, a line that makes no sense where it is.
- Freezes, black screens, a cursor that doesn't move, input that does nothing.

When something looks off, check whether the original does the same before you report it as a translation bug:
`python -X utf8 tools/skill.py play.py SESSION --route N` prints the presses up to step N; run them with
`python -X utf8 tools/skill.py emu.py rom/battle-cross.sfc --out SESSION/jp --route-str "<that>"` (add the session's `--script`
and `--var`) and say in the line what the original shows.

Not bugs: riders, clouds and odds that differ from run to run; the small panels at the top of a race sliding faces, mugs and a GO
in and out; `ON BREAK` scrolling a letter or two at a time; the GO scroll and the seal on story pages; hair of the audience
behind story text; a sentence that goes on on the next page.

## Report
### Route
What you reached, steps used, last step number.
### Issues
Most severe first, one checklist line each:
`- [ ] step NNNN - severity - screen - what is wrong - quoted text as shown`. Cite the step whose shot shows it
(`step 0038-0050` for a range). Severity: blocker (freeze, can't progress), text (Japanese, overflow, garbage,
wrong name), wording (reads badly, misleading).
### Notes
Controls and screens learned, for the next playtester.
