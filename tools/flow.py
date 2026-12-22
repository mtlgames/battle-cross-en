"""flow.py ADDR.. [--calls] [--m8] [--x8]: follow the code from each CPU address and list every instruction reached.

Tracks M/X along each path (REP/SEP/PHP/PLP); --calls also enters JSR/JSL targets. The listing is sorted by address, a
blank line marks a gap, and each line names the places that jump to it. Indirect jumps end a path: give their targets.
Knows the bank $92 task yield (JMP $818D) and follows it to its resume address.
"""
import argparse
import re
import sys
from collections import defaultdict

from jptext import ROM, off
from skill import SKILL

sys.path.append(SKILL + "/scripts")
from dis65816 import disasm  # noqa: E402

ENDS = ("RTS", "RTL", "RTI", "STP", "BRK")
BRANCHES = ("BPL", "BMI", "BVC", "BVS", "BCC", "BCS", "BNE", "BEQ")


def follow(rom, starts, calls=False, m8=False, x8=False):
    """{address: listing line}, {address: [addresses that jump or call there]}"""
    lines, refs = {}, defaultdict(set)
    todo = [(a, m8, x8, ()) for a in starts]
    while todo:
        a, m, x, stack = todo.pop()
        while a not in lines and a & 0x8000:
            line = disasm(rom, a, 1, m8=m, x8=x)[0].split("  ; ")[0]
            lines[a] = line
            raw, text = re.match(r"\S+  \S+  ((?:[0-9a-f]{2} )*[0-9a-f]{2}) +(.*)", line).groups()
            mn, _, arg = text.partition(" ")
            nxt = (a & 0xFF0000) | (a + len(raw.split()) & 0xFFFF)
            if mn in ("REP", "SEP"):
                v = int(arg[2:], 16)
                m, x = (mn == "SEP" if v & 0x20 else m), (mn == "SEP" if v & 0x10 else x)
            elif mn == "PHP":
                stack += ((m, x),)
            elif mn == "PLP" and stack:
                (m, x), stack = stack[-1], stack[:-1]
            target = None
            if re.fullmatch(r"\$[0-9A-F]{4}", arg) and mn in BRANCHES + ("BRA", "BRL", "JMP", "JSR"):
                target = (a & 0xFF0000) | int(arg[1:], 16)
            elif re.fullmatch(r"\$[0-9A-F]{6}", arg) and mn in ("JML", "JSL"):
                target = int(arg[1:], 16)
            if target == 0x92818D:  # task yield: LDA #<resume, LDY #>resume, LDX #frames, JMP $818D
                ldy = off(a) - (4 if x else 6)
                lda = ldy - (2 if m else 3)
                if rom[lda] == 0xA9 and rom[ldy] == 0xA0:
                    target = 0x920000 | rom[ldy + 1] << 8 | rom[lda + 1]
            if target:
                refs[target].add(a)
                if mn not in ("JSR", "JSL") or calls:
                    todo.append((target, m, x, stack if mn not in ("JSR", "JSL") else ()))
            if mn in ENDS + ("BRA", "BRL", "JMP", "JML"):
                break
            a = nxt
    return lines, refs


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("addr", nargs="+", type=lambda s: int(s, 16))
    p.add_argument("--calls", action="store_true")
    p.add_argument("--m8", action="store_true")
    p.add_argument("--x8", action="store_true")
    o = p.parse_args()
    lines, refs = follow(ROM.read_bytes(), o.addr, o.calls, o.m8, o.x8)
    end = None
    for a in sorted(lines):
        if a != end:
            print()
        raw = lines[a].split("  ")[2]
        end = a + len(raw.split())
        print(lines[a][:9] + lines[a][30:] + (f"    <- {' '.join(f'{r:06X}' for r in sorted(refs[a]))}" if a in refs else ""))
