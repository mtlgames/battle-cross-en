"""scenes.py: warp to scenes at the same time and put their last frames on one sheet.

    python -X utf8 tools/scenes.py ROM OUT SCENE[:FRAMES] ..     # frames: from tools/debug/scenes.tsv unless given
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = [sys.executable, "-X", "utf8", str(ROOT / "tools/skill.py")]


def warp(rom, out, scene, frames):
    out = Path(out) / scene
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "run.txt", "w") as log:
        return subprocess.run([*SKILL, "emu.py", rom, "--out", str(out), "--script", str(ROOT / "tools/debug/warp.lua"),
                               "--script", str(ROOT / "tools/debug/vblank.lua"), "--var", f"SCENE='{scene}'", "--frames", str(frames)], cwd=ROOT, stdout=log, stderr=log).returncode


if __name__ == "__main__":
    rom, out, *names = sys.argv[1:]
    rows = [r.split("\t") for r in (ROOT / "tools/debug/scenes.tsv").read_text(encoding="utf-8").splitlines() if r and r[0] != "#"]
    default = {r[0]: r[2] for r in rows}
    jobs = [(n.split(":")[0], n.split(":")[1] if ":" in n else default[n]) for n in names]
    with ThreadPoolExecutor(8) as pool:
        codes = list(pool.map(lambda j: warp(rom, out, *j), jobs))
    print({s: c for (s, _), c in zip(jobs, codes) if c} or "all ran")
    shots = [f"{out}/{s}/final.png" for s, _ in jobs]
    subprocess.run([*SKILL, "sheet.py", *shots, "--cols", "4", "--div", "1", "--out", f"{out}/sheet.png"], cwd=ROOT)
    sys.exit(any(codes))
