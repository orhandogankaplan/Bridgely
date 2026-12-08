"""Live PC status for the phone: CPU, memory, disk, battery, network speed, uptime."""

from __future__ import annotations

import os
import socket
import time

try:
    import psutil
except ImportError:  # the app still runs, the status page just shows less
    psutil = None


class Stats:
    def __init__(self):
        self._net = None
        if psutil:
            psutil.cpu_percent(None)  # first call primes the counter

    def read(self) -> dict:
        out = {"host": socket.gethostname(), "ts": time.time()}
        if not psutil:
            return out
        out["cpu"] = round(psutil.cpu_percent(None), 1)
        out["cores"] = psutil.cpu_count() or 0
        vm = psutil.virtual_memory()
        out["ram"] = round(vm.percent, 1)
        out["ram_used"] = vm.used
        out["ram_total"] = vm.total
        try:
            root = os.environ.get("SystemDrive", "C:") + "\\" if os.name == "nt" else "/"
            du = psutil.disk_usage(root)
            out["disk"] = round(du.percent, 1)
            out["disk_free"] = du.free
            out["disk_total"] = du.total
        except OSError:
            pass
        try:
            b = psutil.sensors_battery()
        except Exception:
            b = None
        if b is not None:
            out["battery"] = round(b.percent)
            out["plugged"] = bool(b.power_plugged)
        n = psutil.net_io_counters()
        now = time.time()
        if self._net:
            t0, s0, r0 = self._net
            dt = max(0.2, now - t0)
            out["up"] = max(0, int((n.bytes_sent - s0) / dt))
            out["down"] = max(0, int((n.bytes_recv - r0) / dt))
        self._net = (now, n.bytes_sent, n.bytes_recv)
        out["uptime"] = int(now - psutil.boot_time())
        return out
