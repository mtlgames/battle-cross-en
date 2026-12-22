"""Phase 7: the English build writes only where it means to, and every packed block still unpacks to what it should."""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import build  # noqa: E402
import extract  # noqa: E402
import jptext  # noqa: E402
import lz  # noqa: E402
import romdiff  # noqa: E402

pytestmark = pytest.mark.skipif(not jptext.ROM.is_file(), reason="no dump")
off = lambda a: jptext.off(a & 0x7FFFFF)  # noqa: E731


@pytest.fixture(scope="module")
def rom():
    return jptext.ROM.read_bytes()


@pytest.fixture(scope="module")
def english(rom):
    return build.english(rom, extract.english())


def test_header(rom, english):
    assert len(english) == 0x200000 and english[0x7FD7] == rom[0x7FD7] + 1
    check, total = (int.from_bytes(english[o:o + 2], "little") for o in (0x7FDC, 0x7FDE))
    assert total == sum(english) & 0xFFFF and check == total ^ 0xFFFF


def test_writes_stay_in_their_places(rom, english):
    size = lambda n, *starts: [range(s, s + n) for s in starts]  # noqa: E731
    allowed = [0x7FD7, range(0x7FDC, 0x7FE0),  # header: size, checksum
               range(off(0x80908F), off(0x809092)), range(off(0x92E574), off(0x92E57F)),  # asm/text.asm: org
               range(0x100000, 0x200000)]  # the added megabyte
    # strings, now blank, and what points at them
    allowed += [range(off(a), off(a) + jptext.decode(rom, a, rows)[1]) for _, _, a, rows, _ in extract.strings(rom)]
    allowed += size(2, *map(off, build.POINTERS))
    allowed += [range(off(0x930000 | t), off(0x930000 | t) + 2 * len(ps)) for t, ps in jptext.story_tables(rom).items()]
    allowed += [range(off(t), off(t) + 2 * n) for t, n, *_ in jptext.GROUPS.values() if not isinstance(t, list)]
    # labels and tile maps that aren't packed
    allowed += [range(min(at), max(at) + size_) for _, _, block, top, bottom, size_ in extract.tile_lines(rom, extract.blocks(rom))
                if block is None for at in (top, bottom)]
    # written out here, not taken from gfx_screens: a wrong address there must fail
    allowed += size(28 * 64, 0x03BE47, 0x03C647) + size(14, 0x09F32F) + size(10, 0x09FAFF)  # odds, grid, absent, The End
    allowed += [range(a, a + 2 + 2 * rom[a + 1]) for a in (0x09F8FA, 0x09F910, 0x09F926, 0x09F93C)]  # praise
    allowed += size(1, 0x09B29C)  # the first O of FWOOOO
    allowed += size(2, 0x03AE09, 0x03AE11, 0x03AE19, 0x03AE21, 0x03AE29)  # the edge colour of the story stage's text
    at = 0x09F27E  # Oyaji's tips
    for _ in range(6):
        allowed.append(range(at + 2, at := at + 2 + rom[at + 1]))
    # packed blocks, and the loader's address of each
    blocks = {off(s) for _, _, s in lz.blocks(rom)} | {lz.INTRO}
    allowed += [range(o, lz.unpack(rom, o)[1]) for o in blocks]
    allowed += [range(off(lz.TABLE) + i * 5 + 2, off(lz.TABLE) + i * 5 + 5) for i, *_ in lz.blocks(rom)]
    errors, count = romdiff.check(rom, english, allowed, [])
    assert not errors and count


def test_packed_blocks(rom, english):
    """Compare unpacked: only blocks of the graphics survey, the font and the no-pad page changed, none in size."""
    survey = {int(h, 16) for h in re.findall(r"0x([0-9A-F]{5})\b", (ROOT / "docs/re/graphics.md").read_text(encoding="utf-8"))}
    new = {i: off(s) for i, _, s in lz.blocks(english)}
    changed = set()
    for i, _, s in lz.blocks(rom):
        a, b = lz.unpack(rom, off(s))[0], lz.unpack(english, new[i])[0]
        assert len(a) == len(b), f"{off(s):05X}"
        if a != b:
            changed.add(off(s))
        elif new[i] != off(s):
            pytest.fail(f"{off(s):05X} moved but did not change")
        if i == build.FONT:
            survey.add(off(s))
    assert changed <= survey | set(extract.blocks(rom)), [f"{o:05X}" for o in changed - survey]
    assert len(changed) > 25
