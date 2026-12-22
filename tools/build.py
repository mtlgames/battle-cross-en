"""build.py: rom/battle-cross.sfc + this repo -> build/battle-cross_en.sfc.

    python -X utf8 tools/build.py            # the English ROM; an entry without English shows its marker
    python -X utf8 tools/build.py --marker   # build/battle-cross_marker.sfc: "[id] ..." in every string, filled to the box
    python -X utf8 tools/build.py --text "story00_00=Any text<n>second line"     # the marker ROM with this text in it

build() only takes text and blocks apart and writes them back: with the Japanese script it gives the original ROM.
english() puts the pages of tools/vwf.py in the added 1 MB, the label letters in the font block, and asm/text.asm on top.
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

import bank93
import bps
import check_rom
import extract
import gfx
import jptext
import lz
import vwf
from jptext import off

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom/battle-cross.sfc"
OUT = ROOT / "build/battle-cross_en.sfc"
FONT = 0x2D  # LZ block: 768 tiles, kana in 000-1BF
KANA_TILES, PAGE_TILE = 0x1C0, 0xCE  # asm/text.asm: the page buffer is CE-1BF, label letters go below it
ART = 0x1FA000  # file offset where graphics blocks that outgrew their place go: behind the text of the marker ROM (ends 1F9CFF)
CODES, TILES = 0xA18000, 0xA28000 # string codes (one bank, asm/text.asm: !CODE_BANK), page tiles
POINTERS = {0x92E8D9: "pad_00", 0x9290D9: "menu_04"}  # strings the code names itself (LDA #address)
OUTLINED = "story", "grandprix"  # boxes on the story stage: its audience shows between the letters, so they get a black edge
STAGE_PALETTES = 0x3AE09  # colour 1 of the stage's text palettes 0-4 (the original's smoothing), 8 bytes apart
FOX = "The quick brown fox jumps over the lazy dog, 0123456789 times! " * 3


def build(rom: bytes, script: dict) -> bytes:
    """Same size, same places, same letters as the original."""
    out = bytearray(rom)
    edited = extract.put_tiles(rom, out, script)
    objs = bank93.read(out)  # after the labels are in: write moves them with the strings
    bank93.write(out, extract.put_strings(rom, objs, script), objs)
    for o, data in lz.repack(rom):
        put_block(out, o, lz.pack(edited[o]) if o in edited else data, len(data))
    return bytes(out)


def put_block(out, o, data, room):
    if len(data) > room:
        raise ValueError(f"block {o:05X} is {len(data) - room} bytes too long")
    out[o:o + len(data)] = data


def marker(font, name, px):
    """[id] and filler, one text line per width in px, each ending in a | at the box's right edge."""
    lines = []
    for i, w in enumerate(px):
        if not w:
            lines.append("")
            continue
        text = f"{i + 1}: " if any(lines) else f"[{name}] "
        for c in FOX[i * 9:]:
            if vwf.width(font, text + c + "|") > w:
                break
            text += c
        lines.append(text + "|")
    return vwf.NL.join(lines) + vwf.NL


def label_marker(name, cells):
    return (name + " quick brown fox jumps over it")[:cells - 1] + "]" if cells > len(name) else name[1 - cells:] + "]"


