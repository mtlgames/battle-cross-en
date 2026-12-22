"""Phase 6: text drawn as graphics (tools/gfx*.py) against the survey in docs/re/graphics.md."""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import blit  # noqa: E402
import gfx  # noqa: E402
import gfx_screens as screens  # noqa: E402
import jptext  # noqa: E402


def test_every_survey_row_is_settled():
    rows = re.findall(r"^\| (G\d\d) \|.*\| ([^|]+) \|$", (ROOT / "docs/re/graphics.md").read_text(encoding="utf-8"), re.M)
    assert len(rows) >= 43
    assert not [r for r, state in rows if not state.startswith(("done", "kept"))]


@pytest.mark.skipif(not jptext.ROM.is_file(), reason="no dump")
def test_the_end_labels_have_their_letters():
    rom = jptext.ROM.read_bytes()
    out = bytearray(rom) + b"\xFF" * len(rom)
    font = gfx.redraw(rom, None, out)[screens.STAFF]
    sizes = []
    for p in blit.table(out, 0x93FAFF, 5):
        w, h, tiles = blit.record(out, 0x930000, p & 0xFFFF)
        sizes.append((w, h))
        assert any(any(font[t * 16:t * 16 + 16]) for t in tiles)
    assert sizes == [(4, 2)] * 4 + [(2, 2)]  # TH E EN D and the heart, four cells apart
