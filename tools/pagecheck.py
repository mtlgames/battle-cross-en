"""pagecheck.py: do the string viewer's screenshots show the pages that are in the ROM, pixel for pixel?

    python -X utf8 tools/pagecheck.py ROM DIR [DIR ..]     # DIRs with <group>_<index>.png from warp.lua's view_* scenes

Reads each page back from the built ROM (docs/re/text.md "English engine"), not from script/, and wants every ink pixel
bright in the shot. Lists strings no shot covers; exit 1 on any miss.
"""
import re
import sys
from pathlib import Path

from PIL import Image

import jptext
from jptext import off, u16

LEFT, TOP = 8, 158  # the story box in a 256x239 shot: map column 1, row 19, 7 lines of border, first line hidden


def slot(rom, group, i):
    if m := re.fullmatch(r"story([0-9A-F]{2})", group):
        return (0x930000 | u16(rom, jptext.STORY_LIST + int(m[1], 16) * 2)) + i * 2
    return jptext.GROUPS[group][0] + i * 2


def page(rom, at, rows):
    """Ink pixels {(x, y)} of the page a pointer slot names, and the page's address."""
    head = 0xA10000 | u16(rom, at)
    o = off(head & 0x7FFFFF)
    tiles = off(int.from_bytes(rom[o:o + 3], "little") & 0x7FFFFF)
    p, x, y, ink = o + 5, 0, 0, set()
    while y < rows:
        c = rom[p]
        p += 1
        if c == 0xFF:
            x, y = 0, y + 1
        elif c < 0xA0:
            for r in range(16):
                b = rom[tiles + c * 32 + r * 2 + 1]  # plane 1: the letters without their black edge
                ink |= {(x * 8 + k, y * 16 + r) for k in range(8) if b & 0x80 >> k}
            x += 1
        elif c < 0xF0:
            x += c - 0xA0
    return ink, head


if __name__ == "__main__":
    rom = Path(sys.argv[1]).read_bytes()
    jp = jptext.ROM.read_bytes()
    seen, bad = set(), 0
    for shot in sorted(s for d in sys.argv[2:] for s in Path(d).glob("*_[0-9][0-9].png")):
        group, i = shot.stem.rsplit("_", 1)
        rows = 2 if group == "trial" and int(i) not in (0, 16, 17, 18, 19) else 3 if (group, i) == ("menu", "04") else 4
        ink, head = page(rom, slot(rom, group, int(i)), rows)
        seen.add(head)
        im = Image.open(shot).convert("RGB")
        lost = sum(max(im.getpixel((LEFT + x, TOP + y))) < 200 for x, y in ink)  # max: speaker names are in colour
        if lost or not ink and jptext.decode(jp, 0x930000 | u16(jp, slot(jp, group, int(i))), rows)[0].strip():
            bad += 1
            print(f"{shot}: {lost} of {len(ink)} ink pixels missing")
    missing = [f"{g}_{i:02}" for g, i, _, _ in jptext.strings(jptext.ROM.read_bytes())
               if g in jptext.GROUPS and g != "pad" and 0xA10000 | u16(rom, slot(rom, g, i)) not in seen]
    for a, ps in jptext.story_tables(jptext.ROM.read_bytes()).items():
        missing += [f"{a:04X}+{i}" for i in range(len(ps)) if 0xA10000 | u16(rom, (0x930000 | a) + i * 2) not in seen]
    print(f"{len(seen)} pages checked, {bad} wrong, {len(missing)} table entries not shown: {' '.join(missing)}")
    sys.exit(bool(bad or missing))
