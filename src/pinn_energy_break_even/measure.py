"""Time and energy windows from the CPU and GPU counters, and the run folder, record and ledger rows.

NumPy, SciPy and torch are not imported here, so scripts can call fix_threads before they load them.
"""

import contextlib
import csv
import datetime
import fnmatch
import hashlib
import json
import math
import os
import platform
import re
import subprocess
import sys
import threading
import time
import tomllib
import traceback
from importlib.metadata import version
from pathlib import Path

from pinn_energy_break_even import machine

RUN_ID = re.compile(r"^\d{8}T\d{6}Z-[a-z0-9-]+$")
THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
# Repository layout under the root that every script passes in (plan Sec. 2.4).
TEMPLATE = Path("experiments", "run-template.json")
LEDGER = Path("experiments", "study-energy.csv")
RECORDS = Path("experiments", "records")
OUTPUTS = Path("outputs")
# Windows "Energy Meter" counter instances for each powercap zone name, so configs name zones the same on both systems.
ENERGY_METER = {"package-0": "RAPL_Package0_PKG", "core": "RAPL_Package0_Core*_CORE"}
# Files of a run folder that let a run cut off by a power loss still get its record.
STARTED, TRACE = "started.json", "power.csv"
# A run writes its trace every poll_s, so a trace this fresh belongs to a run that is still alive.
ALIVE_S = 30
# The trace of the current run; every named window marks its start and end in it.
_trace = None


def fix_threads(n):
    """Set n threads for OpenMP, OpenBLAS and MKL, and for torch if it is already imported.

    Call it before importing numpy, scipy or torch, and again after importing torch: torch does not always read
    the variables (the CI runners kept 1 thread), so only the second call fixes its count.
    """
    for name in THREAD_VARS:
        os.environ[name] = str(n)
    torch = sys.modules.get("torch")
    if torch is not None:
        torch.set_num_threads(n)


def fix_device(device):
    """For a CPU placement, hide the GPUs from CUDA so torch never starts one. Call it before importing torch.

    torch.optim.Adam.step checks the accelerator stream, which starts CUDA whenever a GPU is visible, even when every
    tensor is on the CPU; the idle GPU then moves to a higher power state inside a CPU window. An empty value did not
    hide the GPU on the Windows pilot machine, so the index is -1. NVML reads the GPU without CUDA, so the GPU stays
    in the measurement boundary.
    """
    if device == "cpu":
        os.environ["CUDA_VISIBLE_DEVICES"] = "-1"


def _threads():
    torch = sys.modules.get("torch")
    threads = {name: int(os.environ[name]) if name in os.environ else None for name in THREAD_VARS}
    threads["torch"] = torch.get_num_threads() if torch is not None else None
    return threads


def _read_int(name, path):
    try:
        return int(path.read_text(encoding="ascii"))
    except (OSError, ValueError) as error:
        raise RuntimeError(f"counter {name}: cannot read {path}: {error}") from error


def _read_uj(name, zone):
    value = _read_int(name, zone["energy_uj"]) if "energy_uj" in zone else zone["read"]()
    if value < 0 or (zone["range_uj"] is not None and value > zone["range_uj"]):
        raise ValueError(f"counter {name}: {value} uJ is outside 0 to {zone['range_uj']}")
    return value


