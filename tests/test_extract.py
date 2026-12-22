"""Phase 4: script/ holds all the game's text, and putting it back gives the original bytes (docs/re/text.md)."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import bank93  # noqa: E402
import extract  # noqa: E402
import jptext  # noqa: E402
import lz  # noqa: E402
import tiletext  # noqa: E402

pytestmark = pytest.mark.skipif(not jptext.ROM.is_file(), reason="no dump")
KANA = re.compile("[ぁ-ヶ]")
# bank $93 from the first text table to the block table, where nothing is text
NOT_TEXT = {(0xBE60, 0xBF74): "story scripts", (0xBFAA, 0xC07A): "story scripts",
            (0xEBC1, 0xF142): "palettes, brightness steps", (0xF220, 0xF23E): "odds numbers",
            (0xF2E7, 0xF4BF): "betting screen positions, colours", (0xF54F, 0xF8F2): "palettes, movement curves",
            (0xF94E, 0xF976): "movement curves", (0xF9C6, 0xFA02): "digit labels",
            (0xFA39, 0xFAB1): "trial score columns", (0xFAF5, 0xFAFF): "part of the table before おしまい (guess)"}


@pytest.fixture(scope="module")
def rom():
    return jptext.ROM.read_bytes()


@pytest.fixture(scope="module")
def script():
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in extract.SCRIPT.glob("*.json")}


def test_script_is_the_dump(rom, script):
    got = extract.extract(rom)
    assert {g: [e["jp"] for e in es] for g, es in script.items()} == {g: [e["jp"] for e in es] for g, es in got.items()}
    ids = [e["id"] for es in script.values() for e in es]
    assert len(ids) == len(set(ids)) == 283
    refs = ids[:] + [i for es in script.values() for e in es for i in e.get("also", ())]
    assert {f"{g}_{i:02}" for g, i, _, _ in jptext.strings(rom)} <= set(refs), "every table entry has a string"


def test_strings_roundtrip(rom):
    for _, name, a, rows, _ in extract.strings(rom):
        text, n = jptext.decode(rom, a, rows)
        assert jptext.encode(text) == rom[jptext.off(a):jptext.off(a) + n], name


def test_script_alone_restores_the_text(rom):
    """Blank every tile line, then put the Japanese back from script/; the strings encode to the original lines."""
    jp, data, wiped = extract.load(english=False), extract.blocks(rom), bytearray(rom)
    lines = list(extract.tile_lines(rom, data))
    for _, _, block, top, bottom, size in lines:
        if block is None:
            for o in [*top, *bottom]:
                wiped[o] = 0
                if size == 2:
                    wiped[o + 1] &= 0xFC
    assert wiped != rom
    packed = extract.put_tiles(rom, wiped, jp)
    assert wiped == rom
    assert packed == data
    objs = bank93.read(rom)
    assert extract.put_strings(rom, objs, jp) == objs


def test_put_tiles_changes_what_the_script_changes(rom):
    jp = extract.load(english=False)
    out = bytearray(rom)
    packed = extract.put_tiles(rom, out, jp | {"yesno_00": jp["yesno_01"], "no_pad_00": jp["no_pad_01"]})
    new = extract.extract(bytes(out))
    assert new["yesno"][0]["jp"] == "あるよ"
    assert packed != extract.blocks(rom)
    with pytest.raises(ValueError, match="cells"):
        extract.put_tiles(rom, out, jp | {"yesno_00": "あ"})


def test_bank93_is_accounted_for(rom):
    seen = bytearray(0x10000)
    for a, obj in bank93.read(rom).items():
        a &= 0xFFFF
        seen[a:a + bank93.size(obj)] = b"\1" * bank93.size(obj)
    for lo, hi in NOT_TEXT:
        assert not any(seen[lo:hi]), f"{lo:04X} is text after all"
        seen[lo:hi] = b"\1" * (hi - lo)
    assert [f"{a:04X}" for a in range(0xB8A0, 0xFB27) if not seen[a]] == []


def tile_text(glyphs, d):
    """Yields (offset, kana) where a 32-column map draws four or more different kana that are no numbered picture."""
    pairs = {}
    for text, (top, bottom) in glyphs.items():
        if KANA.search(text):
            pairs.setdefault((top[0], top[1]), []).append((text, bottom[:2]))
    for odd in (0, 1):
        w = [(d[o] | d[o + 1] << 8) & 0x3FF for o in range(odd, len(d) - 1, 2)]
        run, last = [], -9
        for i, key in enumerate(zip(w, w[1:])):
            hit = next((t for t, b in pairs.get(key, ()) if w[i + 32:i + 34] == b), None)
            if hit:
                if i - last > 4:
                    run = []
                run.append((i, key[0], hit))
                last = i
                breaks = sum(b[1] - a[1] != b[0] - a[0] for a, b in zip(run, run[1:]))
                if len({h for _, _, h in run}) == 4 and breaks > 1:
                    yield odd + run[0][0] * 2, "".join(h for _, _, h in run)


def test_no_tile_text_outside_the_script(rom):
    glyphs, known = tiletext.shapes(rom), {}
    for _, _, block, top, *_ in extract.tile_lines(rom, extract.blocks(rom)):
        known.setdefault(block, set()).update(top)
    sheets = {None: rom} | {o: lz.unpack(rom, o)[0] for o in {jptext.off(s & 0x7FFFFF) for _, _, s in lz.blocks(rom)}}
    del sheets[0xEF00B], sheets[0xEFE14]  # drawn with other tiles: the credits' own font (graphics.md G61), a results table
    found = {(name, o): t for name, d in sheets.items() for o, t in tile_text(glyphs, d)}
    assert any(name is None for name, _ in found) and any(name == 0xEF9ED for name, _ in found), "the sweep finds text"
    assert {k: t for k, t in found.items() if k[1] not in known.get(k[0], ())} == {}


def test_no_label_outside_the_tables(rom):
    glyphs = tiletext.shapes(rom)
    seen = bytearray(len(rom))
    for a, obj in bank93.read(rom).items():
        o = jptext.off(a)
        seen[o:o + bank93.size(obj)] = b"\1" * bank93.size(obj)
    found, starts = [], {(top[0], bottom[0]) for top, bottom in glyphs.values()}
    for m in re.finditer(rb"(?=\x02[\x04-\x20])", rom[:-66]):
        o = m.start()
        w = rom[o + 1]
        for hi in range(0, 0x400, 0x100):
            top, bottom = ([t and t | hi for t in rom[o + 2 + r * w:o + 2 + r * w + w]] for r in (0, 1))
            if (top[0], bottom[0]) not in starts:
                continue
            text = tiletext.read(glyphs, top, bottom)
            if "[" not in text and len(KANA.findall(text)) > 1:
                found.append((o, text))
    assert (jptext.off(0x93E404), "ないよ") in found, "the sweep finds labels"
    assert [(hex(o), t) for o, t in found if not seen[o]] == []
