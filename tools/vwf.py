"""vwf.py: English text to what asm/text.asm shows: pages in a proportional font, and 8-pixel letters for the labels.

A page is drawn here, at build time: page(font, text, px) -> (codes, tiles). Codes: 0-78 = an 8x16 cell of the page, A0+n = n blank cells, F0+n = palette n, FA-FF as in the original (docs/re/text.md).
Tags: those of jptext.CODES (<speed1> <speed4> <speed15> <instant> <typed>), <n> line end, <center> at the start of a
line, <heart> <grin> <sweat> (the game's own symbols), and the speaker names in NAMES.
"""
import functools
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = ImageFont.truetype(str(ROOT / "fonts/Jersey10-Regular.ttf"), 16, layout_engine=ImageFont.Layout.BASIC)
MARGIN = 2  # columns kept left of the pen while drawing
NL = "<n>"
CELLS = 120  # the page buffer: 4 lines of 30 cells ..
BLANK = 25  # .. and one between that stays empty: tile $100 is the blank of the game's own labels and box clear
MAX_CODES = 250  # the string index is one byte and starts at the header's 5
TIMING = {"<typed>": 0xFA, "<instant>": 0xFB, "<speed1>": 0xFC, "<speed15>": 0xFD, "<speed4>": 0xFE}
# speaker names, drawn at once in the colour the original gives them: (text, palette)
NAMES = {"<hayato>": ("Hayato", 1), "<oyaji>": ("Oyaji", 2), "<erika>": ("Erika", 3), "<tsuyoshi>": ("Tsuyoshi", 4),
         "<announcer>": ("Announcer", 0), "<usagiman>": ("Usagiman", 0), "<tv>": ("TV", 0),
         "<flyer>": ("Flyer", 0)}
# the game's own symbols: font tiles, top row then bottom row
SYMBOLS = {"<heart>": ((0x263, 0x264), (0x273, 0x274)), "<grin>": ((0x261, 0x262), (0x271, 0x272)),
           "<sweat>": ((0x24E,), (0x25E,))}
# pixels taken out of the font's letters: its e and a are solid at this size, an e read as an o
HOLES = {"e": [(2, 10), (3, 10), (4, 10), (5, 10)], "a": [(2, 10), (3, 10)]}
# letters wider than a label cell, redrawn 7 pixels wide; first row = row 4 (capitals) or 6
NARROW = {
    "M": (4, "##...##", "###.###", "#######", "#######", "##.#.##", "##...##", "##...##", "##...##", "##...##"),
    "W": (4, "##...##", "##...##", "##...##", "##...##", "##.#.##", "#######", "#######", "###.###", "##...##"),
    "m": (6, "######.", "#######", "##.#.##", "##.#.##", "##.#.##", "##.#.##", "##.#.##"),
    "w": (6, "##.#.##", "##.#.##", "##.#.##", "##.#.##", "##.#.##", "#######", ".##.##."),
}


@functools.cache
def glyph(c):
    """(16 rows of column sets relative to the pen, advance)"""
    im = Image.new("1", (24, 16))
    draw = ImageDraw.Draw(im)
    draw.fontmode = "1"
    draw.text((MARGIN, 0), c, font=FONT, fill=1)
    if c != " " and (not c.isascii() or not c.isprintable() or not im.getbbox()):
        raise ValueError(f"no letter {c!r} in the font")
    rows = [[x - MARGIN for x in range(24) if im.getpixel((x, y)) and (x - MARGIN, y) not in HOLES.get(c, ())]
            for y in range(16)]
    # the advance of 1 & W j m w ends with their ink at this size: they would touch the next letter
    return rows, max([round(FONT.getlength(c))] + [r[-1] + 2 for r in rows if r])


def symbol(font, tag):
    """A symbol of the game's font block as glyph() gives it (its two brighter colours: one alone made the drop an arrow)."""
    rows = []
    for half in SYMBOLS[tag]:
        for y in range(8):
            rows.append([i * 8 + x for i, t in enumerate(half) for x in range(8)
                         if font[t * 16 + y * 2 + 1] & 0x80 >> x])
    return rows, 8 * len(SYMBOLS[tag][0]) + 1


def tokens(line):
    return re.findall(r"<[^>]*>|.", line)


def width(font, line):
    """Pixels from the first pen position to the last ink column."""
    pen = end = 0
    for t in tokens(line):
        if t in TIMING or t == "<center>":
            continue
        for c in NAMES[t][0] if t in NAMES else [t]:
            rows, adv = symbol(font, t) if t in SYMBOLS else glyph(c)
            end = max([end] + [pen + x + 1 for r in rows for x in r])
            pen += adv
    return end


def two_planes(rows):
    """Bytes of pixels as 2bpp tiles in colour 3."""
    return bytes(b for r in rows for b in (r, r))


