"""The dump is the supported one: LoROM, 1 MB, no copier header."""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom/battle-cross.sfc"


@pytest.mark.skipif(not ROM.is_file(), reason="no dump")
def test_dump():
    assert subprocess.run([sys.executable, "tools/check_rom.py"], cwd=ROOT).returncode == 0
    rom = ROM.read_bytes()
    assert len(rom) == 0x100000
    assert rom[0x7FC0:0x7FD5] == b"BATTLE CROSS".ljust(21)
