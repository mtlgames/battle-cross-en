"""gfx.py: text drawn as graphics, redrawn in English (survey and row numbers: docs/re/graphics.md).

redraw(rom) unpacks the game's blocks, takes the Japanese strokes out, letters the English over them in the same palette
colours and returns {file offset: block}. Nothing of the original art is stored here: every picture is an edit of the dump.
The rows live in tools/gfx_*.py, one module per screen group.

    python -X utf8 tools/gfx.py OUT.png [BLOCK_HEX#PICTURE ..]     # story pictures before | after, grey

A Canvas is a picture of palette indices put together from tiles. Coordinates are its pixels, rects are x0,y0,x1,y1 with
the end outside.
"""
import functools
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import lz
import vwf

FONTS = Path(__file__).resolve().parents[1] / "fonts"
# name: (file, size[, stretched so many times in height])
FACES = {"tiny": ("Tiny5.ttf", 8), "small": ("Silkscreen-Regular.ttf", 8), "bold": ("Silkscreen-Bold.ttf", 8),
         "start": ("Silkscreen-Bold.ttf", 8, 1.4),
         "text": ("Jersey10-Regular.ttf", 16), "label": ("Jersey20-Regular.ttf", 17), "title": ("Jersey20-Regular.ttf", 34),
         "tall": ("Jersey10-Regular.ttf", 16, 1.5), "button": ("Jersey20-Regular.ttf", 17, 1.5), "card": ("Jersey20-Regular.ttf", 68), "slogan": ("Bangers-Regular.ttf", 18),
         "roar": ("Jersey20-Regular.ttf", 28, .8), "roaring": ("Jersey20-Regular.ttf", 34, .67),
         "slogan20":("Bangers-Regular.ttf", 20), "slogan22": ("Bangers-Regular.ttf", 22), "slogan34": ("Bangers-Regular.ttf", 34)}
AROUND = [(-1, 0), (1, 0), (0, -1), (0, 1)]
RING = AROUND + [(-1, -1), (-1, 1), (1, -1), (1, 1)]
SHADOW = [(1, 0), (0, 1), (1, 1)]


@functools.cache
def face(name):
    file, size = FACES[name][:2]
    return ImageFont.truetype(str(FONTS / file), size, layout_engine=ImageFont.Layout.BASIC)


def mask(text, font="text", gap=0, slope=0):
    """Set of (x, y) of the ink, its box starting at 0,0; gap: extra pixels between letters; slope: each letter stands that
    many pixels lower for a pixel to the right (letters stay upright: sheared ones can't be read at this size)."""
    f = face(font)
    im = Image.new("1", (int(f.getlength(text)) + (abs(gap) + 2) * len(text) + 40, 260))
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    x = 8
    for c in text:
        y = 80 + round((x - 8) * slope)
        d.text((x, y), c, font=f, fill=1)
        if font == "text":
            d.point([(x + i, y + j) for i, j in vwf.HOLES.get(c, ())], fill=0)
        x += (vwf.glyph(c)[1] if font == "text" else round(f.getlength(c))) + gap
    x0, y0, x1, y1 = im.getbbox()
    tall = (*FACES[font], 1)[2]
    return {(x - x0, y) for x in range(x0, x1) for y in range(round((y1 - y0) * tall)) if im.getpixel((x, y0 + int(y / tall)))}


