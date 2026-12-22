"""The recon findings hold on the dump: text codes, dialogue coverage, graphics blocks, label tables (docs/re/)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import blit  # noqa: E402
import jptext  # noqa: E402
import lz  # noqa: E402

pytestmark = pytest.mark.skipif(not jptext.ROM.is_file(), reason="no dump")


@pytest.fixture(scope="module")
def rom():
    return jptext.ROM.read_bytes()


def test_known_strings(rom):
    text = {(g, i): jptext.decode(rom, a, n)[0] for g, i, a, n in jptext.strings(rom)}
    assert text["menu", 4] == "いらっしゃいませ。\nきょうもたのしんでね。\n\n"  # as on screen, tools/routes/boot.txt
    assert text["story00", 0].startswith("いまから") and text["story00", 0].endswith("みらいのこと\n\n")
    assert not [t for t in text.values() if "[" in t], "a code without a name"


def test_story_text_is_fully_covered(rom):
    seen = bytearray(0x10000)
    for g, _, a, rows in jptext.strings(rom):
        n = jptext.decode(rom, a, rows)[1]
        seen[a & 0xFFFF:(a & 0xFFFF) + n] = b"\1" * n
    gaps = [i for i in range(0xC240, 0xDDFB) if not seen[i]]
    assert gaps == [0xD667], "one spare FF"


def test_every_block_unpacks(rom):
    got = {i: lz.unpack(rom, jptext.off(src & 0x7FFFFF)) for i, _, src in lz.blocks(rom)}
    assert len(got) == 62
    assert len(got[0x2D][0]) == 0x3000  # the dialogue font, 768 2bpp tiles


def test_every_glyph_code_has_a_shape(rom):
    ps = blit.table(rom, 0x93E420, 0xDF)
    assert len(ps) == 0xDF
    assert all(blit.record(rom, 0x930000, p)[1] == 2 or i == 0xCE for i, p in enumerate(ps))
