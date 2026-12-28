"""Offline regression coverage for the synthetic experiment runner."""
import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class SimulationTest(unittest.TestCase):
    def run_sim(self, out, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts/run_experiments.py"),
             "--config", str(ROOT / "config/config.yaml"), "--outdir", str(out),
             *args], capture_output=True, text=True
        )

    def test_repeated_seeded_runs_preserve_both_files(self):
        with tempfile.TemporaryDirectory() as directory:
            for _ in range(2):
                result = self.run_sim(directory, "--reps", "2", "--seed", "42")
                self.assertEqual(result.returncode, 0, result.stderr)
            files = sorted(Path(directory).glob("logs_*.csv"))
            self.assertEqual(len(files), 2)
            def rows(path):
                with path.open(newline="", encoding="utf-8") as handle:
                    return [{k:v for k,v in row.items() if k != "timestamp"}
                            for row in csv.DictReader(handle)]
            self.assertEqual(len(rows(files[0])), 5 * 4 * 2)
            self.assertEqual(rows(files[0]), rows(files[1]))

    def test_invalid_repetition_count(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_sim(directory, "--reps", "0")
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(list(Path(directory).glob("*.csv")))

if __name__ == "__main__":
    unittest.main()
