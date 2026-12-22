"""Unpack and repack with no edits gives the original ROM, and the pointer writer follows text that moved."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import bank93  # noqa: E402
import build  # noqa: E402
import extract  # noqa: E402
import jptext  # noqa: E402
import lz  # noqa: E402

needs_rom = pytest.mark.skipif(not jptext.ROM.is_file(), reason="no dump")


@pytest.fixture(scope="module")
def rom():
    return jptext.ROM.read_bytes()


@needs_rom
def test_build_is_identical(rom, monkeypatch):
    """Every rewritten byte is wiped first, so a piece the build only copies would show."""
    objs, packed = bank93.read(rom), lz.repack(rom)
    wiped = bytearray(rom)
    for a, obj in objs.items():
        wiped[jptext.off(a):jptext.off(a) + bank93.size(obj)] = b"\x55" * bank93.size(obj)
    for o, data in packed:
        wiped[o:o + len(data)] = b"\x55" * len(data)
    assert sum(a != b for a, b in zip(wiped, rom)) > 280_000, "text and blocks are over a quarter of the ROM"
    bank93.write(wiped, objs, objs)
    for o, data in packed:
        wiped[o:o + len(data)] = data
    assert wiped == rom
    assert build.build(rom, extract.load(english=False)) == rom


@needs_rom
def test_blocks_lie_back_to_back(rom):
    """A block's end is exact: 0xA0000-0xCFE87 is one run of blocks, so a repacked one may use all its room.
    Three of its 41 (0xAADFE, 0xAE3AA, 0xB010C) are leftovers no table names."""
    o, n = 0xA0000, 0
    while o < 0xCFE88:
        data, end = lz.unpack(rom, o)
        assert lz.pack(data) == rom[o:end], f"{o:06X}"
        o, n = end, n + 1
    assert (o, n) == (0xCFE88, 41)


@needs_rom
def test_pointers_follow_moved_text(rom):
    old = bank93.read(rom)
    text = [(g, i, jptext.decode(rom, a, n)[0]) for g, i, a, n in jptext.strings(rom)]
    a = next(a for g, i, a, _ in jptext.strings(rom) if (g, i) == ("story00", 5))
    out = bytearray(rom)
    bank93.write(out, old | {a: old[a][1:]}, old)  # one letter shorter: all later story text moves up
    got = [(g, i, jptext.decode(out, a, n)[0]) for g, i, a, n in jptext.strings(out)]
    assert [x[2][1:] if x[2] != y[2] else x[2] for x, y in zip(text, got)] == [y[2] for y in got]
    assert sum(x != y for x, y in zip(text, got)) >= 1
    assert out[jptext.off(0x93C14E):jptext.off(0x93C240)] != rom[jptext.off(0x93C14E):jptext.off(0x93C240)]
    with pytest.raises(ValueError, match="too long"):
        bank93.write(bytearray(rom), old | {a: old[a] + b"\0"}, old)


@pytest.mark.parametrize("data", [b"", b"a", b"\0" * 1000, b"ab" * 700, bytes(range(256)) * 20 + b"\1\2\3",
                                  bytes(i * i >> 3 & 255 for i in range(9000)), b"x" * 254, b"x" * 255, b"x" * 256],
                         ids=len)
@needs_rom
def test_pack_roundtrip(rom, data):
    """Data unlike the game's own. The reader takes its code tables from the ROM, so the block goes over free space."""
    packed = lz.pack(data)
    test = bytearray(rom)
    test[0xD0000:0xD0000 + len(packed)] = packed
    assert lz.unpack(test, 0xD0000) == (data, 0xD0000 + len(packed))
