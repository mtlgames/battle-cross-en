"""lz.py: the game's graphics decompressor ($80:9DB9), ported 1:1, and a dump of its block table ($93:FB41).

    python -X utf8 tools/lz.py [--out work/blocks]    # unpack every block, print the table

Block: +0 u16 offset (from +0) of the literal bytes, +2 u16 offset (from +2) of the match bits, +4 tag bytes.
Tag bit 1 = one literal; 0 = a match, length then distance read from 16-bit LE words, high bit first.
"""
import argparse
from pathlib import Path

from jptext import ROM, ROOT, off

TABLE = 0x93FB41  # 5 bytes each: u16 WRAM address, u24 source


class Corrupt(Exception):
    pass


def unpack(rom, src):
    """src: ROM file offset. Returns (data, end offset of the block)."""
    u16 = lambda o: rom[o] | rom[o + 1] << 8
    lit0 = lit = src + u16(src)
    bits, tag = src + 2 + u16(src + 2), src + 4
    tab = lambda a: rom[a & 0x7FFF]
    pos, out, mask, cur = 0, bytearray(), 0, 0

    def window():
        w = 0
        for k in range(2):
            w = w << 16 | u16(bits + (pos >> 4) * 2 + k * 2)
        return w >> (16 - (pos & 15)) & 0xFFFF

    while True:
        if not mask:
            if tag >= lit0 or lit > bits:
                raise Corrupt("stream overrun")
            mask, cur, tag = 0x80, rom[tag], tag + 1
        t, mask = cur & mask, mask >> 1
        if t:
            out.append(rom[lit])
            lit += 1
            continue
        w = window()
        if w & 0x8000:
            n = 1
        else:
            y = w >> 9
            if y == 0:
                n = w >> 2 | 0x80
                if n == 0xFF:
                    pos += tab(0xA023)
                    break
            elif y < 8:
                n = (w >> 1) >> {4: 2, 8: 4, 12: 6}[tab(0xA062 + y)]
            else:
                n = tab(0x9FE3 + y)
            pos += tab(0xA023 + y)
        w = window()
        v = w << 1 & 0xFFFF
        if v < 0x6000:
            y = v >> 7 & 0xFF
            d, used = tab(0xA06A + y), tab(0xA12A + (y >> 4))
        else:
            y = v >> 13
            d = (w & 0xFFF | 0x1000) >> tab(0xA133 + y) // 2
            used = tab(0xA138 + y)
        pos += used
        s = len(out) - d - 1
        if s < 0 or len(out) > 0x10000:
            raise Corrupt(f"distance {d + 1} at {len(out)}")
        for k in range(n + 1):
            out.append(out[s + k])
    # the three streams lie back to back (tags padded to even in places): a false hit never meets both joins
    if not (0 <= lit0 - tag <= 1 and 0 <= bits - lit <= 1):
        raise Corrupt("streams do not meet")
    return bytes(out), bits + (pos + 15 >> 4) * 2


def scan(rom, lo=0, hi=None):
    """Every block in the ROM, found by structure: [(offset, end, size)]. Skips whole blocks once found."""
    o, hi, found = lo, hi or len(rom) - 8, []
    while o < hi:
        lit, bits = rom[o] | rom[o + 1] << 8, (rom[o + 2] | rom[o + 3] << 8) + 2
        if 4 < lit < bits:
            try:
                data, end = unpack(rom, o)
                if len(data) >= 0x40:
                    found.append((o, end, len(data)))
                    o = end
                    continue
            except (Corrupt, IndexError):
                pass
        o += 1
    return found


def blocks(rom):
    for i in range(0x43):
        o = off(TABLE) + i * 5
        if rom[o + 4]:  # a few entries are empty
            yield i, rom[o] | rom[o + 1] << 8, rom[o + 4] << 16 | rom[o + 3] << 8 | rom[o + 2]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="work/blocks")
    ap.add_argument("--scan", nargs="*", metavar="HEX", help="find blocks by structure in [LO HI) instead")
    a = ap.parse_args()
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    rom = ROM.read_bytes()
    if a.scan is not None:
        for o, end, n in scan(rom, *(int(x, 16) for x in a.scan)):
            (out / f"{o:06x}.bin").write_bytes(unpack(rom, o)[0])
            print(f"{o:06x} {end - o:5x} -> {n:5x} end {end:06x}")
        raise SystemExit
    for i, dest, src in blocks(rom):
        try:
            data, end = unpack(rom, off(src & 0x7FFFFF))
        except (Corrupt, IndexError, KeyError) as e:
            print(f"{i:02x} {src:06x} FAIL {e!r}")
            continue
        Path(out / f"{i:02x}.bin").write_bytes(data)
        print(f"{i:02x} {src:06x} ->{dest:04x} {end - off(src & 0x7FFFFF):5x} -> {len(data):5x} end {end:06x}")
