"""tools/flow.py keeps register widths along a path and follows the game's task yields."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import jptext  # noqa: E402
import skill  # noqa: E402


@pytest.mark.skipif(not (jptext.ROM.is_file() and Path(skill.SKILL).is_dir()), reason="no dump or no skill")
def test_widths_and_task_yields():
    import flow
    lines, refs = flow.follow(jptext.ROM.read_bytes(), [0x92B64F, 0x9290B1], m8=True, x8=True)
    assert lines[0x92B667].endswith("LDY $1B6B") and lines[0x92B678].endswith("EOR #$FF"), "8-bit after SEP #$30"
    assert refs[0x92911D] == {0x92911A}, "the menu task resumes after its yield"
