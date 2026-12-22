"""bgmap.py: draw a tilemap block (32 columns of 16-bit cells) with the tiles of another block, greyscale.

    python -X utf8 tools/bgmap.py MAP.bin TILES.bin OUT.png [--bpp 2] [--sub 0] [--at 0] [--rows N] [--zoom 1]

--sub: tile number that sits at offset 0 of TILES.bin (blocks load at different VRAM offsets).
"""
import argparse

from PIL import Image, ImageOps

from blit import tile

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("map"), ap.add_argument("tiles"), ap.add_argument("out")
num = lambda s: int(s, 16)
ap.add_argument("--bpp", type=int, default=2), ap.add_argument("--sub", type=num, default=0)
ap.add_argument("--at", type=num, default=0), ap.add_argument("--rows", type=int), ap.add_argument("--zoom", type=int, default=1)
a = ap.parse_args()
m, t = open(a.map, "rb").read()[a.at:], open(a.tiles, "rb").read()
rows = min(a.rows or 9999, len(m) // 64)
im = Image.new("L", (256, rows * 8))
for i in range(rows * 32):
    c = m[i * 2] | m[i * 2 + 1] << 8
    n = (c & 0x3FF) - a.sub
    if n < 0:
        continue
    g = tile(t, 0, n, a.bpp)
    g = ImageOps.mirror(g) if c & 0x4000 else g
    im.paste(ImageOps.flip(g) if c & 0x8000 else g, (i % 32 * 8, i // 32 * 8))
im.resize((im.width * a.zoom, im.height * a.zoom), 0).save(a.out)
print(im.size)