def outlined(ink, x):
    """Tiles of cell x of a line ({cell: 16 rows}): letters in colour 3, a one-pixel edge in colour 1. Only cells with ink
    are drawn, so an edge that would need a cell of its own is left out."""
    none = [0] * 16
    wide = [a << 16 | b << 8 | c for a, b, c in zip(*(ink.get(i, none) for i in (x - 1, x, x + 1)))]
    wide = [r << 1 | r | r >> 1 for r in wide]
    edge = [(a | b | c) >> 8 & 0xFF for a, b, c in zip([0] + wide, wide, wide[1:] + [0])]
    return bytes(b for e, r in zip(edge, ink[x]) for b in (e, r))


def draw_line(font, line, px, outline=False):
    """(codes, tiles) with cell codes counted from 0 in this line."""
    pen = max(0, (px - width(font, line)) // 2) if line.startswith("<center>") else 0
    ink, events, speed = {}, [], None  # events: (cell they come before, code)

    def put(rows, adv):
        nonlocal pen
        for y, r in enumerate(rows):
            for x in r:
                ink.setdefault(max(0, pen + x) // 8, [0] * 16)[y] |= 0x80 >> max(0, pen + x) % 8
        pen += adv

    for t in tokens(line):
        if t == "<center>":
            continue
        # what is typed before a tag is on screen when it acts: cells the pen has touched come first
        cell = -(-pen // 8)
        if t in TIMING:
            events.append((cell, TIMING[t]))
            speed = t
        elif t in NAMES:
            text, palette = NAMES[t]
            pen = cell * 8
            events += [(cell, 0xF0 + palette), (cell, TIMING["<instant>"])]
            for c in text:
                put(*glyph(c))
            pen = -(-pen // 8) * 8
            events += [(pen // 8, TIMING["<typed>"]), (pen // 8, 0xF0)]
        elif t in SYMBOLS:
            put(*symbol(font, t))
        elif t[0] == "<":
            raise ValueError(f"unknown tag {t}")
        else:
            if t == " " and speed == "<speed15>":
                events.append((cell, TIMING["<speed15>"]))  # a pause: a code takes one step without drawing
            put(*glyph(t))
    codes, tiles, blank = [], b"", 0

    def skip():
        nonlocal blank
        if blank:
            codes.append(0xA0 + blank)
        blank = 0

    for x in range(max([-1, *ink, *(c for c, _ in events)]) + 1 + bool(events)):
        for at, code in events:
            if at == x:
                skip()
                codes.append(code)
        if x in ink:
            skip()
            codes.append(len(tiles) // 32)
            tiles += outlined(ink, x) if outline else two_planes(ink[x])
        else:
            blank += 1
    return codes, tiles


def page(font, text, px, outline=False):
    """(codes, tiles) of a string; font: the game's unpacked font block, px: the width of each row of the box.
    outline: colour 1 around the letters, for the boxes whose palettes have black there (build.OUTLINED)."""
    lines = text.removesuffix(NL).split(NL)
    if len(lines) > len(px):
        raise ValueError(f"{len(lines)} lines, the box has {len(px)}")
    codes, tiles = [], b""
    for i, (line, room) in enumerate(zip(lines + [""] * (len(px) - len(lines)), px)):
        if (w := width(font, line)) > room:
            raise ValueError(f"line {i + 1} is {w} px wide, the box {room}: {line}")
        c, t = draw_line(font, line, room, outline)
        codes += [number(x + len(tiles) // 32) if x < 0xA0 else x for x in c] + [0xFF]
        tiles += t
    if len(tiles) > CELLS * 32 or len(codes) > MAX_CODES:
        raise ValueError(f"page too full: {len(tiles) // 32} cells, {len(codes)} codes")
    if len(tiles) > BLANK * 32:
        tiles = tiles[:BLANK * 32] + bytes(32) + tiles[BLANK * 32:]
    return bytes(codes), tiles


def number(cell):
    return cell + (cell >= BLANK)


def cell(c):
    """A letter centred in one 8x16 label cell: (top tile, bottom tile)."""
    if c in NARROW:
        top, *art = NARROW[c]
        rows = [[]] * top + [[x for x, p in enumerate(r) if p == "#"] for r in art]
        rows += [[]] * (16 - len(rows))
    else:
        rows, _ = glyph(c)
    xs = [x for r in rows for x in r]
    left = min(xs, default=0)
    room = 8 - (max(xs, default=0) + 1 - left)
    if room < 0:
        raise ValueError(f"{c!r} is wider than a label cell: redraw it in vwf.NARROW")
    bits = [sum(0x80 >> x - left + room // 2 for x in r) for r in rows]
    return two_planes(bits[:8]), two_planes(bits[8:])
