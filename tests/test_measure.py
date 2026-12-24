"""Tests for measure.py on a fake powercap tree in a temporary folder; no GPU is used."""

import csv
import datetime
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import tomllib
import types
import unittest
from pathlib import Path
from unittest import mock

from pinn_energy_break_even import measure

ROOT = Path(__file__).resolve().parents[1]
RANGE_UJ = 262143328850


def make_root(folder):
    """Copy the run template and the ledger header into a temporary repository root.

    Only the header is copied: the repository ledger holds the rows of real runs, which the tests must not count.
    """
    (folder / "experiments").mkdir(exist_ok=True)
    shutil.copyfile(ROOT / "experiments" / "run-template.json", folder / "experiments" / "run-template.json")
    header = (ROOT / "experiments" / "study-energy.csv").read_text(encoding="utf-8").splitlines()[0]
    (folder / "experiments" / "study-energy.csv").write_text(header + "\n", encoding="utf-8", newline="")
    return folder


def fake_powercap(folder, zones):
    """Write zones {name: energy_uj} as the kernel lays them out; ':' is left out of folder names for Windows."""
    for i, (name, energy_uj) in enumerate(zones.items()):
        zone = folder / f"intel-rapl-{i}"
        zone.mkdir(parents=True)
        (zone / "name").write_text(f"{name}\n")
        (zone / "energy_uj").write_text(f"{energy_uj}\n")
        (zone / "max_energy_range_uj").write_text(f"{RANGE_UJ}\n")
    return folder


def set_uj(powercap, index, energy_uj):
    (powercap / f"intel-rapl-{index}" / "energy_uj").write_text(f"{energy_uj}\n")


def write_config(root, powercap, kind="pilot", zones=("package-0", "core"), gpu=False, extra=""):
    """Write a test config under root; a long poll keeps the thread from reading between test steps."""
    path = root / "configs" / "test.toml"
    path.parent.mkdir(exist_ok=True)
    path.write_text(
        f"[run]\nkind = {json.dumps(kind)}\n\n[measure]\n"
        f"powercap_root = {json.dumps(Path(powercap).as_posix())}\nzones = {json.dumps(list(zones))}\n"
        f"gpu = {json.dumps(gpu)}\ngpu_index = 0\npoll_s = 60.0\nidle_s = 0.05\n"
        f'no_energy_claim_kinds = ["verification", "analysis"]\n{extra}',
        encoding="utf-8",
    )
    return path


def records(root):
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((root / "experiments" / "records").glob("*.json"))]


def ledger(root):
    with (root / "experiments" / "study-energy.csv").open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


class Case(unittest.TestCase):
    def setUp(self):
        self.root = make_root(Path(self.enterContext(tempfile.TemporaryDirectory())))
        self.powercap = fake_powercap(self.root / "powercap", {"package-0": 1000, "core": 500})
        self.config = write_config(self.root, self.powercap)

    def cfg(self, **kwargs):
        return tomllib.loads(write_config(self.root, self.powercap, **kwargs).read_text(encoding="utf-8"))


class CloseInterruptedTest(Case):
    def test_a_run_that_may_be_alive_is_left_alone_and_a_run_without_a_trace_gets_no_energy(self):
        _, _, run_dir, record = measure.start_run(self.config, "cut", self.root)
        record["measurement"]["boundary"] = ["package-0", "core"]
        (run_dir / measure.STARTED).write_text(json.dumps(record), encoding="utf-8")
        with self.assertRaisesRegex(RuntimeError, "may still be alive"):
            measure.close_interrupted(self.root)
        self.assertEqual(records(self.root), [])
        # A file can be a little ahead of time.time() on Windows; that run is alive too.
        os.utime(run_dir / measure.STARTED, (time.time() + 5,) * 2)
        with self.assertRaisesRegex(RuntimeError, "may still be alive"):
            measure.close_interrupted(self.root)
        os.utime(run_dir / measure.STARTED, (0, 0))
        self.assertEqual(measure.close_interrupted(self.root), [run_dir.name])
        [closed] = records(self.root)
        self.assertEqual((closed["status"], closed["measurement"]["run"]["energy_j"]), ("stopped", None))
        self.assertEqual(ledger(self.root)[0]["source_kind"], "unavailable")
        self.assertEqual(measure.close_interrupted(self.root), [])


