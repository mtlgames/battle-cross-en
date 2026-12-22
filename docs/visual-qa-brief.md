# Visual-QA reviewer brief - Battle Cross (SNES)

You review contact sheets from a translated build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- The original ROM's sheets (`work/qa/tour_jp/`, same ids) and `glossary.md`.

## How to look
- Read each sheet whole first. If you can't read a line letter by letter, zoom:
  `python -X utf8 tools/skill.py sheet.py SHEET.png --crop x,y,w,h --zoom 3 --out <scratch>/<your chunk>/crop.png`.
- When something looks wrong, open the same id from `tour_jp/`. If the original shows the same thing, it is the game's own
  behaviour: `ok`, with a note.

## Judge
The picture is the English build on the left and the Japanese original on the right (some sheets have no original).
Ids `text_<group>_<n>` are up to eight crops of the text box, one string each, from a debug viewer that shows every string
in the story box: judge letters, spelling, line breaks and the box edges there. Every other id is one whole screen.

An `issue` is any of:
- Japanese still visible;
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: an option in its selection box or cursor brackets, a label, a bubble;
- garbage tiles, wrong or missing glyphs, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a page ending mid-sentence, a one-word last line;
- an empty box where text belongs;
- a cursor or icon covering a letter; two choices joined on one line or under one cursor; a page whose first row is blank
  though the original's is not; text left over from the previous entry or screen; a credits or list line cut at a page edge;
  Japanese pixels left beside English;
- a misspelt or missing word, or a name that differs from `glossary.md`.

A defect that repeats across lines or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor"
or "nit" is never a reason for `ok`: a systematic defect is the most important kind to report.

Standing non-bugs, `ok`:
- text still typing out, a box mid-fade or mid-scroll, a cursor caught mid-blink;
- riders, clouds, rabbits and coins in other places than in the original's shot; other odds, faces or tips (drawn by chance);
- anything identical in the original's sheet;
- in `text_*` sheets: the picture behind or above the box, a box taller than its text, and short lines: the comedy is
  paced by line ends, and many boxes of the real screens are narrower than the viewer's;
- story text stands on the backs of an audience's heads: light grey dots and dark shapes beside letters are hair, not
  accents, commas or extra strokes (`Heat 1` has no apostrophe). Compare the same spot in the original before you report one;
- race screens: the little panels at the top cycle through faces, mugs, stars and two GOs that slide in and out, cut by the
  panel's edge (untouched original art, same pixels there); riders who sit out also get a scrolling
  `ON BREAK`, a letter or two at a time;
- `Clock Tower Course` starts one pixel from the ring cursor: the longest name, ending where the others do;
- a sentence that goes on in the next string: the original splits those speeches too;
- the slanted left scroll on story pages says GO; the seal character beside it is drawn decoration;
- `IMAGICT`-like tiny signs on the city buildings: the publisher's name, too small for more pixels;
- a few English words that were English in the original (TOTAL RESULT, DRIVER 1, RETIRE? YES NO, PAD ERROR).

## Verdicts
Write your verdict file once you have read every sheet, one line per id in the chunk:
`id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, which text, what is wrong).
Then return a short summary: counts, and the issues one per line.