def _energy_meter_zone(name, instance):
    """A zone read from the Windows Energy Meter counters matching instance, summed, in uJ.

    The counters hold the Energy Metering Interface totals: 64-bit picowatt-hours from an arbitrary zero, with no
    documented wrap, so the zone has no range and a backwards step is an error.
    """
    import ctypes
    from ctypes import wintypes

    class RawCounter(ctypes.Structure):
        _fields_ = [("CStatus", wintypes.DWORD), ("TimeStamp", wintypes.FILETIME), ("FirstValue", ctypes.c_longlong),
                    ("SecondValue", ctypes.c_longlong), ("MultiCount", wintypes.DWORD)]

    def check(status, call):
        if status:
            raise RuntimeError(f"counter {name}: {call} failed with PDH status {status & 0xFFFFFFFF:#010x}")

    pdh = ctypes.WinDLL("pdh")
    # Expand every instance and match the pattern here: PDH returns a path without a wildcard unchanged, even when
    # no such instance exists.
    size = wintypes.DWORD(0)
    pdh.PdhExpandWildCardPathW(None, "\\Energy Meter(*)\\Energy", None, ctypes.byref(size), 0)
    found = ctypes.create_unicode_buffer(max(size.value, 1))
    status = pdh.PdhExpandWildCardPathW(None, "\\Energy Meter(*)\\Energy", found, ctypes.byref(size), 0)
    listed = [p for p in found[: size.value].split("\0") if p] if status == 0 else []
    paths = [p for p in listed if fnmatch.fnmatchcase(p.rsplit("(", 1)[1].split(")", 1)[0], instance)]
    if not paths:
        raise ValueError(f"Energy Meter counter {instance} for zone {name} not found")
    query = wintypes.HANDLE()
    check(pdh.PdhOpenQueryW(None, None, ctypes.byref(query)), "PdhOpenQueryW")
    handles = []
    for counter_path in paths:
        handles.append(wintypes.HANDLE())
        check(pdh.PdhAddEnglishCounterW(query, counter_path, None, ctypes.byref(handles[-1])), "PdhAddEnglishCounterW")

    def read():
        check(pdh.PdhCollectQueryData(query), "PdhCollectQueryData")
        total_pwh = 0
        for handle in handles:
            raw = RawCounter()
            check(pdh.PdhGetRawCounterValue(handle, None, ctypes.byref(raw)), "PdhGetRawCounterValue")
            # 0 and 1 are PDH_CSTATUS_VALID_DATA and PDH_CSTATUS_NEW_DATA.
            if raw.CStatus not in (0, 1):
                raise RuntimeError(f"counter {name}: PDH counter status {raw.CStatus:#010x}")
            total_pwh += raw.FirstValue
        # 1 pWh = 3.6e-9 J = 3.6e-3 uJ.
        return total_pwh * 36 // 10_000

    return {"read": read, "range_uj": None}


def _open_gpu(index):
    import pynvml

    pynvml.nvmlInit()
    try:
        return pynvml, pynvml.nvmlDeviceGetHandleByIndex(index)
    except BaseException:
        pynvml.nvmlShutdown()
        raise


def _sync_gpu():
    torch = sys.modules.get("torch")
    if torch is not None and torch.cuda.is_initialized():
        torch.cuda.synchronize()


def counters(cfg):
    """Find the zones named in cfg["measure"] and the GPU, check that each reads, and return them.

    counter_source "powercap" (the default) finds zones by name under powercap_root on Linux; "windows-energy-meter"
    reads the same zone names from the Windows Energy Meter counters (ENERGY_METER).
    """
    m = cfg["measure"]
    if not (math.isfinite(m["poll_s"]) and m["poll_s"] > 0):
        raise ValueError(f"poll_s must be positive and finite, got {m['poll_s']}")
    kind = cfg["run"]["kind"]
    if not m["zones"] and not m["gpu"] and kind not in m["no_energy_claim_kinds"]:
        raise ValueError(f"run kind {kind} makes energy claims, so its boundary cannot be empty")
    source = m.get("counter_source", "powercap")
    if source not in ("powercap", "windows-energy-meter"):
        raise ValueError(f"unknown counter_source {source}")
    zones = {}
    for name in m["zones"]:
        if source == "windows-energy-meter":
            if name not in ENERGY_METER:
                raise ValueError(f"zone {name} has no Energy Meter counter; known zones: {sorted(ENERGY_METER)}")
            zones[name] = _energy_meter_zone(name, ENERGY_METER[name])
        else:
            names = Path(m["powercap_root"]).glob("*/name")
            found = [p.parent for p in names if p.read_text(encoding="ascii").strip() == name]
            if len(found) != 1:
                raise ValueError(f"powercap zone {name} found {len(found)} times under {m['powercap_root']}")
            zone = found[0]
            zones[name] = {"energy_uj": zone / "energy_uj", "range_uj": _read_int(name, zone / "max_energy_range_uj")}
        _read_uj(name, zones[name])
    gpu = None
    if m["gpu"]:
        name = f"gpu-{m['gpu_index']}"
        try:
            nvml, handle = _open_gpu(m["gpu_index"])
            try:
                nvml.nvmlDeviceGetTotalEnergyConsumption(handle)
                gpu = {
                    "name": name,
                    "index": m["gpu_index"],
                    "model": nvml.nvmlDeviceGetName(handle),
                    "driver": nvml.nvmlSystemGetDriverVersion(),
                    "power_limit_w": nvml.nvmlDeviceGetPowerManagementLimit(handle) / 1e3,
                }
            finally:
                nvml.nvmlShutdown()
        except Exception as error:
            raise RuntimeError(f"counter {name}: {error}") from error
    return {"zones": zones, "gpu": gpu, "poll_s": m["poll_s"], "source": source}


