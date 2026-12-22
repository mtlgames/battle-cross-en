# Battle Cross English translation

Unofficial English fan translation of **Battle Cross** (Super Famicom, Imagineer, 1994): the source text and tools
that build the patch.

**Just want to play?** No release yet. When there is one, it will be under [Releases](../../releases). This repository
holds no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

Not started: the project setup is done, the text is still Japanese. Progress is in `docs/status.md`.

## What's here

| Path | What it is |
|---|---|
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ with pytest and Pillow, and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/battle-cross-en
cd battle-cross-en
# copy your dump to: rom/battle-cross.sfc
#   (1048576 bytes, no header, SHA-1 b7e3bb4ff5baa7b4714cb39e11ee021f9c270c74; the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py                          # -> build/battle-cross_en.sfc
python -X utf8 tools/check.py                          # tests
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. Battle Cross is (c) 1994 Imagineer; this project is not affiliated with them.
Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
