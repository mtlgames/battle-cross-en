# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `fonts/Jersey10-Regular.ttf` | Google Fonts, https://github.com/google/fonts/tree/main/ofl/jersey10 (copied 2026-12-22 from the owner's bakutou-dochers repo) | SIL OFL 1.1, `fonts/Jersey10-OFL.txt` | yes, as rendered glyphs | all text pages (proportional, 16 px) and label letters (8x16 cells), `tools/vwf.py` | none in the pages; M W m w redrawn 7 px wide for the labels (`vwf.NARROW`) |