class MeterTest(Case):
    def test_window_energy_is_counter_difference(self):
        with measure.Meter(measure.counters(self.cfg())) as m:
            set_uj(self.powercap, 0, 4000)
            set_uj(self.powercap, 1, 500)
        # Same division as in measure.py, so the floats match exactly.
        self.assertEqual(m.energy_j, {"package-0": 3000 / 1e6, "core": 0 / 1e6})
        self.assertEqual(m.source_kind, "counter")
        self.assertGreater(m.elapsed_s, 0)

    def test_one_wrap_between_polls(self):
        set_uj(self.powercap, 0, RANGE_UJ - 100)
        with measure.Meter(measure.counters(self.cfg(zones=["package-0"]))) as m:
            set_uj(self.powercap, 0, 50)
        self.assertEqual(m.energy_j["package-0"], ((RANGE_UJ - (RANGE_UJ - 100)) + 50) / 1e6)

    def test_wraps_on_several_polls_are_all_counted(self):
        with measure.Meter(measure.counters(self.cfg(zones=["package-0"]))) as m:
            set_uj(self.powercap, 0, RANGE_UJ - 10)
            m.read()
            set_uj(self.powercap, 0, 20)
            m.read()
            set_uj(self.powercap, 0, 10)
        expected_uj = (RANGE_UJ - 10 - 1000) + (10 + 20) + (RANGE_UJ - 20 + 10)
        self.assertEqual(m.energy_j["package-0"], expected_uj / 1e6)

    def test_energy_is_never_negative(self):
        rng = random.Random(0)
        with measure.Meter(measure.counters(self.cfg(zones=["package-0"]))) as m:
            previous = 0.0
            for _ in range(50):
                set_uj(self.powercap, 0, rng.randrange(RANGE_UJ + 1))
                energy = m.read()["package-0"]
                self.assertGreaterEqual(energy, previous)
                previous = energy
        self.assertGreaterEqual(m.energy_j["package-0"], 0)
        for bad in (-5, RANGE_UJ + 1):
            set_uj(self.powercap, 0, bad)
            with self.assertRaisesRegex(ValueError, "package-0"):
                measure.counters(self.cfg(zones=["package-0"]))

    def test_missing_zone_raises_and_names_it(self):
        with self.assertRaisesRegex(ValueError, "zone dram found 0 times"):
            measure.counters(self.cfg(zones=["package-0", "dram"]))

    def test_unreadable_counter_raises(self):
        set_uj(self.powercap, 1, "not a number")
        with self.assertRaisesRegex(RuntimeError, "counter core"):
            measure.counters(self.cfg())
        energy_file = self.powercap / "intel-rapl-1" / "energy_uj"
        energy_file.unlink()
        energy_file.mkdir()
        with self.assertRaisesRegex(RuntimeError, "counter core"):
            measure.counters(self.cfg())

    def test_poll_thread_error_is_raised_when_window_closes(self):
        threads = threading.active_count()
        c = measure.counters(self.cfg(zones=["package-0"]))
        c["poll_s"] = 0.01
        with self.assertRaisesRegex(RuntimeError, "counter package-0"):
            with measure.Meter(c) as m:
                set_uj(self.powercap, 0, "garbage")
                # About 50 polls at 0.01 s, so the thread meets the bad value before it is fixed.
                time.sleep(0.5)
                set_uj(self.powercap, 0, 2000)
        self.assertEqual(threading.active_count(), threads)
        self.assertIsNone(m.energy_j)

    def test_thread_stops_when_body_raises(self):
        threads = threading.active_count()
        with self.assertRaises(KeyError):
            with measure.Meter(measure.counters(self.cfg())):
                raise KeyError("body")
        self.assertEqual(threading.active_count(), threads)

    def test_gpu_disabled_works_without_nvml(self):
        with mock.patch.dict(sys.modules, {"pynvml": None}):
            with measure.Meter(measure.counters(self.cfg())) as m:
                pass
        self.assertEqual(set(m.energy_j), {"package-0", "core"})

    def test_gpu_enabled_without_nvml_raises(self):
        with mock.patch.dict(sys.modules, {"pynvml": None}):
            with self.assertRaisesRegex(RuntimeError, "counter gpu-0"):
                measure.counters(self.cfg(gpu=True))

    def test_gpu_energy_from_nvml_and_shutdown(self):
        calls = {"init": 0, "shutdown": 0}
        readings_mj = iter([100, 100, 2600])
        nvml = types.SimpleNamespace(
            nvmlInit=lambda: calls.__setitem__("init", calls["init"] + 1),
            nvmlShutdown=lambda: calls.__setitem__("shutdown", calls["shutdown"] + 1),
            nvmlDeviceGetHandleByIndex=lambda index: f"handle {index}",
            nvmlDeviceGetTotalEnergyConsumption=lambda handle: next(readings_mj),
            nvmlDeviceGetName=lambda handle: "fake GPU",
            nvmlSystemGetDriverVersion=lambda: "1.0",
            nvmlDeviceGetPowerManagementLimit=lambda handle: 100000,
        )
        with mock.patch.dict(sys.modules, {"pynvml": nvml}):
            c = measure.counters(self.cfg(zones=[], gpu=True))
            with measure.Meter(c) as m:
                pass
        self.assertEqual(c["gpu"]["power_limit_w"], 100.0)
        self.assertEqual(m.energy_j, {"gpu-0": (2600 - 100) / 1e3})
        self.assertEqual(calls, {"init": 2, "shutdown": 2})

    def test_idle_power_is_energy_over_time(self):
        power = measure.idle_power(measure.counters(self.cfg()), 0.01)
        self.assertEqual(power, {"package-0": 0.0, "core": 0.0})