class Trace:
    """power.csv of a run: one row per poll with the time in s and the energy in J per counter since the run started.

    A row with an event has no energy: it marks where a named window starts or ends on the same clock.
    """

    def __init__(self, path, names):
        self.names, self.lock, self.rows, self.start_s = names, threading.Lock(), 0, time.perf_counter()
        self.file = path.open("w", encoding="utf-8", newline="")
        self.write(["elapsed_s", *names, "event"])

    def write(self, row):
        with self.lock:
            csv.writer(self.file, lineterminator="\n").writerow(row)
            self.file.flush()
            # Every tenth row reaches the disk, so a power loss costs at most ten polls of the trace.
            if self.rows % 10 == 0:
                os.fsync(self.file.fileno())
            self.rows += 1

    def poll(self, energy_j):
        self.write([f"{time.perf_counter() - self.start_s:.3f}", *(energy_j[n] for n in self.names), ""])

    def mark(self, event):
        self.write([f"{time.perf_counter() - self.start_s:.6f}", *([""] * len(self.names)), event])


class Meter:
    """One timed window over the counters c: elapsed_s in s and energy_j in J per counter.

    name marks the window in the run's trace. on_poll, if given, gets the energy so far at every poll.
    """

    def __init__(self, c, name=None, on_poll=None):
        self.c, self.name, self.on_poll = c, name, on_poll
        self.elapsed_s = self.energy_j = self.source_kind = None

    def __enter__(self):
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._error = None
        self._nvml = None
        if self.c["gpu"]:
            self._nvml, self._handle = _open_gpu(self.c["gpu"]["index"])
        if self.name and _trace:
            _trace.mark(f"{self.name} start")
        try:
            _sync_gpu()
            self._start_s = time.perf_counter()
            self._last_uj = {name: _read_uj(name, zone) for name, zone in self.c["zones"].items()}
            self._total_uj = dict.fromkeys(self._last_uj, 0)
            if self._nvml:
                self._start_mj = self._nvml.nvmlDeviceGetTotalEnergyConsumption(self._handle)
        except BaseException:
            if self._nvml:
                self._nvml.nvmlShutdown()
            raise
        # RAPL counters wrap; polling more often than the wrap period counts every wrap.
        self._thread = threading.Thread(target=self._poll, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *exc_info):
        try:
            _sync_gpu()
            end_s = time.perf_counter()
            energy_j = self.read()
        finally:
            self._stop.set()
            self._thread.join()
            if self._nvml:
                self._nvml.nvmlShutdown()
        if self.name and _trace:
            _trace.mark(f"{self.name} end")
        if self._error is not None:
            raise self._error
        self.elapsed_s = end_s - self._start_s
        self.energy_j = energy_j or None
        self.source_kind = "counter" if energy_j else "unavailable"

    def read(self):
        """Energy in J per counter from the start of the window until now."""
        with self._lock:
            for name, zone in self.c["zones"].items():
                value = _read_uj(name, zone)
                last = self._last_uj[name]
                if value < last and zone["range_uj"] is None:
                    raise ValueError(f"counter {name} went back by {last - value} uJ")
                self._total_uj[name] += value - last if value >= last else zone["range_uj"] - last + value
                self._last_uj[name] = value
            energy_j = {name: uj / 1e6 for name, uj in self._total_uj.items()}
        if self._nvml:
            mj = self._nvml.nvmlDeviceGetTotalEnergyConsumption(self._handle) - self._start_mj
            if mj < 0:
                raise ValueError(f"counter {self.c['gpu']['name']} went back by {-mj} mJ")
            energy_j[self.c["gpu"]["name"]] = mj / 1e3
        return energy_j

    def _poll(self):
        try:
            while not self._stop.wait(self.c["poll_s"]):
                energy_j = self.read()
                if self.on_poll:
                    self.on_poll(energy_j)
        except Exception as error:
            self._error = error

    def result(self):
        """Record fields of the closed window: energy_j (J per counter), elapsed_s (s), source_kind."""
        return {"energy_j": self.energy_j, "elapsed_s": self.elapsed_s, "source_kind": self.source_kind}


def idle_power(c, seconds):
    """Mean power in W per counter over an idle window of the given seconds."""
    with Meter(c, "idle") as m:
        time.sleep(seconds)
    return {name: energy / m.elapsed_s for name, energy in m.energy_j.items()}


