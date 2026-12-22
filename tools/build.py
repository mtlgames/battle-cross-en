"""build.py: rom/battle-cross.sfc + this repo -> build/battle-cross_en.sfc.

Text comes from script/, graphics blocks are unpacked and packed again; no edits exist yet, so the output is the original."""
from pathlib import Path

import bank93
import check_rom
import extract
import lz

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom/battle-cross.sfc"
OUT = ROOT / "build/battle-cross_en.sfc"


def build(rom: bytes, script: dict) -> bytes:
    out = bytearray(rom)
    edited = extract.put_tiles(rom, out, script)
    objs = bank93.read(out)  # after the labels are in: write moves them with the strings
    bank93.write(out, extract.put_strings(rom, objs, script), objs)
    for o, data in lz.repack(rom):
        room = len(data)
        data = lz.pack(edited[o]) if o in edited else data
        if len(data) > room:
            raise ValueError(f"block {o:05X} is {len(data) - room} bytes too long")
        out[o:o + len(data)] = data
    return bytes(out)


if __name__ == "__main__":
    check_rom.check()
    OUT.parent.mkdir(exist_ok=True)
    OUT.unlink(missing_ok=True)  # a failed build must not leave a stale ROM
    OUT.write_bytes(build(ROM.read_bytes(), extract.load()))
    print(f"built {OUT.relative_to(ROOT).as_posix()}")
