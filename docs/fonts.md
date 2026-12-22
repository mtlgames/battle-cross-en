# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `fonts/Jersey10-Regular.ttf` | Google Fonts, https://github.com/google/fonts/tree/main/ofl/jersey10 (copied 2026-12-22 from the owner's bakutou-dochers repo) | SIL OFL 1.1, `fonts/Jersey10-OFL.txt` | yes, as rendered glyphs | all text pages (proportional, 16 px) and label letters (8x16 cells), `tools/vwf.py` | e and a opened up at build time (`vwf.HOLES`); M W m w redrawn 7 px wide for the labels (`vwf.NARROW`) |
| `fonts/Jersey20-Regular.ttf` | Google Fonts, https://github.com/google/fonts/tree/main/ofl/jersey20 (2026-12-22) | SIL OFL 1.1, `fonts/Jersey20-OFL.txt` | yes, as rendered glyphs | drawn text (`gfx.FACES`): menu buttons, intro words, result labels | buttons stretched 1.5 times in height |
| `fonts/Bangers-Regular.ttf` | Google Fonts, https://github.com/google/fonts/tree/main/ofl/bangers (2026-12-22) | SIL OFL 1.1, `fonts/Bangers-OFL.txt` | yes, as rendered glyphs | drawn text: Skill Test and results titles, passcode letters, shouts in pictures, GAME OVER | none |
| `fonts/Silkscreen-Regular.ttf`, `-Bold.ttf` | Google Fonts, https://github.com/google/fonts/tree/main/ofl/silkscreen (2026-12-22) | SIL OFL 1.1, `fonts/Silkscreen-OFL.txt` | yes, as rendered glyphs | drawn text: betting screens, plaque, small captions | none |
| `fonts/Tiny5.ttf` | Google Fonts, https://github.com/google/fonts/tree/main/ofl/tiny5 (2026-12-22, the variable font) | SIL OFL 1.1, `fonts/Tiny5-OFL.txt` | yes, as rendered glyphs | drawn text: comic panels, tiny captions | none |
