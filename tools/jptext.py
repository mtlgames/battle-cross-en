"""jptext.py: the game's one-byte text codes, and every dialogue string (format: docs/re/text.md).

    python -X utf8 tools/jptext.py [GROUP ..]     # group, index, CPU address, length, text; line ends as /
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom/battle-cross.sfc"

HIRA = "あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんゃゅょっぁぃぅぇぉ"
HDAK = "がぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽ"
KATA = "アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンャュョッァィゥェォ"
KDAK = "ガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポ"
SYMS = "！？"  # C4, C5
CODES = {i: c for i, c in enumerate(HIRA + HDAK + KATA + KDAK + "1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ" + SYMS)}
# C6 is a sweat drop, CA a grinning face, CE a thin blank; D0 is the space
CODES |= {0xC6: "<sweat>", 0xC7: "「", 0xC8: "」", 0xC9: "～", 0xCA: "<grin>", 0xCB: "♥", 0xCC: "~", 0xCD: "-",
          0xCE: "<thin>", 0xCF: "＆", 0xD0: "　", 0xD1: "、", 0xD2: "。", 0xD3: "ー", 0xD4: "・", 0xD5: "（", 0xD6: "）"}
# speaker names: one code draws the whole coloured name
CODES |= {0xD7: "<はやと>", 0xD8: "<おやぢ>", 0xD9: "<えりか>", 0xDA: "<つよし>", 0xDB: "<あなうんさぁ>",
          0xDC: "<うさぎまん>", 0xDD: "<テレビ>", 0xDE: "<ちらし>"}
# FB/FA: draw at once / letter by letter; FC/FE/FD: 1, 4 or 15 frames per letter
CODES |= {0xFA: "<typed>", 0xFB: "<instant>", 0xFC: "<speed1>", 0xFD: "<speed15>", 0xFE: "<speed4>", 0xFF: "\n"}

STORY_LIST = 0x92BF74  # 27 pointers to per-chapter string tables, indexed by $1C2F
# group: (pointer table or None, count, columns, line ends that finish a string); a None table lists its strings
GROUPS = {
    "menu": (0x93B8A0, 5, 15, 3),       # main-menu help; entry 4 is the greeting
    "grandprix": (0x93C07A, 9, 16, 4),  # passcode, character select, pad error
    "trial": (0x93DFDF, 21, 32, 2),     # trial tutorial, 2 lines a page; 0 and 16-19 are 4-line score comments
    "race": (0x93E1DA, 13, 32, 4),      # race announcements
    "pad": ([0x93DF59], 1, 20, 3),
}


def off(addr):
    """LoROM CPU address -> file offset"""
    return (addr & 0x7F0000) >> 1 | addr & 0x7FFF


def u16(rom, addr):
    return rom[off(addr)] | rom[off(addr) + 1] << 8


def decode(rom, addr, rows):
    """Text at CPU addr until `rows` line ends; returns (text, byte length)."""
    out, o, n = [], off(addr), 0
    while n < rows:
        b = rom[o]
        out.append(CODES.get(b, f"[{b:02X}]"))
        n += b == 0xFF
        o += 1
    return "".join(out), o - off(addr)


BYTES = {c: i for i, c in CODES.items()}


def encode(text):
    """Inverse of decode; KeyError on a letter the game has no code for."""
    return bytes(int(t[1:3], 16) if t[0] == "[" else BYTES[t]
                 for t in re.findall(r"\[[0-9A-F]{2}\]|<[^>]+>|.", text, re.S))


def story_tables(rom):
    """{table address: [string address, ..]}; a table ends where the next one, or the first string, starts."""
    heads = sorted({u16(rom, STORY_LIST + i * 2) for i in range(27)})
    ends = heads[1:] + [u16(rom, 0x930000 | heads[0])]
    return {a: [0x930000 | u16(rom, 0x930000 | a + i) for i in range(0, e - a, 2)] for a, e in zip(heads, ends)}


def strings(rom):
    """Yields (group, index, address, rows) for every reference; one string can have several."""
    for g, (tab, n, _, rows) in GROUPS.items():
        for i in range(n):
            a = tab[i] if isinstance(tab, list) else 0x930000 | u16(rom, tab + i * 2)
            yield g, i, a, 4 if g == "trial" and i in (0, 16, 17, 18, 19) else rows
    for k, (_, ps) in enumerate(story_tables(rom).items()):
        for i, a in enumerate(ps):
            yield f"story{k:02}", i, a, 4


if __name__ == "__main__":
    data = ROM.read_bytes()
    for g, i, a, rows in strings(data):
        if not sys.argv[1:] or g in sys.argv[1:]:
            t, n = decode(data, a, rows)
            print(f"{g}\t{i}\t{a:06X}\t{n:02X}\t{t.replace(chr(10), '/')}")
