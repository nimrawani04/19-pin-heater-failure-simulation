"""Run the simulator, benchmark and browser checks from any working directory."""
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def main():
    tests = ROOT / "tests"
    for script in sorted(tests.rglob("*.test.js")):
        subprocess.run(["node", script], cwd=ROOT, check=True)

    for script in [ROOT / "research" / "benchmark_checks.py", *sorted(tests.rglob("*.test.py"))]:
        subprocess.run([sys.executable, "-B", "-X", "utf8", script], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
