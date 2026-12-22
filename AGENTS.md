# Battle Cross (SNES) English translation

Skill: translate-retro-game; `python tools/skill.py` prints its folder, `python tools/skill.py <script>.py ARGS` runs one of its scripts from any shell. Read its SKILL.md before ROM, text or QA work; never paste a `plugins/cache/<hash>` path.

## Commands (run from repo root)
- Build:    `python -X utf8 tools/build.py`        -> build/battle-cross_en.sfc (checks the dump against `rom.sha1` first)
- Markers:  `python -X utf8 tools/build.py --marker` -> build/battle-cross_marker.sfc, every string `[id] ...` filled to its box; `--text "ID=text"` tries one text
- Boxes:    `python -X utf8 tools/boxgate.py` (all English fits `docs/boxes.tsv`, the measured width of every row of every box)
- Scenes:   `python -X utf8 tools/scenes.py ROM OUT SCENE ..` warps to several scenes at once, one sheet; `python -X utf8 tools/pagecheck.py ROM work/states/_run/view_*` compares the string viewer's shots with the pages in the ROM
- Check:    `python -X utf8 tools/check.py`  (tests, incl. the write-range check, script lint, box widths; the pre-commit hook runs this)
- Smoke:    `python -X utf8 tools/skill.py emu.py build/battle-cross_en.sfc --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Warp:     `python -X utf8 tools/skill.py emu.py build/battle-cross_en.sfc --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='name'" --frames 900 --sheet` (names, frames: `tools/debug/scenes.tsv`; any story page `storyCC_OO`, any string group `view_race`; never ask the user to play to a scene)
- States:   `python -X utf8 tools/skill.py scene_states.py regen tools/debug/scenes.tsv --rom build/battle-cross_en.sfc --warp tools/debug/warp.lua --out work/states --jobs 8` after code, font or graphics changes: a state and proof shot per scene; `view_*`, `intro`, `credits` leave one shot per string or page in `work/states/_run/<scene>/`
- QA:       after the states, `python -X utf8 tools/tour.py` (sheets, Japanese twins, gate manifest; shots from before a rebuild count while `qa_gate.py scope` leaves them out), `qa_gate.py todo`, `vqa.py` with `docs/visual-qa-brief.md`; `python -X utf8 tools/qacheck.py` is the whole gate
- Code:     `python -X utf8 tools/flow.py 92B64F --m8 --x8` lists a routine along its real paths
- Release:  `python -X utf8 tools/release.py --version X.Y` (every gate, then patch, re-apply, audit, zip in `release/`; about 4 minutes; `--force` rebuilds a version; zip README: `docs/release-readme.txt`; never publish without the user)
- Playtest: agents per `docs/playtester-brief.md`; every report line ends up ticked in `docs/bugs.md` (release.py checks)
- Clean:    `python -X utf8 tools/clean.py` (published projects: lists rebuildable/downloadable files; `--yes` deletes)
- Fresh clone: `git config core.hooksPath tools/hooks`; `python -X utf8 tools/skill.py fetch_emu.py mesen --version qa-3`, then the same with `asar --version v1.91`; copy `tools/emu-config/mesen-settings.json` to `tools/mesen/settings.json`.

## Paths
- Original ROM: `rom/battle-cross.sfc` (the No-Intro-named dump, renamed; LoROM, 1 MB, no SRAM; gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Emulator: this repo's own copy in `tools/mesen/` (gitignored; version and URL in its `SOURCE.txt`; settings in `tools/emu-config/`). Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/` (JSON; `tools/extract.py` made it, layout in `docs/re/text.md`), drawn by `tools/vwf.py` (its docstring lists the tags `en` can use), shown by `asm/text.asm`. Letter codes: `tools/jptext.py`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`. Tool quirks: `docs/skill-gotchas.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
