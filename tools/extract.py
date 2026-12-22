"""extract.py: the game's Japanese text <-> script/*.json (formats and file layout: docs/re/text.md).

    python -X utf8 tools/extract.py      # (re)write script/ from the dump; English already there is kept

build.py puts script/ back into the ROM through put_strings (one-byte text codes) and put_tiles (font tile numbers).
"""
import json
from pathlib import Path

import bank93
import blit
import jptext
import lz
import tiletext
from jptext import off

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "script"
NL = "<n>"  # a line end ($FF)

LABELS = {"course": 0x93B8AA, "yesno": 0x93E400, "trial_menu": 0x93FAB1}  # label tables in Japanese font tiles
# tilemaps: (file offset, packed, first row of each text line)
MAPS = {"course_card": (0x3CE47, False, [6]), "party": (0xE4057, False, [2, 5, 8, 11, 14, 17]),
        "party_prompt": (0xE8963, False, [0, 2, 4, 6, 8]), "no_pad": (0xEF9ED, True, [3, 7, 10, 13, 16, 19, 23])}


def box(group, name, rows):
    """The kind of window a string is drawn in: a row of docs/boxes.tsv."""
    if name == "menu_04":
        return "greeting"
    return "story" if group.startswith("story") else "trial_score" if (group, rows) == ("trial", 4) else group


def boxes():
    """{box: [width in px of each row the game draws]} of the string boxes in docs/boxes.tsv; 0 = keep the row empty."""
    rows = [r.split("\t") for r in (ROOT / "docs/boxes.tsv").read_text(encoding="utf-8").splitlines() if r[:1] not in ("", "#")]
    return {r[0]: [int(w) for w in r[5].split(",")] for r in rows if r[1] == "px"}


def strings(rom):
    """[(group, id, address, rows, ids of later references)], one per string: tables share some."""
    out = {}
    for g, i, a, rows in jptext.strings(rom):
        out.setdefault(a, (g, f"{g}_{i:02}", a, rows, []))[4].append(f"{g}_{i:02}")
    return [(g, name, a, rows, refs[1:]) for g, name, a, rows, refs in out.values()]


def tile_lines(rom, data):
    """Yields (group, id, buffer, offsets of the top cells, of the bottom cells, bytes a cell); data: unpacked blocks."""
    for g, tab in LABELS.items():
        for i, p in enumerate(blit.table(rom, tab, bank93.LABELS[tab])):
            w, _, _ = blit.record(rom, 0x930000, p)
            o = off(0x930000 | p) + 2
            yield g, f"{g}_{i:02}", None, range(o, o + w), range(o + w, o + 2 * w), 1
    for g, (at, packed, rows) in MAPS.items():
        for i, row in enumerate(rows):
            o = row * 64 + (0 if packed else at)
            yield g, f"{g}_{i:02}", at if packed else None, range(o, o + 64, 2), range(o + 64, o + 128, 2), 2


def blocks(rom):
    return {at: bytearray(lz.unpack(rom, at)[0]) for at, packed, _ in MAPS.values() if packed}


def cells(buf, at, size):
    return [buf[o] | (buf[o + 1] & 3) << 8 if size == 2 else buf[o] for o in at]


def extract(rom):
    """{group: [entry]}"""
    out = {}
    for g, name, a, rows, also in strings(rom):
        text = jptext.decode(rom, a, rows)[0].replace("\n", NL)
        out.setdefault(g, []).append({"id": name, "box": box(g, name, rows), "jp": text, "en": ""}
                                     | ({"also": also} if also else {}))
    glyphs, data = tiletext.shapes(rom), blocks(rom)
    for g, name, block, top, bottom, size in tile_lines(rom, data):
        buf = rom if block is None else data[block]
        text = tiletext.read(glyphs, cells(buf, top, size), cells(buf, bottom, size))
        out.setdefault(g, []).append({"id": name, "box": g, "jp": text, "en": ""})
    return out


def entries():
    return [e for p in sorted(SCRIPT.glob("*.json")) for e in json.loads(p.read_text(encoding="utf-8"))]


def load(english=True):
    """{id: text to put in the ROM}, the English where there is some."""
    return {e["id"]: english and e["en"] or e["jp"] for e in entries()}


def english():
    """{id: English}, only the ids that have some."""
    return {e["id"]: e["en"] for e in entries() if e["en"]}


def put_strings(rom, objs, script):
    """objs (bank93.read) with the script's strings in it."""
    new = {}
    for _, name, a, rows, _ in strings(rom):
        lines = script[name].replace(NL, "\n").splitlines(keepends=True)
        if len(lines) != rows or not script[name].endswith(NL):
            raise ValueError(f"{name}: needs {rows} line ends")
        for line in lines:
            data = jptext.encode(line)
            if new.setdefault(a, data) != data:  # trial pages share lines
                raise ValueError(f"{name}: a line it shares with another string differs")
            a += len(objs[a])
    return objs | new


def put_tiles(rom, out, script):
    """Write the script's labels and maps to out, a bytearray; returns {file offset: unpacked block} to pack again."""
    glyphs, data = tiletext.shapes(rom), blocks(rom)
    for _, name, block, top, bottom, size in tile_lines(rom, data):
        buf = out if block is None else data[block]
        for at, new in zip((top, bottom), tiletext.write(glyphs, script[name])):
            if len(new) != len(at):
                raise ValueError(f"{name}: {len(new)} cells, needs {len(at)}")
            if size == 1 and max(new) > 0xFF:
                raise ValueError(f"{name}: a label can only use the font's first 256 tiles")
            for o, t in zip(at, new):
                buf[o] = t & 0xFF
                if size == 2:
                    buf[o + 1] = buf[o + 1] & 0xFC | t >> 8
    return data


if __name__ == "__main__":
    SCRIPT.mkdir(exist_ok=True)
    groups = extract(jptext.ROM.read_bytes())
    for g, entries in groups.items():
        path = SCRIPT / f"{g}.json"
        old = {e["id"]: e for e in json.loads(path.read_text(encoding="utf-8"))} if path.exists() else {}
        entries = [e | {k: v for k, v in old.get(e["id"], {}).items() if k not in ("id", "box", "jp", "also")} for e in entries]
        path.write_text(json.dumps(entries, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(sum(map(len, groups.values())), "strings in", len(groups), "files")
