# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [text.md](text.md) | encoding, control codes, drawing code, string and label tables, raw text maps | verified |
| [compression.md](compression.md) | LZ format, block table, ROM map, free space | verified; free space untested |
| [screens.md](screens.md) | tasks, screen ids, race end, grand prix flow, story script ops, passcodes | verified by disassembly and warps |
| [graphics.md](graphics.md) | survey of all Japanese drawn as tiles, credits text, with redraw state | verified; all rows but G11 seen on screen |
