"""blit.py: render a table of `ROWS COLS tile..` label records (the game's $80:9930 blit) to one PNG.

    python -X utf8 tools/blit.py VRAM.bin OUT.png ADDR [--n COUNT] [--first I] [--tiles 8000] [--hi HEX] [--zoom 2]
    python -X utf8 tools/blit.py work/scan/0e0000.bin OUT.png 93F270 --bpp 4 --tiles 0       # tiles from a block

ADDR = CPU address of the 16-bit pointer table; --hi = the attribute byte ORed in (only its two tile-number bits are
used). Without --n the table ends where its lowest target starts. Each record is labelled with its index.
"""
import argparse

from PIL import Image, ImageDraw

from jptext import ROM, off


def table(rom, addr, n=None):
    out, lo = [], 0x10000
    while (addr & 0xFFFF) < lo if n is None else len(out) < n:
        p = rom[off(addr)] | rom[off(addr) + 1] << 8
        if p < 0x8000:
            break
        lo = min(lo, p) if p > (addr & 0xFFFF) else lo
        out.append(p)
        addr += 2
    return out


def record(rom, bank, p):
    o = off(bank | p)
    h, w = rom[o], rom[o + 1]
    return w, h, rom[o + 2:o + 2 + w * h]


def tile(vram, base, t, bpp=2):
    px, o = [], base + t * bpp * 8
    if o + bpp * 8 > len(vram):
        return Image.new("L", (8, 8), 120)
    for y in range(8):
        p = [vram[o + y * 2], vram[o + y * 2 + 1]] + ([vram[o + 16 + y * 2], vram[o + 17 + y * 2]] if bpp == 4 else [])
        px += [sum((b >> 7 - x & 1) << i for i, b in enumerate(p)) * (17 if bpp == 4 else 85) for x in range(8)]
    im = Image.new("L", (8, 8))
    im.putdata(px)
    return im


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vram"), ap.add_argument("out"), ap.add_argument("addr", type=lambda s: int(s, 16))
    ap.add_argument("--n", type=int), ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--tiles", type=lambda s: int(s, 16), default=0x8000)
    ap.add_argument("--hi", type=lambda s: int(s, 16), default=0)
    ap.add_argument("--zoom", type=int, default=2)
    ap.add_argument("--bpp", type=int, default=2)
    a = ap.parse_args()
    rom, vram = ROM.read_bytes(), open(a.vram, "rb").read()
    recs = [record(rom, a.addr & 0xFF0000, p) for p in table(rom, a.addr, a.n)]
    x = y = rowh = 0
    im = Image.new("RGB", (512, 4096), (0, 0, 90))
    d = ImageDraw.Draw(im)
    for i, (w, h, ts) in enumerate(recs):
        if i < a.first or w > 32 or h > 32:
            continue
        if x + 22 + w * 8 > 512:
            x, y, rowh = 0, y + rowh + 6, 0
        d.text((x, y), f"{i:x}", fill=(255, 200, 0))
        for k, t in enumerate(ts):
            im.paste(tile(vram, a.tiles, (a.hi & 3) << 8 | t, a.bpp), (x + 20 + k % w * 8, y + k // w * 8))
        x, rowh = x + 26 + w * 8, max(rowh, h * 8, 11)
    im = im.crop((0, 0, 512, y + rowh))
    im.resize((im.width * a.zoom, im.height * a.zoom), 0).save(a.out)
    print(len(recs), "records", a.out, im.size)
