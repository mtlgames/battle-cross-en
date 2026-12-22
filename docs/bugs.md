# Bugs from playtests

One checklist line per report: ticked with the fix, or with the ruling when it stays.

## 2026-12-23 playtest of the release candidate (build sha1 2c4a10532d16)

Eight playtesters: the four racers' routes won, all four lost, finale won and lost with the credits, menus with the intro,
options, Skill Test and a real battle, party mode. No blockers. Evidence: `work/playtest/<session>/NNNN.png`.

- [x] `menus` 0018 - text - Skill Test, How to Play: the page turns by itself before "The faster you ride, the higher your score!"
  is typed out. Fixed: "Ride faster, score higher!", up in full for about 30 frames (typing speed is fixed on these pages)
- [x] `menus` 0036 - wording - Skill Test results: the slime row counts points, not hits. Fixed: "POINTS"
- [x] `finale` 0015 - wording - "ride together into the sunset", but the picture shows them on foot. Fixed: "run together", "ran off"
- [x] `finale` 0008 - text - leftover pixels of the kanji under "HERE!". Fixed
- [x] `finale` 0015 - text - leftover pixel left of the M in RUMBLE. Fixed; all 29 redrawn pictures checked for others, none
- [x] `finale` 0005, `lose_finale` 0003 - wording - "3 years later" beside "three days later". Fixed: "Three years later"
- [x] `lose_finale` 0005 - wording - "But" alone on a line. Fixed: "But I can't race"
- [x] `lose_finale` 0007 - wording - foot of the ! in "WE'RE HERE!" behind the hair. Fixed: letters 2 px higher
- [x] `lose_hayato` 0011, `tsuyoshi` 0020 - wording - "Now" alone on a line reads like a broken line. Fixed: "Now," (the pause stays)
- [x] `tsuyoshi` 0028 - wording - "But" alone on a line. Fixed: "But what about your prize money..."
- [x] `tsuyoshi` 0029 - wording - "ALL OUT..." reads as "no food left". Fixed: "DEAD SERIOUS..."
- [x] `oyaji` 0011 - text - boxes behind the HAs cut the flames and the sleeve. Fixed: letters straight on the flames
- [x] `oyaji` 0011 - wording - quote mark and apostrophe run together in "'Course there ain't!". Fixed: "There sure ain't!"
- [x] `hayato` 0034 - wording - "speed in the truest sense" is stiff. Fixed: "You'll need to be truly fast!"

Same in the original, so left: yellower announcer picture before the final; the screen after THE END stays; no way back from the
Battle driver screen and the Skill Test menu; coins for a broke player on the last party table; flyer cut off at the bottom.
