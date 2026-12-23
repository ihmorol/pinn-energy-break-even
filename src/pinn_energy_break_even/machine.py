"""Facts about the PC that every run record names: CPU, memory and the Windows power plan."""

import ctypes
import os
import platform
import subprocess
import sys
from pathlib import Path


def cpu():
    """The CPU's product name, or None when the system does not give one."""
    if sys.platform == "win32":
        import winreg

        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
            return winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
    info = Path("/proc/cpuinfo")
    lines = info.read_text(encoding="utf-8").splitlines() if info.is_file() else []
    return next((line.split(":", 1)[1].strip() for line in lines if line.startswith("model name")), None) or (
        platform.processor() or None)


def memory():
    """Installed memory that the system can use, as text in GiB."""
    if sys.platform == "win32":
        class Status(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                (name, ctypes.c_ulonglong) for name in ("total", "free", "page", "page_free", "virtual", "virtual_free", "extended")
            ]

        status = Status(length=ctypes.sizeof(Status))
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            raise ctypes.WinError()
        total = status.total
    else:
        total = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    return f"{total / 2**30:.1f} GiB"


def power_plan():
    """The active Windows power plan as powercfg prints it, or None on another system."""
    if sys.platform != "win32":
        return None
    done = subprocess.run(["powercfg", "/getactivescheme"], capture_output=True, text=True, errors="replace")
    return done.stdout.strip() or None
