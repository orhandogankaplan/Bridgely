"""Shortcut deck: pages of buttons the phone presses, each running a short list of actions on the PC.

The deck is plain JSON. The phone may edit it, but it may not invent `command` actions (shell
commands): those can only be written on the PC and are kept as they were when a phone saves.
"""

from __future__ import annotations

import copy
import json
import os
import secrets
import subprocess
import sys
import threading
import time

ICONS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web", "deck_icons.json")
try:
    with open(ICONS_PATH, encoding="utf-8") as _f:
        ICONS: dict[str, str] = json.load(_f)
except (OSError, ValueError):
    ICONS = {}

COLORS = ["#0a84ff", "#30d158", "#ff9f0a", "#ff453a", "#bf5af2", "#ff375f", "#64d2ff", "#8e8e93", "#ffd60a",
          "#2c2c2e"]
ACTION_TYPES = ("keys", "text", "open", "app", "media", "power", "clip", "wait", "command")
MEDIA_KEYS = ("play", "next", "prev", "stop", "volup", "voldown", "mute")
POWER_KEYS = ("lock", "monitor")
MAX_PAGES, MAX_BUTTONS, MAX_ACTIONS = 12, 48, 20


def _id() -> str:
    return secrets.token_hex(4)


def _b(label, icon, color, *actions) -> dict:
    return {"id": _id(), "label": label, "icon": icon, "color": color, "actions": list(actions)}


def keys(*k) -> dict:
    return {"type": "keys", "keys": list(k)}


def default_deck(lang: str = "tr") -> dict:
    tr = lang == "tr"
    L = (lambda t, e: t if tr else e)
    blue, green, orange, red, purple, pink, cyan, gray = COLORS[:8]
    return {"pages": [
        {"id": _id(), "name": L("Genel", "General"), "buttons": [
            _b(L("Kopyala", "Copy"), "copy", blue, keys("ctrl", "c")),
            _b(L("Yapıştır", "Paste"), "paste", blue, keys("ctrl", "v")),
            _b(L("Kes", "Cut"), "cut", blue, keys("ctrl", "x")),
            _b(L("Geri al", "Undo"), "undo", gray, keys("ctrl", "z")),
            _b(L("Yinele", "Redo"), "redo", gray, keys("ctrl", "y")),
            _b(L("Tümünü seç", "Select all"), "check", gray, keys("ctrl", "a")),
            _b(L("Kaydet", "Save"), "save", green, keys("ctrl", "s")),
            _b(L("Bul", "Find"), "search", gray, keys("ctrl", "f")),
            _b(L("Ekran alıntısı", "Snip"), "snip", purple, keys("win", "shift", "s")),
            _b(L("Masaüstü", "Desktop"), "desktop", cyan, keys("win", "d")),
            _b(L("Pencere değiştir", "Switch window"), "switch", cyan, keys("alt", "tab")),
            _b(L("Görev Yöneticisi", "Task Manager"), "chart", orange, keys("ctrl", "shift", "esc")),
            _b(L("Kilitle", "Lock"), "lock", red, {"type": "power", "key": "lock"}),
            _b(L("Sessiz", "Mute"), "mute", pink, {"type": "media", "key": "mute"}),
            _b(L("Emoji", "Emoji"), "heart", pink, keys("win", ".")),
        ]},
        {"id": _id(), "name": L("Tarayıcı", "Browser"), "buttons": [
            _b(L("Yeni sekme", "New tab"), "tab", blue, keys("ctrl", "t")),
            _b(L("Sekmeyi kapat", "Close tab"), "close", red, keys("ctrl", "w")),
            _b(L("Kapanan sekme", "Reopen tab"), "undo", orange, keys("ctrl", "shift", "t")),
            _b(L("Yenile", "Refresh"), "refresh", green, keys("f5")),
            _b(L("Geri", "Back"), "left", gray, keys("alt", "left")),
            _b(L("İleri", "Forward"), "right", gray, keys("alt", "right")),
            _b(L("Sonraki sekme", "Next tab"), "next", cyan, keys("ctrl", "tab")),
            _b(L("Tam ekran", "Full screen"), "desktop", purple, keys("f11")),
            _b("YouTube", "video", red, {"type": "open", "target": "https://www.youtube.com"}),
        ]},
        {"id": _id(), "name": L("Uygulamalar", "Apps"), "buttons": [
            _b(L("Dosya Gezgini", "File Explorer"), "folder", orange, keys("win", "e")),
            _b(L("Hesap makinesi", "Calculator"), "calc", gray, {"type": "open", "target": "calc"}),
            _b(L("Not Defteri", "Notepad"), "note", blue, {"type": "open", "target": "notepad"}),
            _b(L("Ayarlar", "Settings"), "settings", gray, {"type": "open", "target": "ms-settings:"}),
            _b(L("Terminal", "Terminal"), "terminal", gray, {"type": "open", "target": "wt"}),
            _b(L("Ses ayarları", "Sound settings"), "volup", pink, {"type": "open", "target": "ms-settings:sound"}),
        ]},
        {"id": _id(), "name": L("Toplantı", "Meeting"), "buttons": [
            _b(L("Teams mikrofon", "Teams mic"), "mic", purple, keys("ctrl", "shift", "m")),
            _b(L("Teams kamera", "Teams camera"), "camera", purple, keys("ctrl", "shift", "o")),
            _b(L("Zoom mikrofon", "Zoom mic"), "mic", blue, keys("alt", "a")),
            _b(L("Zoom kamera", "Zoom camera"), "camera", blue, keys("alt", "v")),
            _b(L("Discord sessiz", "Discord mute"), "micoff", cyan, keys("ctrl", "shift", "m")),
            _b(L("Meet mikrofon", "Meet mic"), "mic", green, keys("ctrl", "d")),
            _b(L("Meet kamera", "Meet camera"), "camera", green, keys("ctrl", "e")),
            _b(L("Ekranı kapat", "Display off"), "moon", gray, {"type": "power", "key": "monitor"}),
        ]},
    ]}


