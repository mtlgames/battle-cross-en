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
    # pos runs one bit behind the reader, and the original packer wrote 3 more bits after the end code
    return bytes(out), bits + (pos + 19) // 16 * 2


# distance - 1 below LIMIT: BITS wide, value + ADD
DIST = (4, 6, 0), (8, 7, 4), (32, 8, 16), (128, 9, 64), (256, 10, 256), (512, 11, 768), (1024, 12, 2048), \
    (2048, 13, 5120), (4096, 14, 12288)


def match(data, p):
    """The original packer's choice at p: (length, distance), length < 2 for a literal."""
    n, d, s = 0, 0, p - 1
    while n < 254 and p + n < len(data):  # longest, then nearest, up to 4095 back
        s = data.rfind(data[p:p + n + 1], max(0, p - 4095), s + n + 1)  # a longer match starts no nearer
        if s < 0:
            break
        n, d = n + 1, p - s
        while n < 254 and data[s + n:s + n + 1] == data[p + n:p + n + 1] != b"":
            n += 1
    if n == 254:  # it clamps a full-length match to 253, except a run of one byte, which goes to 255
        n = 253
        if d == 1:
            n = 254 + (data[p + 254:p + 255] == data[p:p + 1])
    return n, d


def pack(data):
    """Inverse of unpack; gives the original's bytes for every block in the ROM."""
    data, tags, lits, bits, p = bytes(data), [], bytearray(), [], 0
    while p < len(data):
        n, d = match(data, p)
        tags.append("1" if n < 2 else "0")
        if n < 2:
            lits.append(data[p])
            p += 1
            continue
        p += n
        n -= 1
        bits.append(f"{n:0{n.bit_length() * 2 - 1}b}" if n < 128 else f"{n - 128:014b}")
        size, add = next((size, add) for limit, size, add in DIST if d <= limit)
        bits.append(f"{d - 1 + add:0{size}b}")
    tags = "".join(tags) + "0"
    bits = "".join(bits) + f"{127:014b}" + "000"
    tags += "0" * (-len(tags) % 8)
    bits += "0" * (-len(bits) % 16)
    tags = bytes(int(tags[i:i + 8], 2) for i in range(0, len(tags), 8))
    words = b"".join(int(bits[i:i + 16], 2).to_bytes(2, "little") for i in range(0, len(bits), 16))
    lit = 4 + len(tags)
    head = lit.to_bytes(2, "little") + (lit + len(lits) - 2).to_bytes(2, "little")  # OverflowError: over 64 KB packed
    return head + tags + lits + words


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


INTRO = 0x20000  # file offset; loaded by $81:A5B3, not in the table


def repack(rom):
    """[(file offset, bytes)] of every block the game loads, unpacked and packed again."""
    at = {off(src & 0x7FFFFF) for _, _, src in blocks(rom)} | {INTRO}
    return [(o, pack(unpack(rom, o)[0])) for o in sorted(at)]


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
