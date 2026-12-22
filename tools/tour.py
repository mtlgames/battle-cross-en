"""tour.py: contact sheets for the visual-QA gate, English and Japanese twins under the same names.

    python -X utf8 tools/tour.py     # work/states -> work/qa/tour, work/states_jp -> work/qa/tour_jp, then qa_gate.py init

Run it after scene_states.py regen (with --resume or a list of only the scenes `qa_gate.py scope` names, if you like: a
sheet keeps the time of its shot, so the gate knows which build it shows). <scene>/<shot>.png is a whole screen,
view_*/text_<group>_<n>.png eight strings of the viewer, the text box only. Exit 1 if a scene has no shot.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
EN, JP, QA = ROOT / "work/states", ROOT / "work/states_jp", ROOT / "work/qa"
SHOTS = {"intro": "intro_*.png", "credits": "credits_*.png", "courses": "course_*.png", "battle_absent": "absent_*.png"}
BOX, PER_SHEET = (0, 150, 256, 239), 8
INIT = ["init", "work/qa/manifest.tsv", "work/qa/tour", "--glob", "*.png", "--build", "build/battle-cross_en.sfc",
        "--text-src", "script/**", "--export", "build/text.tsv", "--cover", "work/states/_run", "--strings", "build/strings.tsv",
        "--ignore", "docs/**", "work/**", "tests/**", "*.md", ".*/**", "tools/tour.py", "tools/release.py", "tools/debug/**"]


def scenes():
    rows = (ROOT / "tools/debug/scenes.tsv").read_text(encoding="utf-8").splitlines()
    return [r.split("\t")[0] for r in rows if r and r[0] != "#"]


def strings(shots, out):
    """Crops of the text box, one above the other, twice the size."""
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    sheet = Image.new("RGB", (w * 2, (h * 2 + 6) * len(shots)), (255, 0, 255))
    for i, s in enumerate(shots):
        sheet.paste(Image.open(s).convert("RGB").crop(BOX).resize((w * 2, h * 2), Image.NEAREST), (0, i * (h * 2 + 6)))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    oldest = min(s.stat().st_mtime for s in shots)
    os.utime(out, (oldest, oldest))


def copy(shot, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(shot, out)


def main():
    tour, twin = QA / "tour", QA / "tour_jp"
    for d in (tour, twin):
        shutil.rmtree(d, ignore_errors=True)
    old = {p.name: p for d in JP.glob("view_*") for p in d.glob("*_[0-9][0-9].png")}
    bad, alone = [], []
    for s in scenes():
        run = EN / "_run" / s
        if s.startswith("view_"):
            groups = {}
            for p in sorted(run.glob("*_[0-9][0-9].png")):
                groups.setdefault(p.stem.rsplit("_", 1)[0], []).append(p)
            for g, shots in groups.items():
                for i in range(0, len(shots), PER_SHEET):
                    name = f"{s}/text_{g}_{i // PER_SHEET}.png"
                    strings(shots[i:i + PER_SHEET], tour / name)
                    strings([old[p.name] for p in shots[i:i + PER_SHEET]], twin / name)
            bad += [] if groups else [s]
            continue
        shots = [(p, JP / s / p.name) for p in sorted(run.glob(SHOTS[s]))] if s in SHOTS else []
        shots += [(EN / f"{s}.png", JP / f"{s}.png")]
        if not shots[-1][0].is_file() or s in SHOTS and len(shots) == 1:
            bad.append(s)
            continue
        for p, jp in shots:
            copy(p, tour / s / p.name)
            if jp.is_file():
                copy(jp, twin / s / p.name)
            else:
                alone.append(p.stem)
    print(f"{len(list(tour.rglob('*.png')))} sheets; no Japanese twin: {alone}")
    if bad:
        sys.exit(f"no shot: {bad}")


if __name__ == "__main__":
    main()
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", "tools/skill.py", "qa_gate.py", *INIT], cwd=ROOT).returncode)
