"""Run each example in its own interpreter so project modules stay separate."""
from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    projects = ("archive-zipper", "moogle", "patch-matching", "decision-trees", "hanoi")
    for project in projects:
        print(f"\n{project}", flush=True)
        demo = Path(__file__).resolve().parent / project / "demo.py"
        subprocess.run([sys.executable, str(demo)], check=True, timeout=60)
    print("\nAll five examples passed.")