def gpu_users(c):
    """Names of the other programs that the driver lists on the GPU of c, or [] when it does not say."""
    if not c["gpu"]:
        return []
    nvml, handle = _open_gpu(c["gpu"]["index"])
    try:
        found = [*nvml.nvmlDeviceGetComputeRunningProcesses(handle), *nvml.nvmlDeviceGetGraphicsRunningProcesses(handle)]
        names = {os.path.basename(str(nvml.nvmlSystemGetProcessName(p.pid)).replace("\\", "/")) for p in found
                 if p.pid != os.getpid()}
        return sorted(names)
    except nvml.NVMLError:
        return []
    finally:
        nvml.nvmlShutdown()


def wait_until_quiet(c, m):
    """Wait until other programs leave the counters alone, from the [measure] table m; returns a warning or None.

    Reads idle windows of quiet_window_s until every counter in quiet_w is at or below its limit in W, for quiet_wait_s
    at most. It runs before the metered window of a run, so the wait is in no cost and no result can influence it.
    """
    begin = time.perf_counter()
    while True:
        power_w = idle_power(c, m["quiet_window_s"])
        if all(power_w[name] <= limit for name, limit in m["quiet_w"].items()):
            return None
        if time.perf_counter() - begin >= m["quiet_wait_s"]:
            busy = ", ".join(f"{name} at {power_w[name]:.1f} W (limit {limit})" for name, limit in m["quiet_w"].items())
            return f"not quiet after {m['quiet_wait_s']} s: {busy}; programs on the GPU: {gpu_users(c)}"


@contextlib.contextmanager
def reserved_gpu(index):
    """Ask the driver to let one compute process at a time use this GPU, and give the GPU back at the end.

    Yields None when the driver agreed, otherwise its reason. NVIDIA documents that the mode does not survive a reboot. It
    limits compute contexts such as CUDA, and we found no statement that it stops programs that draw on the screen.
    Windows drivers for GeForce cards may refuse it, so wait_until_quiet is needed in any case.
    """
    nvml, handle = _open_gpu(index)
    refused = None
    try:
        try:
            nvml.nvmlDeviceSetComputeMode(handle, nvml.NVML_COMPUTEMODE_EXCLUSIVE_PROCESS)
        except nvml.NVMLError as error:
            refused = str(error)
        yield refused
    finally:
        if refused is None:
            # Always the default, because a killed run may have left the exclusive mode behind.
            nvml.nvmlDeviceSetComputeMode(handle, nvml.NVML_COMPUTEMODE_DEFAULT)
        nvml.nvmlShutdown()


