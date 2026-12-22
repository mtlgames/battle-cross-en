"""check.py: the repo's one-command check (tests). The pre-commit hook runs it; exit code gates the commit."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# one process per test file, at the same time: the files share nothing
runs = [subprocess.Popen([sys.executable, "-X", "utf8", "-m", "pytest", "-q", "-p", "no:cacheprovider", str(f)], cwd=ROOT,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for f in sorted((ROOT / "tests").glob("test_*.py"))]
if not runs:
    sys.exit("no tests found")
for run in runs:
    sys.stdout.buffer.write(run.communicate()[0])
sys.exit(any(run.returncode for run in runs))
