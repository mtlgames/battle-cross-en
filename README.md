# Battle Cross English translation

Unofficial English fan translation of **Battle Cross** (Super Famicom, Imagineer, 1994): the source text and tools
that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Screenshots

<p>
  <img src="docs/screenshots/01-menu.png" alt="Main menu" width="49%">
  <img src="docs/screenshots/02-story.png" alt="Hayato's opening" width="49%">
  <img src="docs/screenshots/03-betting.png" alt="Betting in the party mode" width="49%">
  <img src="docs/screenshots/04-ending.png" alt="Hayato's ending with a passcode" width="49%">
</p>

## Translation status

| Part | Status |
|---|---|
| Grand Prix: four racers' openings, defeats and endings, announcer, course introductions, finale | Translated |
| Staff credits | Translated |
| Menus and their help, options, passcode and character select | Translated |
| Skill Test: tutorial, result comments | Translated |
| Battle and the party (betting) mode | Translated |
| Text drawn as graphics: intro, comic panels, signs, result screens, passcode letters | Redrawn in English |
| Title logo (BATTLE CROSS) and a few labels such as RETIRE? YES NO | Already English in the original |

Known issues: none known, see [Issues](../../issues). Tested in Mesen (MesenCE), not on real hardware. Start from a fresh
boot: save states made with the Japanese game carry the old text and graphics. Passcodes use the letters A to P in the order
of the Japanese ones (いろはにほへとちりぬるをわかよた), so old passcodes still work.

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text: original Japanese and English. Translation fixes go here. |
| `asm/`, `fonts/` | The English text engine; the fonts it draws with. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, redraw graphics, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ with pytest and Pillow, the assembler [asar 1.91](https://github.com/RPGHacker/asar/releases/tag/v1.91)
as `tools/asar/asar.exe`, and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/battle-cross-en
cd battle-cross-en
# copy your dump to: rom/battle-cross.sfc
#   ("Battle Cross (Japan)": 1,048,576 bytes, no copier header, CRC32 5F5E9B0B, MD5 f0c2849e45efdf55ad078d78de427c42,
#   SHA-1 b7e3bb4ff5baa7b4714cb39e11ee021f9c270c74; the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py                          # -> build/battle-cross_en.sfc
python -X utf8 tools/check.py                          # tests
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT; fonts: SIL OFL 1.1 (`docs/fonts.md`). The original Japanese text in `script/` is the
rights holders' and is included only so the translation can be checked against it. Battle Cross is (c) 1994 Imagineer; this
project is not affiliated with them. Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
