# Screens, story scripts, passcodes

How the game moves between screens, as `tools/debug/warp.lua` drives it. Verified by disassembly (`tools/flow.py ADDR --m8 --x8`)
and by the warps themselves unless marked guess. Addresses: CPU, RAM in bank `$7E`.

## Tasks

- Main loop `$92:8000`. Ten cooperative tasks: active `$1B02+n`, frames to sleep `$1B12+n`, resume address `$1B22+2n`,
  stack `$1B42+2n`. A task yields with `LDA #<resume, LDY #>resume, LDX #frames, JMP $818D`. `$81D7` starts task X at `$36`,
  `$81B9` kills task A, `$81C4` ends the current one.
- `$1B6E` / `$1B6D` nonzero: the main loop runs a race (`$81:8000`; demo / real) and comes back after it.
- `$1C29` is the screen id: index of the per-frame handler table `$92:E889`; 0 while a screen fades or loads.

| Task code | Mode | `$1C29` |
|---|---|---|
| `$92:8291` | intro (step `$1C23`, script `$92:9008`, handlers `$92:8580`), title (`$1B65` = 1), then the demo race | 0C in the intro |
| `$92:90B1` | main menu, item `$1C1F` 0-3; task code table `$92:8143` | 1 |
| `$92:96DB` | battle: drivers, course, results; tally (and the shares, with two or more players); winner on stage | 2; 8; 0D |
| `$92:C7CF`, `$92:C18B` | party mode: chosen in battle when no driver is a player; set-up, betting, announcer, final table | 0B, 6, 0E, 0F |
| `$92:AFD6` | grand prix: passcode, racer select, story pages, results and points | 4, 3, 5, 2 |
| `$92:F196` | trial: menu, tutorial pages, result panel | 2, 9, 0A |
| `$92:DCBA` | options | 2 |
| `$92:ED33` | staff credits: pages `$1C2F`, panels, おしまい | 0 |

## Races

`$58` = `$80` while one runs. `$81:8238` ends it: copies each driver's place (0-5) to `$06C0+n` and a flag (retired: guess) to `$0714+n`.
The demo flag `$06BE` with timer `$0CF4` (16-bit, frames) reaches that exit by itself, which is how the warps end a race.
Driver kinds `$06CC+n`: 0 player, 1 computer, 3 nobody. Course `$06BA`, 0-9 in the order of the name table `$93:B8AA`; 9 (かくし)
only opens while L or R is held on the course page (battle `$92:A7A1`, trial `$92:F2F2`).

Start pauses (`$81:864C`): RETIRE? YES/NO, drawn in English by the original; `$071A` = 1 while YES is picked, and leaving that way
skips the results (trial: back to its menu, `$92:F208`). Trial panel: `$1C34` dots points, `$1474` hits, `$147A` time points, each up
to 100. Party mode: `$1C2E` players (one digit), purses `$3000+5n`, five digits; `$0153` nonzero = a multitap is plugged in.

## Grand prix

- `$1C2F` chapter, `$1C30` racers cleared (bits 0-3), `$1C32` course, `$1C34+n` points, `$1B69` stage count.
- `$92:B1B6` starts each stage: `$1B69` + 1; below 3 it shows the story from script offset `$1B6B`; at 3 a player with fewer
  points than a rival loses (`$92:B432`: chapter + 4), and at 4 a player who does not lose wins (`$92:B323`: chapter + 8, cleared bit).
- Chapters: 00-03 racer openings, 04-07 lost, 08-0B won, 0C announcer before the first three races, 0D before the fourth, 0E-11 the
  last race (all four cleared), 12-15 lost it, 16-19 won it, then the credits. Racers in order: はやと, おやぢ, えりか, つよし.
- Picture art loads by chapter at the stage start (`$92:B9AF`, list `$92:BA49`: 0-3 one block each, 0C-0D block `$0A`, 0E and up
  block 5). 08-0B load nothing: they draw with the racer's block, so a jump straight to them shows garbage.
- Text speed `$1C8C` is set to 4 by the page before a race (`$92:B241`); the winning pages rely on it.

### Story scripts (`$93:BE60`, 26 pointers; interpreter `$92:B64F`)

A byte below `$80` shows that string of the chapter's table and waits for B. Others:

| Op | Effect | Op | Effect |
|---|---|---|---|
| `FE aa bb` | background aa, picture bb | `F4`, `F2` | picture of the coming course |
| `FF` | next is a race (acts as Start) | `F3` | string 7 + course |
| `FD` | string `$25`, stop | `F1` | staff credits |
| `FC` | back to the passcode screen | `F0` | clear the picture |
| `FB` / `FA` | fade out / in | `EF` | pick the next course |
| `F9 nn` | unpack LZ block nn | `EE` | pick the fourth course |
| `F8` / `F7` | go to chapter 0C / 0D, come back at the next op | `ED`, `EC` | results music, driver cards (guess) |
| `F6` | come back from 0C or 0D | `EB nn` | sound nn |
| `F5` | string `0E` + course | `EA` | line up the last race's drivers |

Scripts of 04-07, 08-0B, 0E-11 overlap (each runs until its own `FC`/`F1`), so page counts can change only by rewriting them.
Start on any page skips to the next `FF`, `FC`, `FB`, `F0` or `F6`.

## Passcode

Five letters, values 0-15 (`いろはに…`), at `$1C44-48`: a random pick r; cleared bits; place of the course in list
`$87:(word at $92:B528 + 2*(r/4))`; place of racer + 1 in list `$92:B530` likewise; low nibble of the sum of the first four.
Only courses 0, 2, 5 and 7 have a place. `いいいいい` starts a new game. Written at `$92:B48E`, read at `$92:BB62`.