class ReservedGpuTest(unittest.TestCase):
    """The GPU reservation with a fake driver, because the test PCs have no NVIDIA GPU."""

    def fake(self, refuses=False):
        class NVMLError(Exception):
            pass

        def set_mode(handle, mode):
            if refuses:
                raise NVMLError("Not Supported")
            modes.append(mode)

        modes = []
        processes = [mock.Mock(pid=1), mock.Mock(pid=os.getpid())]
        return modes, mock.Mock(
            NVMLError=NVMLError, NVML_COMPUTEMODE_EXCLUSIVE_PROCESS=3, NVML_COMPUTEMODE_DEFAULT=0,
            nvmlDeviceSetComputeMode=set_mode, nvmlDeviceGetComputeRunningProcesses=lambda handle: [],
            nvmlDeviceGetGraphicsRunningProcesses=lambda handle: processes,
            nvmlSystemGetProcessName=lambda pid: "C:\\Program Files\\Browser\\browser.exe")

    def test_the_gpu_is_reserved_and_given_back_also_after_an_error(self):
        modes, nvml = self.fake()
        with mock.patch.object(measure, "_open_gpu", return_value=(nvml, None)):
            with measure.reserved_gpu(0) as refused:
                self.assertIsNone(refused)
                self.assertEqual(modes, [3])
            self.assertEqual(modes, [3, 0])
            with self.assertRaisesRegex(RuntimeError, "a step failed"), measure.reserved_gpu(0):
                raise RuntimeError("a step failed")
        self.assertEqual(modes, [3, 0, 3, 0])

    def test_a_driver_that_refuses_is_reported_and_left_alone(self):
        modes, nvml = self.fake(refuses=True)
        with mock.patch.object(measure, "_open_gpu", return_value=(nvml, None)), measure.reserved_gpu(0) as refused:
            self.assertEqual(refused, "Not Supported")
        self.assertEqual(modes, [])
        nvml.nvmlShutdown.assert_called_once()

    def test_other_programs_on_the_gpu_are_named_without_their_path(self):
        _, nvml = self.fake()
        with mock.patch.object(measure, "_open_gpu", return_value=(nvml, None)):
            self.assertEqual(measure.gpu_users({"gpu": {"index": 0}}), ["browser.exe"])
        self.assertEqual(measure.gpu_users({"gpu": None}), [])