def put_labels(rom, out, font, script):
    """Labels and map lines, a letter a cell; returns {file offset: unpacked block}."""
    letters, data = {(bytes(8), bytes(8)): (0, 0)}, extract.blocks(rom)
    half = {bytes(16): 0}

    def tile(bits):
        if bits not in half:
            t = half[bits] = len(half)
            if t >= PAGE_TILE:
                raise ValueError("too many different letters in the labels")
            font[t * 16:t * 16 + 16] = bits
        return half[bits]

    for _, name, block, top, bottom, size in extract.tile_lines(rom, data):
        buf = out if block is None else data[block]
        text = script.get(name) or label_marker(name, len(top))
        cells = []
        for t in vwf.tokens(text):
            if t in vwf.SYMBOLS:
                cells += zip(*vwf.SYMBOLS[t])
            else:
                if t not in letters:
                    letters[t] = tuple(map(tile, vwf.cell(t)))
                cells.append(letters[t])
        if len(cells) > len(top):
            raise ValueError(f"{name}: {len(cells)} cells, the box has {len(top)}")
        cells += [(0, 0)] * (len(top) - len(cells))
        if size == 2:  # a letter takes the colour of the nearest Japanese one: blank cells have none
            ink = {i: buf[o + 1] & 0xFC for i, o in enumerate(top) if buf[o] or buf[o + 1] & 3}
            colour = [ink[min(ink, key=lambda i: abs(i - x))] for x in range(len(top))]
            if name != "party_00":  # a word has one colour, its last letter's; the party title is a rainbow
                for x in range(len(top) - 2, -1, -1):
                    if cells[x] != (0, 0) and cells[x + 1] != (0, 0):
                        colour[x] = colour[x + 1]
        for at, new in zip((top, bottom), zip(*cells)):
            for x, (o, t) in enumerate(zip(at, new)):
                if size == 1 and t > 0xFF:
                    raise ValueError(f"{name}: a label can only use the font's first 256 tiles")
                buf[o] = t & 0xFF
                if size == 2:
                    buf[o + 1] = colour[x] | t >> 8
    return data


def put_pages(rom, out, game_font, script):
    """Draw every string, store codes and tiles, and point the tables at them."""
    boxes, code_at, tile_at, new = extract.boxes(), CODES, TILES, {}
    for g, name, a, rows, _ in extract.strings(rom):
        box = extract.box(g, name, rows)
        px = boxes[box]
        try:
            codes, tiles = vwf.page(game_font, script.get(name) or marker(game_font, name, px), px, box in OUTLINED)
        except ValueError as e:
            raise ValueError(f"{name}: {e}") from None
        if (tile_at & 0x7FFF) + len(tiles) > 0x8000:
            tile_at = (tile_at & 0xFF0000) + 0x18000
        data = tile_at.to_bytes(3, "little") + len(tiles).to_bytes(2, "little") + codes
        if (code_at & 0x7FFF) + len(data) > 0x8000 or off(tile_at & 0x7FFFFF) + len(tiles) > len(out):
            raise ValueError(f"{name}: no room left for text")
        out[off(code_at & 0x7FFFFF):off(code_at & 0x7FFFFF) + len(data)] = data
        out[off(tile_at & 0x7FFFFF):off(tile_at & 0x7FFFFF) + len(tiles)] = tiles
        new[a], new[name] = code_at & 0xFFFF, code_at & 0xFFFF
        code_at += len(data)
        tile_at += len(tiles)
        if tile_at & 0xFFFF == 0:
            tile_at += 0x8000
        # the Japanese is unreachable now
        old = off(a)
        out[old:old + jptext.decode(rom, a, rows)[1]] = b"\xFF" * jptext.decode(rom, a, rows)[1]
    slots = {tab + i * 2: a for tab, ps in jptext.story_tables(rom).items() for i, a in enumerate(ps)}
    slots = {0x930000 | s: a for s, a in slots.items()}
    for tab, n, *_ in jptext.GROUPS.values():
        if not isinstance(tab, list):
            slots |= {tab + i * 2: 0x930000 | jptext.u16(rom, tab + i * 2) for i in range(n)}
    slots |= {s: 0x930000 | jptext.u16(rom, s) for s in POINTERS}
    for s, name in POINTERS.items():
        assert new[slots[s]] == new[name], f"{s:06X} does not name {name}"
    for s, a in slots.items():
        out[off(s):off(s) + 2] = new[a].to_bytes(2, "little")
    return {name: CODES & 0xFF0000 | a for name, a in new.items() if isinstance(name, str)}


def tile_addresses(rom, built):
    """{id: address the game reads a label or map line from}; a packed map: where its block starts."""
    loaded = {off(old & 0x7FFFFF): new for (_, _, old), (_, _, new) in zip(lz.blocks(rom), lz.blocks(built))}
    cpu = lambda o: 0x808000 | o // 0x8000 << 16 | o % 0x8000
    return {name: cpu(top[0]) if block is None else loaded[block] | 0x800000
            for _, name, block, top, *_ in extract.tile_lines(rom, extract.blocks(rom))}


