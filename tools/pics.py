"""pics.py: the story pictures, 12x8 tiles each (0xC00 bytes, 4bpp), side by side with their block and index.

    python -X utf8 tools/pics.py OUT.png [BLOCK_OFFSET_HEX ..]     # default: the four story blocks
"""
import sys

from PIL import Image, ImageDraw

from jptext import ROM
from lz import unpack

BLOCKS = [0x0B51F5, 0x0BA525, 0x0BDAB0, 0x0C07BB]
SIZE = 12 * 8 * 32


def picture(d, o=0, cols=12, rows=8):
    im = Image.new("L", (cols * 8, rows * 8))
    px = im.load()
    for t in range(cols * rows):
        for y in range(8):
            p = [d[o + t * 32 + k] for k in (y * 2, y * 2 + 1, 16 + y * 2, 17 + y * 2)]
            for x in range(8):
                px[t % cols * 8 + x, t // cols * 8 + y] = 17 * sum((b >> 7 - x & 1) << i for i, b in enumerate(p))
    return im


if __name__ == "__main__":
    rom, cells = ROM.read_bytes(), []
    for b in [int(x, 16) for x in sys.argv[2:]] or BLOCKS:
        d = unpack(rom, b)[0]
        cells += [(f"{b:06x}#{i}", picture(d, i * SIZE)) for i in range(len(d) // SIZE) if any(d[i * SIZE:(i + 1) * SIZE])]
    o = Image.new("RGB", (5 * 200, -(-len(cells) // 5) * 144), (70, 0, 70))
    dr = ImageDraw.Draw(o)
    for i, (n, im) in enumerate(cells):
        x, y = i % 5 * 200, i // 5 * 144
        dr.text((x + 2, y), n, fill="yellow")
        o.paste(im.resize((192, 128), 0), (x, y + 12))
    o.save(sys.argv[1])
    print(len(cells), "pictures", o.size)
