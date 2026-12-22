"""tiletext.py: text stored as font tile numbers, in label records and raw tilemaps (docs/re/text.md), to and from text.

Cells are 10-bit tile numbers (attribute bits masked off by the caller), a top row and the row under it. A letter is
the glyph record of its text code; a blank cell reads as the space, a cell no letter explains as [top:bottom] in hex.
"""
import re

import blit
import jptext
from jptext import off

HIGH = 0x92E661  # attribute byte per code: its low two bits are the tile number's high bits
BLANK = "　"
EXTRA = {"人": ([0x26B, 0x26C], [0x27B, 0x27C]), "<thin>": ([0x267], [0x277])}  # drawn in maps, no code of their own


def shapes(rom):
    """{text: (top cells, bottom cells)} for every code two rows high, widest first (が must match before か)."""
    out = dict(EXTRA)
    for code, p in enumerate(blit.table(rom, 0x93E420, 0xDF)):
        w, h, tiles = blit.record(rom, 0x930000, p)
        hi = (rom[off(HIGH) + code] & 3) << 8
        cells = [t | hi if t else 0 for t in tiles]
        if h == 2:
            out[jptext.CODES[code]] = cells[:w], cells[w:]
    return dict(sorted(out.items(), key=lambda g: -len(g[1][0])))


def read(glyphs, top, bottom):
    out, x = "", 0
    while x < len(top):
        for text, (t, b) in glyphs.items():
            if top[x:x + len(t)] == t and bottom[x:x + len(b)] == b:
                break
        else:
            text, t = f"[{top[x]:03X}:{bottom[x]:03X}]", [0]
        out += text
        x += len(t)
    return out


def write(glyphs, text):
    """(top cells, bottom cells); KeyError on a letter the font has no tiles for."""
    top, bottom = [], []
    for t in re.findall(r"\[[^]]+\]|<[^>]+>|.", text):
        a, b = ([int(t[1:4], 16)], [int(t[5:8], 16)]) if t[0] == "[" else glyphs[t]
        top += a
        bottom += b
    return top, bottom
