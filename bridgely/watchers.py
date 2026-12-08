"""Things on the PC worth telling the phone about: battery, finished downloads, a program closing.
Also the process list the phone shows (and may close a program from)."""

from __future__ import annotations

import os
import time

try:
    import psutil
except ImportError:
    psutil = None

PARTIAL = (".crdownload", ".part", ".partial", ".tmp", ".download", ".opdownload")


class Watchers:
    def __init__(self, notify, options):
        """notify(kind, title, body); options() -> dict of switches from settings."""
        self.notify, self.options = notify, options
        self.watched: dict[int, str] = {}  # pid -> name
        self._battery_low = False
        self._battery_full = False
        self.downloads = os.path.join(os.path.expanduser("~"), "Downloads")
        self._seen = self._listing()

    def _listing(self) -> dict[str, float]:
        out = {}
        try:
            with os.scandir(self.downloads) as it:
                for e in it:
                    if e.is_file():
                        out[e.name] = e.stat().st_mtime
        except OSError:
            pass
        return out

    def tick(self) -> None:
        opt = self.options()
        if psutil:
            self._battery(opt)
            self._processes()
        if opt.get("downloads", True):
            self._downloads()

    def _battery(self, opt):
        try:
            b = psutil.sensors_battery()
        except Exception:
            b = None
        if b is None:
            return
        if opt.get("battery", True):
            if b.percent <= 20 and not b.power_plugged and not self._battery_low:
                self._battery_low = True
                self.notify("battery", "battery_low", f"{round(b.percent)}%")
            if b.power_plugged or b.percent > 25:
                self._battery_low = False
            if b.power_plugged and b.percent >= 100 and not self._battery_full:
                self._battery_full = True
                self.notify("battery", "battery_full", "100%")
            if not b.power_plugged:
                self._battery_full = False

    def _processes(self):
        for pid, name in list(self.watched.items()):
            if not psutil.pid_exists(pid):
                del self.watched[pid]
                self.notify("process", "process_ended", name)

    def _downloads(self):
        now = self._listing()
        for name, mtime in now.items():
            if name in self._seen or name.lower().endswith(PARTIAL) or name.startswith((".", "~")):
                continue
            if time.time() - mtime < 1.5:  # still being written
                continue
            self._seen[name] = mtime
            self.notify("download", "download_done", name)
        for name in list(self._seen):
            if name not in now:
                del self._seen[name]

    # ------------------------------------------------------------------ processes for the phone
    def process_list(self, limit: int = 40) -> list[dict]:
        if not psutil:
            return []
        groups: dict[str, dict] = {}
        for p in psutil.process_iter(["pid", "name", "memory_info", "cpu_percent", "username"]):
            try:
                info = p.info
                if not info.get("username"):  # system processes: not the phone's business
                    continue
                name = info["name"] or "?"
                g = groups.setdefault(name.lower(), {"name": os.path.splitext(name)[0], "pids": [], "mem": 0, "cpu": 0.0})
                g["pids"].append(info["pid"])
                g["mem"] += info["memory_info"].rss if info.get("memory_info") else 0
                g["cpu"] += info.get("cpu_percent") or 0.0
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        skip = {"svchost", "conhost", "runtimebroker", "dllhost", "sihost", "taskhostw", "ctfmon", "fontdrvhost",
                "searchhost", "startmenuexperiencehost", "shellexperiencehost", "textinputhost", "smartscreen",
                "applicationframehost", "securityhealthsystray", "backgroundtaskhost", "dwm", "explorer",
                "widgets", "widgetservice", "crashpad_handler", "useroobebroker", "lockapp", "systemsettings"}
        rows = [g for k, g in groups.items() if os.path.splitext(k)[0] not in skip]
        rows.sort(key=lambda g: -g["mem"])
        cores = psutil.cpu_count() or 1
        return [{"name": g["name"], "pid": g["pids"][0], "count": len(g["pids"]), "mem": g["mem"],
                 "cpu": round(g["cpu"] / cores, 1), "watched": any(p in self.watched for p in g["pids"])}
                for g in rows[:limit]]

    def watch(self, pid: int, on: bool) -> bool:
        if not psutil or not psutil.pid_exists(pid):
            return False
        if on:
            try:
                self.watched[pid] = os.path.splitext(psutil.Process(pid).name())[0]
            except psutil.Error:
                return False
        else:
            self.watched.pop(pid, None)
        return True

    @staticmethod
    def close(pid: int) -> bool:
        """Close every process of that program, politely first."""
        if not psutil:
            return False
        try:
            name = psutil.Process(pid).name()
        except psutil.Error:
            return False
        procs = [p for p in psutil.process_iter(["name"]) if p.info.get("name") == name]
        for p in procs:
            try:
                p.terminate()
            except psutil.Error:
                pass
        gone, alive = psutil.wait_procs(procs, timeout=3)
        for p in alive:
            try:
                p.kill()
            except psutil.Error:
                pass
        return True
