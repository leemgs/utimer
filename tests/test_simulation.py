"""Offline regression coverage for the synthetic experiment runner."""
import csv
import subprocess
import sys
import tempfile
import unittest
import yaml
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

    def test_bad_distribution_does_not_publish_partial_log(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            config = yaml.safe_load((ROOT / "config/config.yaml").read_text())
            # A late failure after earlier workloads have written rows.
            del config["distributions"]["iot"]["latency_ms"]["adaptive"]
            cfg = directory / "bad.yaml"
            cfg.write_text(yaml.safe_dump(config))
            result = self.run_sim(directory, "--config", str(cfg), "--reps", "1")
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(list(directory.glob("logs_*")))

if __name__ == "__main__":
    unittest.main()
