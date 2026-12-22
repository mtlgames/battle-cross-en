"""qacheck.py: is the QA in the emulator (phase 8) done for this build?

    python -X utf8 tools/build.py && python -X utf8 tools/qacheck.py

Cold-boot smoke; every tour sheet has a current ok/fixed verdict; every string was shown (work/states/_run logs) and drawn
as in the ROM; text the original centres is centred in its box. Shots come from scene_states.py regen and tools/tour.py.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROM, SHOTS = "build/battle-cross_en.sfc", "work/states"
VIEWS = [f"{SHOTS}/_run/view_{v}" for v in ("rest", "rest2", "racers", "racers2", "other")]
SKILL = "tools/skill.py"
JOBS = [
    [SKILL, "emu.py", ROM, "--out", "work/qa/smoke", "--route", "tools/routes/boot.txt", "--smoke"],
    [SKILL, "qa_gate.py", "check", "work/qa/manifest.tsv", "work/qa/verdicts", "--polish", "docs/polish.md"],
    [SKILL, "textcover.py", f"{SHOTS}/_run", "build/strings.tsv"],
    ["tools/pagecheck.py", ROM, *VIEWS],
    # inside of each box, x,y,w,h: menu buttons (selected, others), rider conditions, trial panel, results banner
    [SKILL, "inkbox.py", f"{SHOTS}/menu_battle.png", "34,61,88,18", "--ink", "90,24,24", "--diff", "20"],
    [SKILL, "inkbox.py", f"{SHOTS}/menu_battle.png", "134,61,88,22", "34,105,88,28", "138,107,80,20", "--ink", "57,24,57", "--diff", "20"],
    [SKILL, "inkbox.py", f"{SHOTS}/bet_faces.png", *(f"{x},{y},67,9" for y in (43, 179) for x in (8, 96, 184))],
    [SKILL, "inkbox.py", f"{SHOTS}/trial_max.png", "13,58,52,18", "13,84,52,15", "13,108,52,15", "13,132,52,18"],
    [SKILL, "inkbox.py", f"{SHOTS}/battle_tally.png", "53,14,152,14", "--ink", "255,255,255", "--diff", "30"],
]

runs = [subprocess.Popen([sys.executable, "-X", "utf8", *job], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for job in JOBS]
bad = 0
for job, run in zip(JOBS, runs):
    out = run.communicate()[0].decode("utf-8", "replace").strip()
    bad += run.returncode != 0
    print(f"{'FAIL' if run.returncode else 'ok'}  {' '.join(job[:3])}\n    " + "\n    ".join(out.splitlines()[-12:]))
sys.exit(bad > 0)