class Canvas:
    def __init__(self, data, tiles, cols, bpp=4):
        """data: a block (bytearray) the tiles are numbers in; tiles: row by row, None = no tile there."""
        self.data, self.tiles, self.cols, self.bpp = data, list(tiles), cols, bpp
        self.w, self.h = cols * 8, -(-len(self.tiles) // cols) * 8
        self.px = [[0] * self.w for _ in range(self.h)]
        for i, t in enumerate(self.tiles):
            for y in range(8 if t is not None else 0):
                planes = [data[t * 8 * bpp + p // 2 * 16 + y * 2 + p % 2] for p in range(bpp)]
                for x in range(8):
                    self.px[i // cols * 8 + y][i % cols * 8 + x] = sum((b >> 7 - x & 1) << p for p, b in enumerate(planes))

    def save(self):
        for i, t in enumerate(self.tiles):
            for y in range(8 if t is not None else 0):
                row = self.px[i // self.cols * 8 + y][i % self.cols * 8:][:8]
                for p in range(self.bpp):
                    self.data[t * 8 * self.bpp + p // 2 * 16 + y * 2 + p % 2] = sum((v >> p & 1) << 7 - x for x, v in enumerate(row))

    def tile(self, i):
        x, y = i % self.cols * 8, i // self.cols * 8
        return tuple(p for r in self.px[y:y + 8] for p in r[x:x + 8])

    def put(self, i, look):
        x, y = i % self.cols * 8, i // self.cols * 8
        for r in range(8):
            self.px[y + r][x:x + 8] = look[r * 8:r * 8 + 8]

    def spots(self, rect):
        x0, y0, x1, y1 = rect or (0, 0, self.w, self.h)
        return [(x, y) for y in range(max(0, y0), min(self.h, y1)) for x in range(max(0, x0), min(self.w, x1))]

    def fill(self, rect, colour, on=None):
        """Paint a rect; on: only over these colours."""
        for x, y in self.spots(rect):
            if on is None or self.px[y][x] in on:
                self.px[y][x] = colour

    def shape(self, corners, colour, on=None):
        """Paint a polygon."""
        im = Image.new("1", (self.w, self.h))
        ImageDraw.Draw(im).polygon(corners, fill=1)
        for x, y in self.spots(None):
            if im.getpixel((x, y)) and (on is None or self.px[y][x] in on):
                self.px[y][x] = colour

    def heal(self, rect, ink, way="any", rim=()):
        """Take the ink colours out of a rect: each such pixel gets the nearest other colour, looking along rows ("h"),
        columns ("v") or both. rim: colours that go too where they touch the ink (soft edges)."""
        dirs = {"h": AROUND[:2], "v": AROUND[2:], "any": AROUND}[way]
        holes = {(x, y) for x, y in self.spots(rect) if self.px[y][x] in ink}
        holes |= {(x, y) for x, y in self.spots(rect) if self.px[y][x] in rim and any((x + i, y + j) in holes for i, j in RING)}
        while holes:
            new = {}
            for x, y in holes:
                for i, j in dirs:
                    a, b = x + i, y + j
                    if (a, b) not in holes and 0 <= a < self.w and 0 <= b < self.h and self.px[b][a] not in ink:
                        new[x, y] = self.px[b][a]
                        break
            if not new:  # a row of ink from edge to edge: look up and down too
                if len(dirs) == 4:
                    raise ValueError(f"nothing but ink in {rect}")
                dirs = AROUND
                continue
            for (x, y), c in new.items():
                self.px[y][x] = c
            holes -= new.keys()

    def text(self, x, y, text, colour, font="text", edge=None, around=RING, on=None, slope=0, align="l", gap=0):
        """Letters with the ink box's top left at x,y (align c / r: x is its middle / right end). edge: outline colour,
        around: where it goes; on: draw over these colours only; slope, gap: see mask()."""
        m = mask(text, font, gap, slope)
        w = max(a for a, _ in m) + 1
        x -= {"l": 0, "c": w // 2, "r": w}[align]
        ink = {(x + a, y + b) for a, b in m}
        rim = {(a + i, b + j) for a, b in ink for i, j in around} - ink if edge is not None else set()
        for spots, c in ((rim, edge), (ink, colour)):
            for a, b in spots:
                if 0 <= a < self.w and 0 <= b < self.h and (on is None or self.px[b][a] in on):
                    self.px[b][a] = c
        return w


class Screens:
    """Whole screens drawn by 32-wide tile maps that share one block of tiles. The canvases show the maps, flips undone, so
    coordinates are the screen's. save() keeps every cell that wasn't touched; a touched one gets a tile that looks like
    it, or one of the tiles that only touched cells used."""

    def __init__(self, data, base=0, bpp=4, spare=()):
        """base: the tile number the maps use for the block's first tile; spare: more tiles nothing else shows."""
        self.data, self.base, self.bpp, self.spare, self.all = data, base, bpp, spare, []

    def canvas(self, cells, off=0, rows=28, plain=False):
        """cells: the bytes that hold the map, off: where it starts there; plain: tiles 00-FF only, never mirrored."""
        words = [cells[off + i] | cells[off + i + 1] << 8 for i in range(0, rows * 64, 2)]
        room = len(self.data) // (8 * self.bpp)
        c = Canvas(self.data, [t if 0 <= (t := (w & 0x3FF) - self.base) < room else None for w in words], 32, self.bpp)
        c.cells, c.off, c.words, c.plain = cells, off, words, plain
        for i, w in enumerate(words):
            c.put(i, turn(c.tile(i), w >> 14))
        c.old = [c.tile(i) for i in range(len(words))]
        self.all.append(c)
        return c

    def save(self):
        touched = [(c, i) for c in self.all for i in range(len(c.words)) if c.tile(i) != c.old[i]]
        kept = {c.tiles[i]: turn(c.old[i], c.words[i] >> 14) for c in self.all for i in range(len(c.words))
                if c.tiles[i] is not None and c.tile(i) == c.old[i]}
        free = sorted(({c.tiles[i] for c, i in touched} | set(self.spare)) - kept.keys())
        have = {turn(p, f): t | f << 14 for t, p in kept.items() for f in (3, 2, 1, 0)}
        for c, i in touched:
            look = c.tile(i)
            if look not in have or c.plain and have[look] > 0xFF:
                if not free:
                    raise ValueError(f"{len({c.tile(i) for c, i in touched} - have.keys())} tiles short")
                t = free.pop(0)
                assert t < 0x100 or not c.plain
                one = Canvas(self.data, [t], 1, self.bpp)
                one.put(0, look)
                one.save()
                have |= {turn(look, f): t | f << 14 for f in (3, 2, 1, 0)}
            w = have[look] + self.base | c.words[i] & 0x3C00
            c.cells[c.off + i * 2:c.off + i * 2 + 2] = w.to_bytes(2, "little")
        self.left = len(free)


def turn(tile, flips):
    """64 pixels, mirrored left-right (1), up-down (2) or both (3)."""
    rows = [tile[i:i + 8] for i in range(0, 64, 8)][::-1 if flips & 2 else 1]
    return tuple(p for r in rows for p in (r[::-1] if flips & 1 else r))


def story_picture(data, n):
    return Canvas(data, range(n * 96, n * 96 + 96), 12)


def redraw(rom, blocks=None, out=None):
    """{file offset: unpacked block} of every block with English art; blocks: those the build has edited already; out: the
    ROM being built, for maps and labels that aren't packed."""
    import gfx_screens
    import gfx_story
    blocks = {} if blocks is None else blocks
    out = bytearray(rom) + b"\xFF" * len(rom) if out is None else out

    def block(o):
        if o not in blocks:
            blocks[o] = bytearray(lz.unpack(rom, o)[0])
        return blocks[o]

    for (o, n), draw in gfx_story.PICTURES.items():
        c = story_picture(block(o), n)
        draw(c)
        c.save()
    for draw in gfx_screens.SCREENS:
        draw(block, out)
    return blocks


if __name__ == "__main__":
    import jptext
    import pics
    rom = jptext.ROM.read_bytes()
    new, names = redraw(rom), sys.argv[2:]
    import gfx_story
    names = [(int(n.split("#")[0], 16), int(n.split("#")[1])) for n in names] or list(gfx_story.PICTURES)
    sheet = Image.new("L", (4 * 200, -(-len(names) // 4) * 72))
    for i, (o, n) in enumerate(names):
        for k, d in enumerate((lz.unpack(rom, o)[0], new[o])):
            sheet.paste(pics.picture(d, n * pics.SIZE), (i % 4 * 200 + k * 98, i // 4 * 72))
    sheet.resize((sheet.width * 2, sheet.height * 2), 0).save(sys.argv[1])