class EnergyMeterTest(Case):
    """The Windows Energy Meter source, with the PDH reads replaced by a list of values in uJ."""

    def fake_zones(self, values):
        readings = {name: iter(v) for name, v in values.items()}
        made = []

        def zone(name, instance):
            made.append((name, instance))
            return {"read": lambda: next(readings[name]), "range_uj": None}

        return zone, made

    def windows_cfg(self, **kwargs):
        cfg = self.cfg(**kwargs)
        cfg["measure"]["counter_source"] = "windows-energy-meter"
        return cfg

    def test_zone_names_map_to_energy_meter_instances_and_energy_is_the_difference(self):
        zone, made = self.fake_zones({"package-0": [100, 100, 3100], "core": [50, 50, 1050]})
        with mock.patch.object(measure, "_energy_meter_zone", zone):
            c = measure.counters(self.windows_cfg())
            with measure.Meter(c) as m:
                pass
        self.assertEqual(made, [("package-0", "RAPL_Package0_PKG"), ("core", "RAPL_Package0_Core*_CORE")])
        self.assertEqual(m.energy_j, {"package-0": 3000 / 1e6, "core": 1000 / 1e6})
        self.assertEqual(m.source_kind, "counter")

    def test_backwards_step_raises_instead_of_counting_a_wrap(self):
        zone, _ = self.fake_zones({"package-0": [100, 5000, 4000]})
        with mock.patch.object(measure, "_energy_meter_zone", zone):
            c = measure.counters(self.windows_cfg(zones=["package-0"]))
            with self.assertRaisesRegex(ValueError, "counter package-0 went back by 1000 uJ"):
                with measure.Meter(c):
                    pass

    def test_unknown_zone_and_unknown_source_raise(self):
        with self.assertRaisesRegex(ValueError, "zone dram has no Energy Meter counter"):
            measure.counters(self.windows_cfg(zones=["dram"]))
        cfg = self.cfg()
        cfg["measure"]["counter_source"] = "wall-meter"
        with self.assertRaisesRegex(ValueError, "unknown counter_source wall-meter"):
            measure.counters(cfg)

    def test_record_names_the_measurement_tool(self):
        with measure.recorded_run(self.config, "powercap", self.root):
            pass
        config = write_config(self.root, self.powercap, extra='counter_source = "windows-energy-meter"\n')
        zone, _ = self.fake_zones({"package-0": [0, 0, 10], "core": [0, 0, 5]})
        with mock.patch.object(measure, "_energy_meter_zone", zone):
            with measure.recorded_run(config, "windows", self.root):
                pass
        config = write_config(self.root, self.powercap, kind="verification", zones=())
        with measure.recorded_run(config, "empty", self.root):
            pass
        tools = {r["run_id"].split("-", 1)[1]: r["environment"]["measurement_tool"] for r in records(self.root)}
        self.assertEqual(tools, {"powercap": "powercap", "windows": "windows-energy-meter", "empty": None})

    @unittest.skipUnless(sys.platform == "win32", "PDH is a Windows API")
    def test_missing_energy_meter_instance_raises_and_names_the_zone(self):
        with self.assertRaisesRegex(ValueError, "for zone package-0 not found"):
            measure._energy_meter_zone("package-0", "NO_SUCH_INSTANCE_FOR_TEST")

    @unittest.skipUnless(sys.platform == "win32", "PDH is a Windows API")
    def test_real_package_counter_rises(self):
        try:
            zone = measure._energy_meter_zone("package-0", measure.ENERGY_METER["package-0"])
        except ValueError:
            self.skipTest("this machine has no Energy Meter RAPL counters")
        first = measure._read_uj("package-0", zone)
        time.sleep(0.2)
        self.assertGreater(measure._read_uj("package-0", zone), first)


