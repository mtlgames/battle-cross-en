"""build.py: rom/battle-cross.sfc + this repo -> build/battle-cross_en.sfc.

Text, label tables and graphics blocks are unpacked and written back; no edits exist yet, so the output is the original."""
from pathlib import Path

import bank93
import check_rom
import lz

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom/battle-cross.sfc"
OUT = ROOT / "build/battle-cross_en.sfc"


def build(rom: bytes) -> bytes:
    out = bytearray(rom)
    objs = bank93.read(rom)
    bank93.write(out, objs, objs)
    for o, data in lz.repack(rom):
        out[o:o + len(data)] = data
    return bytes(out)


if __name__ == "__main__":
    check_rom.check()
    OUT.parent.mkdir(exist_ok=True)
    OUT.unlink(missing_ok=True)  # a failed build must not leave a stale ROM
    OUT.write_bytes(build(ROM.read_bytes()))
    print(f"built {OUT.relative_to(ROOT).as_posix()}")
