"""bank93.py: every string, label and pointer table of the text as one relocatable model (formats: docs/re/text.md).

read(rom) -> {CPU address: list of target addresses (a pointer table) or bytes (one text line, one label record)}
write(rom, objs) lays the objects out again and points the tables at where their targets landed. Tables stay put
(code names them); chunks behind each other move up or down, and must still end before the next table or unknown byte.
"""
import blit
import jptext
from jptext import off, u16

# label table: entries (docs/re/text.md)
LABELS = {0x93B8AA: 10, 0x93B9EA: 10, 0x93B9FE: 10, 0x93BA80: 25, 0x93BC42: 14, 0x93BD5C: 1, 0x93DDFB: 2, 0x93DE43: 3,
          0x93DE89: 16, 0x93DF09: 10, 0x93E37C: 11, 0x93E400: 2, 0x93E420: 223, 0x93F142: 9, 0x93F23E: 10, 0x93F270: 7,
          0x93F2B7: 6, 0x93F4BF: 1, 0x93F8F2: 4, 0x93F976: 10, 0x93FA02: 11, 0x93FAB1: 2, 0x93FAFF: 5}
SPARE = 0x93D667, 0x93DF7F, 0x93DF95, 0x93DFB0, 0x93DFC7  # a line end too many after a string


def read(rom):
    objs = {jptext.STORY_LIST: [0x930000 | u16(rom, jptext.STORY_LIST + i * 2) for i in range(27)]}
    objs |= {0x930000 | a: ps for a, ps in jptext.story_tables(rom).items()}
    for tab, n, *_ in jptext.GROUPS.values():
        if not isinstance(tab, list):
            objs[tab] = [0x930000 | u16(rom, tab + i * 2) for i in range(n)]
    for _, _, a, rows in jptext.strings(rom):
        # by line: the trial's pages overlap by half
        for line in jptext.decode(rom, a, rows)[0].splitlines(keepends=True):
            objs[a] = jptext.encode(line)
            a += len(objs[a])
    objs |= dict.fromkeys(SPARE, b"\xFF")
    for tab, n in LABELS.items():
        objs[tab] = [0x930000 | p for p in blit.table(rom, tab, n)]
        for a in objs[tab]:
            w, h, tiles = blit.record(rom, 0x930000, a & 0xFFFF)
            objs[a] = bytes([h, w]) + tiles
    return objs


def size(obj):
    return len(obj) * (2 if isinstance(obj, list) else 1)


def write(rom, objs, original):
    """Lay out objs (an edited copy of original) in rom, a bytearray."""
    pos, end, old_end = {}, 0, 0
    for a in sorted(objs):
        fixed = isinstance(objs[a], list) or a != old_end
        if fixed and end > a:
            raise ValueError(f"text before {a:06X} is {end - a} bytes too long")
        pos[a] = a if fixed else end
        end, old_end = pos[a] + size(objs[a]), a + size(original[a])
    if end > 0x940000:
        raise ValueError("text runs out of bank $93")
    for a, obj in objs.items():
        data = b"".join((pos[t] & 0xFFFF).to_bytes(2, "little") for t in obj) if isinstance(obj, list) else obj
        rom[off(pos[a]):off(pos[a]) + len(data)] = data
