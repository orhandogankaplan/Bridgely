"""Settings and the paired-phone table, kept as JSON in %APPDATA%\\Bridgely (never in the project folder)."""

from __future__ import annotations

import copy
import json
import os

from . import winapi

DEFAULTS = {
    "lang": "tr",
    "theme": "system",            # system | dark | light
    "port": 47321,
    "download_dir": "",           # empty: Downloads\\Bridgely
    "perms": {"files": True, "clipboard": True, "input": True, "media": True, "power": True, "screen": True,
              "stats": True, "browse": True, "deck": True, "apps": True},
    "deck": None,                 # created on first run in the user's language
    "browse_extra": [],           # more folders the phone may browse
    "auto": {"lock_on_leave": False, "leave_delay": 30, "notify_connect": True, "battery": True,
             "downloads": True, "process": True},
    "notes": [],
    "tour_done": False,
    "close_to_tray": True,
    "sendto": True,
    "tray_tip_shown": False,
    "devices": {},                # sha256(token) -> {id, name, platform, paired, seen}
}


class Settings:
    def __init__(self, folder: str | None = None):
        self.folder = folder or winapi.data_dir()
        os.makedirs(self.folder, exist_ok=True)
        self.path = os.path.join(self.folder, "settings.json")
        self.data = copy.deepcopy(DEFAULTS)
        try:
            with open(self.path, encoding="utf-8") as f:
                loaded = json.load(f)
            for k, v in loaded.items():
                if k in ("perms", "auto") and isinstance(v, dict):
                    self.data[k].update({p: x for p, x in v.items() if p in DEFAULTS[k]})
                elif k in DEFAULTS:
                    self.data[k] = v
        except (OSError, ValueError):
            pass

    def __getitem__(self, k):
        return self.data[k]

    def __setitem__(self, k, v):
        self.data[k] = v
        self.save()

    def save(self) -> None:
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=1)
        os.replace(tmp, self.path)

    def download_dir(self) -> str:
        d = self.data.get("download_dir") or ""
        if not d:
            d = os.path.join(os.path.expanduser("~"), "Downloads", "Bridgely")
        return d
