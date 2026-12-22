"""boxgate.py: the width gate. Every text group has a measured box with a shot, and all English fits.

    python -X utf8 tools/boxgate.py

Writes work/text.tsv (id, box, jp, en as drawn) and runs the skill's boxes.py on it and docs/boxes.tsv. Pixel boxes are
measured here, with the build's own font code.
"""
import re
import subprocess
import sys

import extract
import jptext
import lz
import vwf

FONT_BLOCK = next(jptext.off(s & 0x7FFFFF) for i, _, s in lz.blocks(jptext.ROM.read_bytes()) if i == 0x2D)


def drawn(text):
    """As boxes.py wants it: a tag drawn as its letters, a blank label cell as one cell, line ends as \\n."""
    text = re.sub("<(heart|grin)>", "♥", text.replace("　", " ").replace("<n>", "\\n"))
    return re.sub("<[^>]*>", lambda m: vwf.NAMES.get(m[0], ("",))[0], text)


if __name__ == "__main__":
    font, boxes = lz.unpack(jptext.ROM.read_bytes(), FONT_BLOCK)[0], extract.boxes()
    bad, rows = 0, []
    for e in extract.entries():
        jp = e["jp"]
        if e["box"] not in boxes:  # a label or map line: what fills one cell there must count as one, blank cells behind don't
            jp = re.sub(r"\[[^]]*\]|・", ".", jp).rstrip("　")
        rows.append("\t".join([e["id"], e["box"], drawn(jp), drawn(e["en"])]))
        try:
            if e["en"] and e["box"] in boxes:
                vwf.page(font, e["en"], boxes[e["box"]])
        except ValueError as err:
            bad += 1
            print(f"{e['id']}: {err}")
    out = extract.ROOT / "work/text.tsv"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    run = subprocess.run([sys.executable, "-X", "utf8", str(extract.ROOT / "tools/skill.py"), "boxes.py", str(out),
                          str(extract.ROOT / "docs/boxes.tsv"), "--root", str(extract.ROOT)])
    sys.exit(bool(bad or run.returncode))
