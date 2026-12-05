"""Run all stages without DVC: prepare -> train -> evaluate.

Run from the project root:   python scripts/run_pipeline.py
(With DVC, use `dvc repro` instead - it only reruns stages whose inputs changed.)
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

steps = [
    [sys.executable, "scripts/prepare_processed_data.py"],
    [sys.executable, "-m", "src.models.train"],
    [sys.executable, "-m", "src.models.evaluate"],
]

for cmd in steps:
    print("\n>>>", " ".join(cmd[1:]))
    if subprocess.run(cmd, cwd=ROOT).returncode != 0:
        sys.exit(f"Step failed: {' '.join(cmd[1:])}")

print("\nPipeline finished. Model: src/serving/model/model.pkl  Metrics: reports/metrics.json")