class RunTest(Case):
    def test_start_run_refuses_existing_folder(self):
        now = datetime.datetime(2026, 12, 1, 12, 0, 0, tzinfo=datetime.timezone.utc)
        existing = self.root / "outputs" / "20261201T120000Z-test"
        existing.mkdir(parents=True)
        with mock.patch.object(measure, "_utc_now", return_value=now):
            with self.assertRaises(FileExistsError):
                measure.start_run(self.config, "test", self.root)
        self.assertEqual(list(existing.iterdir()), [])

    def test_run_id_and_config_hash(self):
        cfg, sha_a, run_dir, record = measure.start_run(self.config, "test-a", self.root)
        _, sha_b, _, _ = measure.start_run(self.config, "test-b", self.root)
        self.assertRegex(record["run_id"], r"^\d{8}T\d{6}Z-[a-z0-9-]+$")
        self.assertEqual(run_dir, self.root / "outputs" / record["run_id"])
        self.assertEqual(sha_a, hashlib.sha256(self.config.read_bytes()).hexdigest())
        self.assertEqual(sha_a, sha_b)
        self.assertEqual(record["config_path"], "configs/test.toml")
        self.assertEqual(cfg["run"]["kind"], "pilot")
        protocol = subprocess.run(
            ["git", "-C", str(ROOT), "log", "-1", "--format=%H", "--", record["protocol"]["path"]],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertRegex(record["protocol"]["commit"], r"^[0-9a-f]{40}$")
        self.assertEqual(record["protocol"]["commit"], protocol)
        with self.assertRaisesRegex(ValueError, "tag"):
            measure.start_run(self.config, "Bad_Tag", self.root)

    def assert_same_keys(self, template, record, where="record"):
        if isinstance(template, dict) and template:
            self.assertEqual(set(record), set(template), where)
            for key in template:
                self.assert_same_keys(template[key], record[key], f"{where}.{key}")

    def test_record_has_exactly_the_template_keys(self):
        with measure.recorded_run(self.config, "test", self.root) as (_, _, _, record):
            record["phases"]["solve"] = 0.5
        template = json.loads((ROOT / "experiments" / "run-template.json").read_text(encoding="utf-8"))
        self.assertEqual(template["schema_version"], 2)
        [written] = records(self.root)
        self.assert_same_keys(template, written)
        self.assertEqual(written["status"], "completed")
        self.assertEqual(written["measurement"]["boundary"], ["package-0", "core"])

    def test_finish_run_refuses_changed_keys_and_nan(self):
        _, _, _, record = measure.start_run(self.config, "test", self.root)
        record["measurement"]["run"].update(source_kind="unavailable", notes="test")
        for change in ({"extra": 1}, {"environment": {}}):
            with self.assertRaisesRegex(ValueError, "keys differ"):
                measure.finish_run({**record, **change}, "completed", self.root)
        record["measurement"]["setup"]["elapsed_s"] = float("nan")
        with self.assertRaises(ValueError):
            measure.finish_run(record, "completed", self.root)
        self.assertEqual(records(self.root), [])

    def test_finish_run_writes_only_under_root(self):
        repo_ledger = (ROOT / "experiments" / "study-energy.csv").read_bytes()
        repo_records = sorted((ROOT / "experiments").glob("records/*"))
        with measure.recorded_run(self.config, "test", self.root) as (_, _, run_dir, _):
            pass
        self.assertEqual((ROOT / "experiments" / "study-energy.csv").read_bytes(), repo_ledger)
        self.assertEqual(sorted((ROOT / "experiments").glob("records/*")), repo_records)
        self.assertTrue(run_dir.is_relative_to(self.root))
        self.assertEqual(len(records(self.root)), 1)

    def test_temporary_root_gets_the_ledger_header_without_real_rows(self):
        source = make_root(Path(self.enterContext(tempfile.TemporaryDirectory())))
        source_ledger = source / "experiments" / "study-energy.csv"
        with source_ledger.open("a", encoding="utf-8", newline="") as file:
            file.write("real-1,real" + "," * 9 + "\n")
        with mock.patch.object(sys.modules[__name__], "ROOT", source):
            root = make_root(Path(self.enterContext(tempfile.TemporaryDirectory())))
        self.assertEqual(len(ledger(source)), 1)
        self.assertEqual(ledger(root), [])
        header = source_ledger.read_bytes().split(b"\n")[0] + b"\n"
        self.assertEqual((root / "experiments" / "study-energy.csv").read_bytes(), header)

    def test_ledger_rows_have_unique_ids_and_header_is_unchanged(self):
        header = (ROOT / "experiments" / "study-energy.csv").read_text(encoding="utf-8").splitlines()[0]
        for tag in ("test-a", "test-b"):
            with measure.recorded_run(self.config, tag, self.root):
                set_uj(self.powercap, 0, 1500)
        rows = ledger(self.root)
        self.assertEqual((self.root / "experiments" / "study-energy.csv").read_text(encoding="utf-8").splitlines()[0], header)
        self.assertEqual(len(rows), 4)
        self.assertEqual(len({row["entry_id"] for row in rows}), 4)
        self.assertEqual({row["source_kind"] for row in rows}, {"counter"})
        first = records(self.root)[0]
        self.assertEqual(first["study_energy_entry_ids"], [row["entry_id"] for row in rows[:2]])
        self.assertEqual(float(rows[0]["energy_j"]), 500 / 1e6)

    def test_duplicate_entry_id_raises(self):
        _, _, _, record = measure.start_run(self.config, "test", self.root)
        record["measurement"]["run"].update(source_kind="unavailable", notes="test")
        with (self.root / "experiments" / "study-energy.csv").open("a", encoding="utf-8", newline="") as file:
            file.write(f"{record['run_id']}-1,,,,,,,,,,\n")
        with self.assertRaisesRegex(ValueError, "already has entries"):
            measure.finish_run(record, "completed", self.root)
        self.assertEqual(records(self.root), [])

    def test_exception_gives_failed_record(self):
        with self.assertRaisesRegex(ValueError, "boom"):
            with measure.recorded_run(self.config, "test", self.root):
                raise ValueError("boom")
        [record] = records(self.root)
        self.assertEqual(record["status"], "failed")
        self.assertEqual(record["failure_or_stop_reason"], "ValueError: boom")
        self.assertEqual(record["measurement"]["run"]["source_kind"], "counter")

    def test_keyboard_interrupt_gives_stopped_record(self):
        with self.assertRaises(KeyboardInterrupt):
            with measure.recorded_run(self.config, "test", self.root):
                raise KeyboardInterrupt
        [record] = records(self.root)
        self.assertEqual(record["status"], "stopped")
        self.assertEqual(record["failure_or_stop_reason"], "KeyboardInterrupt")

    def test_missing_counter_gives_failed_record_without_counter_values(self):
        config = write_config(self.root, self.powercap, zones=["package-0", "dram"])
        with self.assertRaisesRegex(ValueError, "dram"):
            with measure.recorded_run(config, "test", self.root):
                pass
        [record] = records(self.root)
        self.assertEqual(record["status"], "failed")
        self.assertEqual(record["measurement"]["run"]["source_kind"], "unavailable")
        [row] = ledger(self.root)
        self.assertEqual((row["energy_j"], row["source_kind"]), ("", "unavailable"))
        self.assertIn("dram", row["notes"])

    def test_counter_unreadable_at_window_end_is_not_recorded_as_counter(self):
        with self.assertRaisesRegex(RuntimeError, "counter core"):
            with measure.recorded_run(self.config, "test", self.root):
                set_uj(self.powercap, 1, "garbage")
        [record] = records(self.root)
        text = json.dumps(record)
        self.assertNotIn('"source_kind": "counter"', text)
        self.assertIsNone(record["measurement"]["run"]["energy_j"])
        self.assertEqual([row["source_kind"] for row in ledger(self.root)], ["unavailable"])

    def test_empty_boundary_only_for_kinds_without_energy_claims(self):
        config = write_config(self.root, self.powercap, kind="verification", zones=[])
        with measure.recorded_run(config, "verify", self.root):
            pass
        [record] = records(self.root)
        self.assertEqual(record["status"], "completed")
        self.assertEqual(record["measurement"]["run"]["source_kind"], "unavailable")
        self.assertIn("no energy claim", record["measurement"]["run"]["notes"])
        config = write_config(self.root, self.powercap, kind="trial", zones=[])
        with self.assertRaisesRegex(ValueError, "boundary cannot be empty"):
            with measure.recorded_run(config, "trial", self.root):
                pass
        self.assertEqual(sorted(r["status"] for r in records(self.root)), ["completed", "failed"])


class GitTest(unittest.TestCase):
    def test_failed_git_call_shows_what_git_said(self):
        with self.assertRaisesRegex(RuntimeError, "no-such-ref"):
            measure._git("log", "no-such-ref")


class ThreadsTest(unittest.TestCase):
    def test_fix_threads_sets_variables_torch_and_record(self):
        root = make_root(Path(self.enterContext(tempfile.TemporaryDirectory())))
        config = write_config(root, fake_powercap(root / "powercap", {"package-0": 1000}), zones=["package-0"])
        code = (
            "import json, os, sys\n"
            "from pinn_energy_break_even import measure\n"
            "measure.fix_threads(2)\n"
            "import torch\n"
            # Torch does not always take its thread count from the variables, so scripts call fix_threads again.
            "measure.fix_threads(2)\n"
            "with measure.recorded_run(sys.argv[1], 'threads', sys.argv[2]):\n"
            "    pass\n"
            "before = torch.get_num_threads()\n"
            "measure.fix_threads(3)\n"
            "print(json.dumps([[os.environ[v] for v in measure.THREAD_VARS], before, torch.get_num_threads()]))\n"
        )
        env = {k: v for k, v in os.environ.items() if k not in measure.THREAD_VARS}
        env["PYTHONPATH"] = str(ROOT / "src")
        done = subprocess.run(
            [sys.executable, "-B", "-c", code, str(config), str(root)], env=env, capture_output=True, text=True, timeout=120
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(done.stdout), [["3", "3", "3"], 2, 3])
        [record] = records(root)
        self.assertEqual(
            record["environment"]["threads"],
            {"OMP_NUM_THREADS": 2, "OPENBLAS_NUM_THREADS": 2, "MKL_NUM_THREADS": 2, "torch": 2},
        )


class DeviceTest(unittest.TestCase):
    def test_fix_device_hides_the_gpus_only_for_the_cpu(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("CUDA_VISIBLE_DEVICES", None)
            measure.fix_device("cuda")
            self.assertNotIn("CUDA_VISIBLE_DEVICES", os.environ)
            measure.fix_device("cpu")
            self.assertEqual(os.environ["CUDA_VISIBLE_DEVICES"], "-1")

    def test_adam_on_the_cpu_never_starts_cuda(self):
        # On a machine with an NVIDIA GPU, Adam's step starts CUDA unless fix_device hid the GPU (#1); on CI it cannot.
        code = (
            "from pinn_energy_break_even import measure\n"
            "measure.fix_device('cpu')\n"
            "import torch\n"
            "w = torch.ones(3, requires_grad=True)\n"
            "adam = torch.optim.Adam([w])\n"
            "for _ in range(3):\n"
            "    adam.zero_grad()\n"
            "    (w * w).sum().backward()\n"
            "    adam.step()\n"
            "print(torch.cuda.is_initialized())\n"
        )
        env = {k: v for k, v in os.environ.items() if k != "CUDA_VISIBLE_DEVICES"}
        env["PYTHONPATH"] = str(ROOT / "src")
        done = subprocess.run([sys.executable, "-B", "-c", code], env=env, capture_output=True, text=True, timeout=120)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.strip(), "False")


if __name__ == "__main__":
    unittest.main()
