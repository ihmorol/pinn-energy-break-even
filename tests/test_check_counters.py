"""Tests for scripts/check_counters.py, run as a subprocess on a fake powercap tree."""

import os
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

from test_measure import ROOT, fake_powercap, ledger, make_root, records, write_config

CHECK = '[check]\nresolution_s = 0.2\nidle_windows = 2\n'


def run_script(*args):
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    return subprocess.run(
        [sys.executable, "-B", str(ROOT / "scripts" / "check_counters.py"), *map(str, args)],
        env=env, capture_output=True, text=True, timeout=120,
    )


def tick(files, stop):
    """Raise each fake counter by 1000 uJ per tick; same-width values are written in place so reads never see a short file."""
    energy_uj = 1_000_000_000
    while not stop.wait(0.001):
        energy_uj += 1000
        for path in files:
            with open(path, "r+b") as file:
                file.write(f"{energy_uj}\n".encode())


class CheckCountersTest(unittest.TestCase):
    def setUp(self):
        self.root = make_root(Path(self.enterContext(tempfile.TemporaryDirectory())))

    def test_help(self):
        done = run_script("--help")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("--config", done.stdout)

    def test_machine_without_counters_exits_nonzero_naming_the_counter(self):
        powercap = self.root / "powercap"
        powercap.mkdir()
        config = write_config(self.root, powercap, kind="counter_check", extra=CHECK)
        done = run_script("--config", config, "--root", self.root)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("powercap zone package-0 found 0 times", done.stderr)
        [record] = records(self.root)
        self.assertEqual(record["status"], "failed")

    def test_fake_tree_writes_one_record(self):
        powercap = fake_powercap(self.root / "powercap", {"package-0": 1_000_000_000, "core": 1_000_000_000})
        config = write_config(self.root, powercap, kind="counter_check", extra=CHECK)
        stop = threading.Event()
        ticker = threading.Thread(target=tick, args=(sorted(powercap.glob("*/energy_uj")), stop))
        ticker.start()
        try:
            done = run_script("--config", config, "--root", self.root)
        finally:
            stop.set()
            ticker.join()
        self.assertEqual(done.returncode, 0, done.stderr)
        [record] = records(self.root)
        self.assertEqual(record["status"], "completed")
        self.assertEqual([entry["name"] for entry in record["measurement"]["counters"]], ["package-0", "core"])
        for entry in record["measurement"]["counters"]:
            self.assertEqual(entry["source_kind"], "counter")
            for key in ("resolution_j", "update_interval_s", "idle_power_w", "wrap_period_at_idle_s"):
                self.assertGreater(entry[key], 0, key)
            self.assertGreaterEqual(entry["noise_floor_w"], 0)
        self.assertEqual({row["source_kind"] for row in ledger(self.root)}, {"counter"})


if __name__ == "__main__":
    unittest.main()