def _clean_action(a: dict, known_commands: set[str]) -> dict | None:
    t = a.get("type")
    if t not in ACTION_TYPES:
        return None
    if t == "keys":
        ks = [str(k).lower()[:12] for k in a.get("keys", [])][:5]
        return {"type": t, "keys": ks} if ks else None
    if t in ("text", "clip"):
        return {"type": t, "text": str(a.get("text", ""))[:5000]}
    if t == "open":
        target = str(a.get("target", "")).strip()[:2000]
        return {"type": t, "target": target} if target else None
    if t == "app":
        return {"type": t, "app": str(a.get("app", ""))[:64], "name": str(a.get("name", ""))[:80]}
    if t == "media":
        k = a.get("key")
        return {"type": t, "key": k} if k in MEDIA_KEYS else None
    if t == "power":
        k = a.get("key")
        return {"type": t, "key": k} if k in POWER_KEYS else None
    if t == "wait":
        try:
            return {"type": t, "ms": max(0, min(10000, int(a.get("ms", 300))))}
        except (TypeError, ValueError):
            return None
    if t == "command":
        cmd = str(a.get("cmd", ""))
        return {"type": t, "cmd": cmd} if cmd in known_commands else None
    return None


def commands_in(deck: dict) -> set[str]:
    return {a.get("cmd", "") for p in deck.get("pages", []) for b in p.get("buttons", [])
            for a in b.get("actions", []) if a.get("type") == "command"}


def sanitize(deck: dict, current: dict | None = None, allow_commands: bool = False) -> dict:
    """Make a deck safe to store. From a phone, `command` actions survive only if the PC already had them."""
    known = commands_in(current or {}) if not allow_commands else None
    out = {"pages": []}
    pages = deck.get("pages") if isinstance(deck, dict) else None
    for p in (pages or [])[:MAX_PAGES]:
        if not isinstance(p, dict):
            continue
        page = {"id": str(p.get("id") or _id())[:16], "name": str(p.get("name") or "Sayfa")[:24], "buttons": []}
        for b in (p.get("buttons") or [])[:MAX_BUTTONS]:
            if not isinstance(b, dict):
                continue
            acts = []
            for a in (b.get("actions") or [])[:MAX_ACTIONS]:
                if isinstance(a, dict):
                    if allow_commands and a.get("type") == "command":
                        c = {"type": "command", "cmd": str(a.get("cmd", ""))[:2000]}
                    else:
                        c = _clean_action(a, known or set())
                    if c:
                        acts.append(c)
            color = b.get("color") if isinstance(b.get("color"), str) and len(b.get("color")) == 7 else COLORS[0]
            page["buttons"].append({"id": str(b.get("id") or _id())[:16], "label": str(b.get("label") or "")[:40],
                                    "icon": b.get("icon") if b.get("icon") in ICONS else "bolt",
                                    "color": color, "actions": acts})
        out["pages"].append(page)
    if not out["pages"]:
        out["pages"].append({"id": _id(), "name": "Sayfa", "buttons": []})
    return out


def find_button(deck: dict, button_id: str) -> dict | None:
    for p in deck.get("pages", []):
        for b in p.get("buttons", []):
            if b.get("id") == button_id:
                return b
    return None


def open_target(target: str) -> None:
    """A URL, a file or folder, a program name (calc, notepad) or a Windows URI (ms-settings:)."""
    if sys.platform != "win32":
        return
    if os.path.exists(target):
        os.startfile(target)  # type: ignore[attr-defined]
        return
    subprocess.Popen(["cmd", "/c", "start", "", target], creationflags=0x08000000)


class Runner:
    """Runs a button's actions one after another, off the UI thread."""

    def __init__(self, winput, allowed, set_clipboard, launch_app):
        self.winput, self.allowed = winput, allowed
        self.set_clipboard, self.launch_app = set_clipboard, launch_app

    def run(self, button: dict) -> str | None:
        """Returns the name of a permission that blocked the run, if one did."""
        for a in button.get("actions", []):
            need = {"keys": "input", "text": "input", "media": "media", "power": "power", "clip": "clipboard",
                    "open": "apps", "app": "apps", "command": "deck", "wait": None}[a["type"]]
            if need and not self.allowed(need):
                return need
        threading.Thread(target=self._run, args=(copy.deepcopy(button),), daemon=True).start()
        return None

    def _run(self, button: dict) -> None:
        w = self.winput
        for a in button.get("actions", []):
            t = a["type"]
            try:
                if t == "keys":
                    ks = a["keys"]
                    (w.key(ks[0]) if len(ks) == 1 else w.combo(ks))
                elif t == "text":
                    w.type_text(a["text"])
                elif t == "media":
                    w.media(a["key"])
                elif t == "power":
                    (w.lock() if a["key"] == "lock" else w.monitor_off())
                elif t == "clip":
                    self.set_clipboard(a["text"])
                elif t == "open":
                    open_target(a["target"])
                elif t == "app":
                    self.launch_app(a["app"])
                elif t == "wait":
                    time.sleep(a["ms"] / 1000)
                elif t == "command" and sys.platform == "win32":
                    subprocess.Popen(a["cmd"], shell=True, creationflags=0x08000000)
                time.sleep(0.04)
            except Exception:
                continue
