"""check.py: the repo's one-command check (tests, script lint, box widths). The pre-commit hook runs it; exit code gates the
commit. Without the dump only the tests that don't need it run."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

tests = sorted((ROOT / "tests").glob("test_*.py"))
if not tests:
    sys.exit("no tests found")
jobs = [["-m", "pytest", "-q", "-p", "no:cacheprovider", str(f)] for f in tests]
if (ROOT / "rom/battle-cross.sfc").is_file():
    jobs += [["tools/batches.py", "lint"], ["tools/boxgate.py"]]
# one process per job, at the same time: they share nothing
runs = [subprocess.Popen([sys.executable, "-X", "utf8", *job], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for job in jobs]
for run in runs:
    sys.stdout.buffer.write(run.communicate()[0])
sys.exit(any(run.returncode for run in runs))
