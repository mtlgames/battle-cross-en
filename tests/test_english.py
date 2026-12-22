"""Phase 5: the English text engine's data (tools/vwf.py, build.english; docs/re/text.md "English engine")."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import blit  # noqa: E402
import build  # noqa: E402
import extract  # noqa: E402
import jptext  # noqa: E402
import lz  # noqa: E402
import vwf  # noqa: E402
from test_extract import tile_text  # noqa: E402

pytestmark = pytest.mark.skipif(not jptext.ROM.is_file(), reason="no dump")
off = lambda a: jptext.off(a & 0x7FFFFF)  # noqa: E731


@pytest.fixture(scope="module")
def rom():
    return jptext.ROM.read_bytes()


@pytest.fixture(scope="module")
def font(rom):
    return lz.unpack(rom, next(off(s) for i, _, s in lz.blocks(rom) if i == build.FONT))[0]


@pytest.fixture(scope="module")
def marker(rom):
    return build.english(rom, {})


def test_page_codes(font):
    codes, tiles = vwf.page(font, "Go!<speed15> <speed4>Now", [240, 240])
    assert codes.count(0xFF) == 2 and codes.endswith(b"\xFF\xFF")
    assert [c for c in codes if c < 0xA0] == list(range(len(tiles) // 32))
    pause = codes.index(0xFD)
    assert codes[pause:pause + 3] == b"\xFD\xFD\xFE", "a slow space is a wait of its own"


def test_names_pop_up_in_their_colour(font):
    codes, _ = vwf.page(font, "<erika><n>Hi", [240, 240])
    assert codes[:2] == b"\xF3\xFB"
    assert codes[codes.index(0xFF) - 2:codes.index(0xFF)] == b"\xFA\xF0"


def test_centre_and_limits(font):
    codes, _ = vwf.page(font, "<center>Hi", [240])
    assert 0xA0 + 12 <= codes[0] <= 0xA0 + 15
    with pytest.raises(ValueError, match="px wide"):
        vwf.page(font, "W" * 40, [240])
    with pytest.raises(ValueError, match="lines"):
        vwf.page(font, "a<n>b<n>c<n>", [240, 240])
    with pytest.raises(ValueError, match="unknown tag"):
        vwf.page(font, "<sped4>", [240])
    with pytest.raises(ValueError, match="no letter"):
        vwf.page(font, "あ", [240])


def test_full_page_leaves_tile_100_blank(font):
    codes, tiles = vwf.page(font, "<n>".join(["#" * 24] * 4), [240] * 4)
    assert len(tiles) == 121 * 32 and tiles[25 * 32:26 * 32] == bytes(32)
    assert 25 not in [c for c in codes if c < 0xA0] and max(c for c in codes if c < 0xA0) == 120
    assert build.PAGE_TILE + 2 * 25 == 0x100 and build.PAGE_TILE + 2 * 121 == build.KANA_TILES


def test_every_table_entry_names_a_page(rom, marker):
    """Walk the built ROM as the game does: table entry -> header -> codes with one line end per row the game asks for."""
    boxes, seen = extract.boxes(), set()
    for g, i, a, rows in jptext.strings(rom):
        slot = {"pad": 0x92E8D9}.get(g)
        if g in jptext.GROUPS and slot is None:
            slot = jptext.GROUPS[g][0] + i * 2
        elif slot is None:
            slot = 0x930000 | list(jptext.story_tables(rom))[int(g[5:])] + i * 2
        o = off(build.CODES & 0xFF0000 | jptext.u16(marker, slot))
        src, size = int.from_bytes(marker[o:o + 3], "little"), marker[o + 3] | marker[o + 4] << 8
        assert src >= build.TILES and (src & 0x7FFF) + size <= 0x8000 and 0 < size <= 121 * 32
        n, p, cells = 0, o + 5, []
        while n < len(boxes[extract.box(g, f"{g}_{i:02}", rows)]):
            n += marker[p] == 0xFF
            cells += [marker[p]] if marker[p] < 0xA0 else []
            p += 1
        assert p - o < 256 and max(cells) == size // 32 - 1, (g, i)
        seen.add(o)
    assert len(seen) == 250
    assert jptext.u16(marker, 0x9290D9) == jptext.u16(marker, 0x93B8A8), "the greeting's two pointers"


def test_menu_rows_match_the_code(rom):
    """The game asks for 4 rows on the menu help, 3 on the greeting; the original strings only have 3 line ends."""
    assert rom[off(0x9291F8):off(0x9291FB)] == b"\xA9\x04\x00" and rom[off(0x9290E4):off(0x9290E7)] == b"\xA9\x03\x00"
    assert len(extract.boxes()["menu"]) == 4 and len(extract.boxes()["greeting"]) == 3


@pytest.mark.parametrize("script", [{}, extract.english()], ids=["marker", "english"])
def test_no_japanese_letters_left(rom, script):
    built = build.english(rom, script)
    glyphs = extract.tiletext.shapes(rom)
    for block in [None, *{off(s) for _, _, s in lz.blocks(built)}]:  # tile maps, packed or not
        assert list(tile_text(glyphs, built if block is None else lz.unpack(built, block)[0])) == [], block
    at = next(off(s) for i, _, s in lz.blocks(built) if i == build.FONT)
    old, new = lz.unpack(rom, at)[0], lz.unpack(built, at)[0]
    assert new[0x1C0 * 16:] == old[0x1C0 * 16:], "digits, capitals, symbols stay"
    assert not any(new[build.PAGE_TILE * 16:0x1C0 * 16]), "the page buffer starts blank"
    kana = {old[t * 16:t * 16 + 16] for text, cells in glyphs.items() if "ぁ" <= text[0] <= "ヶ" for c in cells for t in c}
    left = [t for t in range(1, 0x1C0) if any(new[t * 16:t * 16 + 16]) and new[t * 16:t * 16 + 16] in kana]
    assert left == []
    gone = bytearray(built)
    for p in blit.table(built, 0x93FAFF, 5):  # THE END's labels live where strings were (tests/test_graphics.py)
        w, h, tiles = blit.record(built, 0x930000, p & 0xFFFF)
        o = off(0x930000 | p & 0xFFFF)
        gone[o:o + 2 + w * h] = b"\xFF" * (2 + w * h)
    for _, _, a, rows in jptext.strings(rom):
        n = jptext.decode(rom, a, rows)[1]
        assert gone[off(a):off(a) + n] == b"\xFF" * n


def test_label_letters():
    for c in map(chr, range(33, 127)):
        if c not in "#%&@":
            vwf.cell(c)