def english(rom: bytes, script: dict, where: dict | None = None) -> bytes:
    """script: {id: English}; an id without any shows its marker. where: gets {id: address} for textcover.py."""
    out = bytearray(rom) + b"\xFF" * len(rom)
    out[0x7FD7] += 1  # header: 2 MB
    at = next(off(src & 0x7FFFFF) for i, _, src in lz.blocks(rom) if i == FONT)
    game, end = lz.unpack(rom, at)
    font = bytearray(game)
    font[:KANA_TILES * 16] = bytes(KANA_TILES * 16)
    blocks = put_labels(rom, out, font, script) | {at: font}
    pages = put_pages(rom, out, game, script)
    for o in range(STAGE_PALETTES, STAGE_PALETTES + 5 * 8, 8):
        out[o:o + 2] = b"\0\0"
    put_blocks(rom, out, gfx.redraw(rom, blocks, out))
    if where is not None:
        where |= pages | tile_addresses(rom, out)
    return bps.snes_checksum(assemble(bytes(out)))[0]


def put_blocks(rom, out, blocks):
    """Pack the edited blocks. One that got longer than its place goes to the added megabyte, and the loader follows."""
    slots, free = {}, ART
    for i, _, src in lz.blocks(rom):
        slots.setdefault(off(src & 0x7FFFFF), []).append(off(lz.TABLE) + i * 5 + 2)
    for o, data in sorted(blocks.items()):
        packed, room = lz.pack(bytes(data)), lz.unpack(rom, o)[1] - o
        if len(packed) <= room:
            out[o:o + len(packed)] = packed
            continue
        if o not in slots:
            raise ValueError(f"block {o:05X} is {len(packed) - room} bytes too long and has no loader entry to move it")
        if set(out[free:free + len(packed)]) != {0xFF}:  # the pages of text end before it
            raise ValueError("no room left for art")
        out[free:free + len(packed)] = packed
        for slot in slots[o]:
            out[slot:slot + 3] = (0x800000 | free // 0x8000 << 16 | 0x8000 | free % 0x8000).to_bytes(3, "little")
        free += len(packed)


def assemble(rom: bytes) -> bytes:
    exe = next((p for p in (ROOT / "tools/asar").glob("asar*") if p.suffix in ("", ".exe")), "asar")
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d) / "rom.sfc"
        tmp.write_bytes(rom)
        run = subprocess.run([str(exe), "--fix-checksum=off", str(ROOT / "asm/text.asm"), str(tmp)], capture_output=True, text=True)
        if run.returncode:
            raise SystemExit(f"asar: {run.stdout}{run.stderr}")
        return tmp.read_bytes()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--marker", action="store_true")
    ap.add_argument("--text", action="append", default=[], metavar="ID=TEXT", help="try a text in the marker ROM")
    args = ap.parse_args()
    check_rom.check()
    markers = args.marker or args.text
    path = OUT.with_name("battle-cross_marker.sfc") if markers else OUT
    path.unlink(missing_ok=True)  # a failed build must not leave a stale ROM
    path.parent.mkdir(exist_ok=True)
    where = {}
    path.write_bytes(english(ROM.read_bytes(), dict(t.split("=", 1) for t in args.text) if markers else extract.english(), where))
    if not markers:
        rows = "".join(f"{name}\t{a:X}\n" for name, a in where.items())
        path.with_name("strings.tsv").write_text(rows, encoding="utf-8", newline="\n")  # warp.lua logs the ones a scene reads
        rows = "id\tgroup\tjp\ten\n" + "".join("\t".join((e["id"], e["box"], e["jp"], e["en"])) + "\n" for e in extract.entries())
        path.with_name("text.tsv").write_text(rows, encoding="utf-8", newline="\n")  # qa_gate.py: which scenes a text change touches
    print(f"built {path.relative_to(ROOT).as_posix()}")