def _git(*args):
    folder = str(Path(__file__).parent)
    done = subprocess.run(["git", "--no-optional-locks", "-C", folder, *args], capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(f"git {args[0]} exited with {done.returncode}: {done.stderr.strip()}")
    return done.stdout.strip()


def _utc_now():
    return datetime.datetime.now(datetime.timezone.utc)


def start_run(config_path, tag, root):
    """Parse the config, fill a record from the template and make outputs/<run-id>/ under root.

    Returns (cfg, cfg_sha256, run_dir, record). The run folder is made last and never reused.
    """
    root = Path(root)
    data = Path(config_path).read_bytes()
    cfg = tomllib.loads(data.decode("utf-8"))
    started = _utc_now()
    run_id = f"{started:%Y%m%dT%H%M%SZ}-{tag}"
    if not RUN_ID.fullmatch(run_id):
        raise ValueError(f"tag {tag!r} must use only a-z, 0-9 and -")
    record = json.loads((root / TEMPLATE).read_text(encoding="utf-8"))
    record.update(
        is_template=False,
        run_id=run_id,
        status="running",
        started_at_utc=f"{started:%Y-%m-%dT%H:%M:%SZ}",
        git_commit=_git("rev-parse", "HEAD"),
        working_tree_dirty=bool(_git("status", "--porcelain")),
        config_path=Path(config_path).resolve().relative_to(root.resolve()).as_posix(),
        config_sha256=hashlib.sha256(data).hexdigest(),
        run_kind=cfg["run"]["kind"],
    )
    # The protocol version is the last commit that changed the protocol file, so analyze.py can tell protocols apart.
    protocol_commit = _git("log", "-1", "--format=%H", "--", f":(top){record['protocol']['path']}")
    if not protocol_commit:
        raise ValueError(f"no commit changed the protocol file {record['protocol']['path']}")
    record["protocol"]["commit"] = protocol_commit
    record["environment"].update(
        python=platform.python_version(),
        os=platform.platform(),
        pytorch=version("torch"),
        scipy=version("scipy"),
        numpy=version("numpy"),
        pyamg=version("pyamg"),
        nvidia_ml_py=version("nvidia-ml-py"),
        threads=_threads(),
        cpu=machine.cpu(),
        memory=machine.memory(),
        power_plan=machine.power_plan(),
    )
    record["protocol"].update(cfg.get("protocol", {}))
    run_dir = root / OUTPUTS / run_id
    run_dir.mkdir(parents=True, exist_ok=False)
    return cfg, record["config_sha256"], run_dir, record


def _check_keys(template, record, where):
    if isinstance(template, dict) and template:
        if not isinstance(record, dict) or record.keys() != template.keys():
            raise ValueError(f"{where}: keys differ from {TEMPLATE.as_posix()}")
        for key, value in template.items():
            _check_keys(value, record[key], f"{where}.{key}")


def _ledger_rows(record):
    """One study-energy.csv row per counter of the run window of a record."""
    run_id = record["run_id"]
    window = record["measurement"]["run"]
    if window["source_kind"] == "counter":
        kind, readings = "counter", window["energy_j"].items()
        notes = "rows of one overlap_group share one window; zones can nest, for example core inside package-0"
    else:
        kind, readings, notes = "unavailable", [("", "")], window["notes"]
    return [
        {
            "entry_id": f"{run_id}-{i}",
            "run_id": run_id,
            "started_at_utc": record["started_at_utc"],
            "ended_at_utc": record["ended_at_utc"],
            "activity": f"{record['run_kind']} run",
            "energy_j": energy,
            "source_kind": kind,
            "measurement_boundary": name,
            "overlap_group": run_id,
            "record_path": (RECORDS / f"{run_id}.json").as_posix(),
            "notes": notes,
        }
        for i, (name, energy) in enumerate(readings, start=1)
    ]


def _save(path, text, part):
    """Write a text file that appears whole or not at all, also after a power loss; part is the name used until then."""
    with part.open("w", encoding="utf-8", newline="") as file:
        file.write(text)
        file.flush()
        os.fsync(file.fileno())
    os.replace(part, path)


def finish_run(record, status, root, ended=None):
    """Write experiments/records/<run-id>.json under root and add one ledger row per counter of the run window.

    The run's own files reach the disk first and the record appears whole or not at all, so after a power loss a
    completed record never names a lost file.
    """
    root = Path(root)
    if status not in ("completed", "failed", "stopped"):
        raise ValueError(f"unknown status {status}")
    record.update(status=status, ended_at_utc=f"{ended or _utc_now():%Y-%m-%dT%H:%M:%SZ}")
    _check_keys(json.loads((root / TEMPLATE).read_text(encoding="utf-8")), record, "record")
    run_id, rows = record["run_id"], _ledger_rows(record)
    run_dir, path = root / OUTPUTS / run_id, root / RECORDS / f"{run_id}.json"
    record["study_energy_entry_ids"] = [row["entry_id"] for row in rows]
    text = json.dumps(record, indent=2, allow_nan=False) + "\n"
    with (root / LEDGER).open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        used = {row["entry_id"] for row in reader}
        header = reader.fieldnames
    if set(header) != set(rows[0]):
        raise ValueError(f"{LEDGER.as_posix()} header {header} does not match the ledger columns")
    if used & set(record["study_energy_entry_ids"]):
        raise ValueError(f"ledger already has entries for run {run_id}")
    if path.exists():
        raise FileExistsError(f"{path} exists already")
    path.parent.mkdir(parents=True, exist_ok=True)
    run_dir.mkdir(parents=True, exist_ok=True)
    for file_path in filter(Path.is_file, run_dir.iterdir()):
        with file_path.open("rb+") as file:
            os.fsync(file.fileno())
    _save(path, text, run_dir / "record.tmp")
    (run_dir / STARTED).unlink(missing_ok=True)
    append_ledger(record, root)


def append_ledger(record, root):
    """Add the ledger rows of a record and wait until they are on the disk."""
    path = Path(root) / LEDGER
    with path.open(encoding="utf-8", newline="") as file:
        header = csv.DictReader(file).fieldnames
    with path.open("a", encoding="utf-8", newline="") as file:
        csv.DictWriter(file, header, lineterminator="\n").writerows(_ledger_rows(record))
        file.flush()
        os.fsync(file.fileno())


def close_interrupted(root):
    """Write a stopped record for every run that was cut off (power loss, restart, killed process); returns their IDs.

    Its energy and time are those of the last trace row, so up to ten polls are missing.
    """
    root, closed = Path(root), []
    for started in sorted((root / OUTPUTS).glob(f"*/{STARTED}")):
        run_dir = started.parent
        if (root / RECORDS / f"{run_dir.name}.json").exists():
            continue
        trace = run_dir / TRACE
        # On Windows a file written just now can be some ms ahead of time.time(), so only a time far ahead (a clock that
        # was set back) counts as old.
        if abs(time.time() - max(p.stat().st_mtime for p in run_dir.iterdir())) < ALIVE_S:
            raise RuntimeError(f"run {run_dir.name} wrote to its folder in the last {ALIVE_S} s, so it may still be "
                               "alive. Wait for it, or end its process and try again")
        record = json.loads(started.read_text(encoding="utf-8"))
        names, last = record["measurement"]["boundary"], None
        # A power loss can leave zero bytes or half a row at the end of the trace.
        text = trace.read_text(encoding="utf-8", errors="replace").replace("\0", "") if trace.is_file() else ""
        for row in csv.reader(text.splitlines()[1:]):
            if len(row) == len(names) + 2 and row[-1] == "":
                last = row
        window = record["measurement"]["run"]
        note = "cut off: the values are those of the last row of power.csv"
        if last and names:
            energy_j = {n: float(v) for n, v in zip(names, last[1:-1])}
            window.update(energy_j=energy_j, elapsed_s=float(last[0]), source_kind="counter", notes=note)
        else:
            window.update(source_kind="unavailable", notes="cut off before the first row of power.csv")
        if text:
            record["measurement"].update(power_trace_path=trace.relative_to(root).as_posix(),
                                         power_trace_sha256=hashlib.sha256(trace.read_bytes()).hexdigest())
        record["failure_or_stop_reason"] = "interrupted: the process ended without a record (power loss, restart or kill)"
        begun = datetime.datetime.strptime(record["started_at_utc"], "%Y-%m-%dT%H:%M:%SZ")
        finish_run(record, "stopped", root, begun + datetime.timedelta(seconds=float(last[0]) if last else 0.0))
        closed.append(run_dir.name)
    return closed


@contextlib.contextmanager
def recorded_run(config_path, tag, root):
    """Run the body as one metered run and write its record and ledger rows as completed, failed or stopped."""
    global _trace
    cfg, cfg_sha256, run_dir, record = start_run(config_path, tag, root)
    status = "completed"
    meter = None
    try:
        c = counters(cfg)
        record["measurement"]["boundary"] = [*c["zones"], *([c["gpu"]["name"]] if c["gpu"] else [])]
        record["measurement"]["sampling_interval_s"] = c["poll_s"]
        tools = ([c["source"]] if c["zones"] else []) + (["nvml"] if c["gpu"] else [])
        record["environment"]["measurement_tool"] = ", ".join(tools) or None
        if c["gpu"]:
            record["environment"].update(
                gpu=c["gpu"]["model"], gpu_driver=c["gpu"]["driver"], gpu_power_limit_w=c["gpu"]["power_limit_w"]
            )
        if "quiet_w" in cfg["measure"]:
            if warning := wait_until_quiet(c, cfg["measure"]):
                record["warnings"].append(warning)
        # From here on, close_interrupted can write the record of a run that never gets to its end.
        _save(run_dir / STARTED, json.dumps(record, indent=2) + "\n", run_dir / "started.tmp")
        _trace = Trace(run_dir / TRACE, record["measurement"]["boundary"])
        meter = Meter(c, on_poll=_trace.poll)
        with meter:
            yield cfg, cfg_sha256, run_dir, record
    except BaseException as error:
        status = "stopped" if isinstance(error, KeyboardInterrupt) else "failed"
        record["failure_or_stop_reason"] = traceback.format_exception_only(error)[-1].strip()
        raise
    finally:
        window = record["measurement"]["run"]
        if meter is not None and meter.elapsed_s is not None:
            window.update(meter.result())
            if window["source_kind"] == "unavailable":
                window["notes"] = f"run kind {record['run_kind']} makes no energy claim and has no counters"
        else:
            window.update(source_kind="unavailable", notes=f"not measured: {record['failure_or_stop_reason']}")
        if _trace:
            if window["energy_j"]:
                _trace.poll(window["energy_j"])
            _trace.file.close()
            _trace = None
            path = run_dir / TRACE
            record["measurement"].update(power_trace_path=path.relative_to(root).as_posix(),
                                         power_trace_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        finish_run(record, status, root)
