"""Bridgely for Windows: the window, the tray icon and the glue between the phone server and the PC."""

from __future__ import annotations

import getpass
import json
import os
import platform
import socket
import subprocess
import sys
import threading
import time

from PySide6.QtCore import (QBuffer, QByteArray, QEasingCurve, QIODevice, QObject, QPoint, QPointF, QRectF, QSize,
                            QTimer, QUrl, QVariantAnimation, Qt, Signal)
from PySide6.QtGui import (QColor, QDesktopServices, QFont, QGuiApplication, QIcon, QImage, QImageReader, QPainter,
                           QPainterPath, QPen, QAction, QCursor)
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import (QApplication, QDialog, QFileDialog, QFrame, QHBoxLayout, QLabel, QMenu,
                               QPlainTextEdit, QScrollArea, QSizePolicy, QSpinBox, QSystemTrayIcon, QVBoxLayout,
                               QWidget)

from . import __version__, i18n, winapi, winput, wscreen
from . import deck as deckmod
from .apps import AppList
from .media import Brightness, NowPlaying, Volume
from .watchers import Watchers
from .i18n import _
from .server import BridgeServer, Host
from .settings import Settings
from .sysinfo import Stats
from . import widgets as W
from .widgets import (Button, Card, Glyph, NavPane, PageStack, ProgressBar, PulseDot, QrView, Segmented, Toggle,
                      app_icon, app_icon_pixmap, c, font, kv, label, show_toast, timer, va)

APP_ID = "Bridgely"
GITHUB = "https://github.com/orhandogankaplan/bridgely"
INPUT_MSGS = {"move", "click", "button", "scroll", "key", "combo", "text"}


def lan_ips() -> list[str]:
    def primary() -> str:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"
        finally:
            s.close()
    main = primary()
    found = [main]
    try:
        found += [i[4][0] for i in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)]
    except OSError:
        pass
    out = []
    for ip in found:
        if ip not in out and not ip.startswith(("127.", "169.254.", "0.")):
            out.append(ip)

    def rank(ip):
        a, b, cc = (int(x) for x in ip.split(".")[:3])
        if (a, b, cc) == (192, 168, 56):
            return 3
        if a == 172 and 16 <= b <= 31:
            return 2
        return 0 if ip == main else 1
    return sorted(out, key=rank) or ["127.0.0.1"]


def windows_name() -> str:
    if sys.platform != "win32":
        return platform.system()
    return "Windows 11" if winapi.windows_build() >= 22000 else "Windows 10"


def human_size(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}".replace(".0 ", " ")
        n /= 1024
    return ""


def ago(ts: float) -> str:
    s = time.time() - ts
    if s < 60:
        return _("just now")
    if s < 3600:
        return _("{n} min ago", n=int(s // 60))
    if s < 86400:
        return _("{n} h ago", n=int(s // 3600))
    return _("{n} days ago", n=int(s // 86400))


def file_glyph(name: str) -> str:
    ext = os.path.splitext(name)[1].lower()
    if ext in (".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic", ".heif", ".bmp"):
        return "photo"
    if ext in (".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v"):
        return "video"
    if ext in (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".aac"):
        return "music"
    return "doc"


def open_path(path: str) -> None:
    QDesktopServices.openUrl(QUrl.fromLocalFile(path))


def show_in_folder(path: str) -> None:
    if sys.platform == "win32":
        subprocess.Popen(["explorer", "/select,", os.path.normpath(path)])
    else:
        open_path(os.path.dirname(path))


# ====================================================================== host
class QtHost(QObject, Host):
    """Runs the server's requests on the PC. Called from server threads; anything Qt goes through signals."""
    transferSig = Signal(dict)
    deviceSig = Signal(str, dict)
    devicesSig = Signal()
    clipSig = Signal(str, dict)
    powerSig = Signal(str, float, dict)
    foundSig = Signal(dict)
    shotReq = Signal(object)
    typedSig = Signal(dict)
    noteSig = Signal(dict)
    deckSig = Signal(dict)
    logSig = Signal(str, str)
    appsLoaded = Signal()

    def __init__(self, settings: Settings, accent: str):
        QObject.__init__(self)
        self.settings = settings
        self.accent = accent
        self.icons: dict[int, bytes] = {}
        self.app_icons: dict[str, bytes] = {}
        self.scheduled_at: float | None = None
        self._stats = Stats()
        self._denied_at = 0.0
        self._mons = (0.0, [])
        self.apps = AppList()
        self.apps.load_async(self.appsLoaded.emit)
        self.np = NowPlaying(self._np_changed)
        self.volume = Volume()
        self.bright = Brightness()
        self.watchers: Watchers | None = None
        self.server: BridgeServer | None = None
        self.runner = deckmod.Runner(winput, self.allowed, self._set_clip_from_deck, self.apps.launch)

    # -- Host API
    def allowed(self, perm: str) -> bool:
        return bool(self.settings["perms"].get(perm, False))

    def info(self) -> dict:
        return {"name": socket.gethostname(), "accent": self.accent, "version": __version__,
                "lang": i18n.LANG, "os": windows_name()}

    def stats(self) -> dict:
        out = self._stats.read()
        if self.bright.available:
            out["bright"] = self.bright.value
        return out

    def scheduled(self):
        return self.scheduled_at

    def incoming_dir(self) -> str:
        return self.settings.download_dir()

    def backup_dir(self) -> str:
        return os.path.join(self.incoming_dir(), _("Phone backup"), time.strftime("%Y-%m"))

    def transfer(self, tr: dict) -> None:
        self.transferSig.emit(tr)

    def device_event(self, kind: str, device: dict) -> None:
        self.deviceSig.emit(kind, dict(device))

    def devices_changed(self, devices: dict) -> None:
        self.devicesSig.emit()

    def icon_png(self, size: int) -> bytes:
        return self.icons.get(size) or self.icons.get(192) or super().icon_png(size)

    def monitors(self) -> list[dict]:
        if time.time() - self._mons[0] > 5:
            self._mons = (time.time(), wscreen.monitors())
        return self._mons[1]

    def hello_extra(self) -> dict:
        np = dict(self.np.state)
        return {"deck": self.settings["deck"],
                "monitors": [{"name": m["name"], "w": m["w"], "h": m["h"], "primary": m["primary"]}
                             for m in self.monitors()],
                "np": np, "features": {"volume": self.volume.available, "np": self.np.available,
                                       "bright": self.bright.available, "apps": True},
                "bright": self.bright.value if self.bright.available else None,
                "auto": self.settings["auto"]}

    def fs_roots(self) -> list[tuple[str, str, str]]:
        home = os.path.expanduser("~")
        roots = [("desktop", _("Desktop"), winapi.known_folder("desktop")),
                 ("documents", _("Documents"), os.path.join(home, "Documents")),
                 ("downloads", _("Downloads"), os.path.join(home, "Downloads")),
                 ("pictures", _("Pictures"), os.path.join(home, "Pictures")),
                 ("videos", _("Videos"), os.path.join(home, "Videos")),
                 ("music", _("Music"), os.path.join(home, "Music"))]
        for i, extra in enumerate(self.settings["browse_extra"]):
            roots.append((f"x{i}", os.path.basename(extra.rstrip("\\/")) or extra, extra))
        return roots

    def thumbnail(self, path: str, size: int):
        reader = QImageReader(path)
        reader.setAutoTransform(True)
        sz = reader.size()
        if not sz.isValid():
            return None
        scale = size / max(sz.width(), sz.height())
        if scale < 1:
            reader.setScaledSize(QSize(max(1, int(sz.width() * scale)), max(1, int(sz.height() * scale))))
        img = reader.read()
        if img.isNull():
            return None
        return _jpeg(img, 78)

    def app_icon(self, app_id: str):
        if app_id.startswith("np-"):
            return self.np.thumb()
        return self.app_icons.get(app_id)

    def screenshot(self, quality: int, width: int, monitor: int = 0):
        if not wscreen.IS_WINDOWS:
            job = {"q": quality, "w": width, "ev": threading.Event(), "data": None}
            self.shotReq.emit(job)
            job["ev"].wait(5)
            return job["data"]
        mons = self.monitors()
        m = mons[min(monitor, len(mons) - 1)]
        raw = wscreen.capture(m)
        if not raw:
            return None
        cw, ch, data = raw
        img = QImage(data, cw, ch, cw * 4, QImage.Format_RGB32)
        img = img.scaledToWidth(width, Qt.SmoothTransformation) if cw > width else img.copy()
        cur = wscreen.cursor_pos()
        if cur and m["x"] <= cur[0] < m["x"] + m["w"] and m["y"] <= cur[1] < m["y"] + m["h"]:
            k = img.width() / cw
            x, y = (cur[0] - m["x"]) * k, (cur[1] - m["y"]) * k
            p = QPainter(img)
            p.setRenderHint(QPainter.Antialiasing)
            p.setPen(QPen(QColor(0, 0, 0, 160), 2))
            p.setBrush(QColor(255, 255, 255, 220))
            r = max(6.0, 11 * k)
            p.drawEllipse(QPointF(x, y), r, r)
            p.end()
        return _jpeg(img, quality)

    # -- helpers
    def _np_changed(self, state: dict):
        if self.server:
            self.server.broadcast({"t": "np", **state}, sub="media")

    def _set_clip_from_deck(self, text: str):
        self.clipSig.emit(text, {"name": "Bridgely"})

    def _deny(self, msg: dict):
        if "id" in msg:
            return {"t": "ack", "ok": False, "error": "denied"}
        now = time.time()
        if now - self._denied_at > 2:  # don't flood the phone while the finger keeps moving
            self._denied_at = now
            return {"t": "error", "error": "denied"}
        return None

    def log(self, icon: str, text: str):
        self.logSig.emit(icon, text)

    def handle(self, dev: dict, msg: dict):
        t = msg.get("t")
        ok = {"t": "ack", "ok": True} if "id" in msg else None
        name = dev.get("name") or "?"
        if t in INPUT_MSGS or t == "abs":
            if not self.allowed("input"):
                return self._deny(msg)
            if t == "move":
                dx = max(-3000, min(3000, float(msg.get("dx", 0))))
                dy = max(-3000, min(3000, float(msg.get("dy", 0))))
                winput.move(dx, dy)
            elif t == "abs":
                mons = self.monitors()
                m = mons[max(0, min(int(msg.get("mon", 0)), len(mons) - 1))]
                wscreen.move_to(m, float(msg.get("x", 0.5)), float(msg.get("y", 0.5)))
                a = msg.get("a", "move")
                if a == "click":
                    winput.click("left")
                elif a == "dbl":
                    winput.click("left", double=True)
                elif a == "right":
                    winput.click("right")
                elif a in ("down", "up"):
                    winput.button("left", a == "down")
            elif t == "click":
                winput.click(str(msg.get("b", "left")), bool(msg.get("double")))
            elif t == "button":
                winput.button(str(msg.get("b", "left")), bool(msg.get("down")))
            elif t == "scroll":
                winput.scroll(max(-2400, min(2400, float(msg.get("dy", 0)))),
                              max(-2400, min(2400, float(msg.get("dx", 0)))))
            elif t == "key":
                if not winput.key(str(msg.get("k", ""))):
                    return {"t": "ack", "ok": False, "error": "unknown key"} if ok else None
            elif t == "combo":
                keys = [str(k) for k in msg.get("k", [])][:5]
                if not winput.combo(keys):
                    return {"t": "ack", "ok": False, "error": "unknown key"} if ok else None
            elif t == "text":
                winput.type_text(str(msg.get("s", ""))[:5000])
            return ok
        if t == "media":
            if not self.allowed("media"):
                return self._deny(msg)
            k = str(msg.get("k", ""))
            if k in ("play", "next", "prev") and self.np.command(k):
                return ok
            winput.media(k)
            return ok
        if t == "seek":
            if not self.allowed("media"):
                return self._deny(msg)
            return {"t": "ack", "ok": self.np.command("seek", float(msg.get("pos", 0)))}
        if t == "vol":
            if not self.allowed("media"):
                return self._deny(msg)
            k = msg.get("k")
            if k == "master":
                self.volume.set_master(float(msg.get("v", 0)))
            elif k == "mute":
                self.volume.set_mute(bool(msg.get("on")))
            elif k == "session":
                self.volume.set_session(str(msg.get("sid", "")), float(msg.get("v", 0)))
            elif k == "smute":
                self.volume.set_session_mute(str(msg.get("sid", "")), bool(msg.get("on")))
            if k == "read" or "id" in msg:
                return {"t": "volume", **self.volume.read(), **({"ok": True} if "id" in msg else {})}
            return None
        if t == "bright":
            if not self.allowed("power"):
                return self._deny(msg)
            self.bright.set(int(msg.get("v", 50)))
            return ok
        if t == "power":
            if not self.allowed("power"):
                return self._deny(msg)
            k = str(msg.get("k", ""))
            if k == "lock":
                winput.lock()
            elif k == "monitor":
                winput.monitor_off()
            elif k in ("sleep", "restart", "shutdown", "cancel"):
                self.powerSig.emit(k, float(msg.get("delay", 0) or 0), dict(dev))
            else:
                return {"t": "ack", "ok": False, "error": "unknown"}
            self.log("power", _("{device}: {what}", device=name, what=_("power_" + k)))
            return {"t": "ack", "ok": True}
        if t == "clip":
            if not self.allowed("clipboard"):
                return self._deny(msg)
            s = str(msg.get("s", ""))[:200_000]
            if msg.get("mode") == "type":
                if not self.allowed("input"):
                    return self._deny(msg)
                winput.release_all()
                winput.type_text(s)
                self.typedSig.emit(dict(dev))
            else:
                self.clipSig.emit(s, dict(dev))
            return {"t": "ack", "ok": True}
        if t == "open":
            if not self.allowed("clipboard"):
                return self._deny(msg)
            url = str(msg.get("url", ""))
            done = winput.open_url(url)
            if done:
                self.log("link", _("{device} opened {url}", device=name, url=url[:80]))
            return {"t": "ack", "ok": done}
        if t == "found":
            self.foundSig.emit(dict(dev))
            return ok
        if t == "note":
            if not self.allowed("clipboard"):
                return self._deny(msg)
            self.noteSig.emit({"text": str(msg.get("s", ""))[:5000], "color": str(msg.get("color", "yellow")),
                               "from": name})
            return {"t": "ack", "ok": True}
        if t == "deck_run":
            if not self.allowed("deck"):
                return self._deny(msg)
            b = deckmod.find_button(self.settings["deck"], str(msg.get("bid", "")))
            if not b:
                return {"t": "ack", "ok": False, "error": "gone"}
            blocked = self.runner.run(b)
            if blocked:
                return {"t": "ack", "ok": False, "error": "denied", "perm": blocked}
            self.log("deck", _("{device} pressed “{label}”", device=name, label=b.get("label", "")))
            return {"t": "ack", "ok": True}
        if t == "deck_save":
            if not self.allowed("deck"):
                return self._deny(msg)
            clean = deckmod.sanitize(msg.get("deck") or {}, self.settings["deck"])
            self.deckSig.emit(clean)
            return {"t": "ack", "ok": True, "deck": clean}
        if t == "apps":
            if not self.allowed("apps"):
                return self._deny(msg)
            self.apps.ready.wait(8)
            return {"t": "apps", "items": [{**a, "icon": a["id"] in self.app_icons} for a in self.apps.public()]}
        if t == "launch":
            if not self.allowed("apps"):
                return self._deny(msg)
            a = self.apps.by_id.get(str(msg.get("app", "")))
            done = self.apps.launch(str(msg.get("app", "")))
            if done and a:
                self.log("app", _("{device} opened {app}", device=name, app=a["name"]))
            return {"t": "ack", "ok": done}
        if t == "procs":
            if not self.allowed("stats"):
                return self._deny(msg)
            return {"t": "procs", "items": self.watchers.process_list() if self.watchers else []}
        if t == "watch":
            if not self.allowed("stats"):
                return self._deny(msg)
            return {"t": "ack", "ok": bool(self.watchers and self.watchers.watch(int(msg.get("pid", 0)), bool(msg.get("on"))))}
        if t == "kill":
            if not self.allowed("power"):
                return self._deny(msg)
            pid = int(msg.get("pid", 0))
            done = Watchers.close(pid)
            if done:
                self.log("cancel", _("{device} closed a program", device=name))
            return {"t": "ack", "ok": done}
        return {"t": "ack", "ok": False, "error": "unknown"} if ok else None


def _jpeg(img: QImage, quality: int) -> bytes:
    ba = QByteArray()
    buf = QBuffer(ba)
    buf.open(QIODevice.WriteOnly)
    img.save(buf, "JPG", int(quality))
    return bytes(ba)


# ====================================================================== page helpers
class Page(QScrollArea):
    def __init__(self, title: str, subtitle: str = ""):
        super().__init__()
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        inner = QWidget()
        inner.setObjectName("pageInner")
        inner.setAutoFillBackground(False)
        self.setWidget(inner)
        self.viewport().setAutoFillBackground(False)
        self.setStyleSheet("QScrollArea { background: transparent; border: 0; }")
        self.body = QVBoxLayout(inner)
        self.body.setContentsMargins(36, 26, 36, 36)
        self.body.setSpacing(8)
        self.title = label(title, 28, 600, display=True)
        self.body.addWidget(self.title)
        if subtitle:
            sub = label(subtitle, 14, 400, "text2", wrap=True)
            self.body.addWidget(sub)
        self.body.addSpacing(14)

    def section(self, text: str) -> QLabel:
        lb = label(text, 14, 600)
        lb.setContentsMargins(2, 18, 0, 4)
        self.body.addWidget(lb)
        return lb

    def finish(self):
        self.body.addStretch(1)


class SettingRow(Card):
    def __init__(self, glyph: str, title: str, desc: str, control: QWidget | None = None, parent=None):
        super().__init__(parent, radius=6)
        self.setMinimumHeight(68)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 10, 16, 10)
        lay.setSpacing(16)
        lay.addWidget(Glyph(glyph, 18))
        col = QVBoxLayout()
        col.setSpacing(1)
        col.addWidget(label(title, 14))
        if desc:
            self.desc = label(desc, 12, 400, "text2", wrap=True)
            col.addWidget(self.desc)
        lay.addLayout(col, 1)
        if control is not None:
            lay.addWidget(control, 0, Qt.AlignVCenter)


class IconTile(QWidget):
    """A glyph on a rounded tile (accent tint or file colour)."""

    def __init__(self, glyph: str, size: int = 40, tone: str = "accent", parent=None):
        super().__init__(parent)
        self.glyph, self.tone = glyph, tone
        self.setFixedSize(size, size)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        col = c(self.tone) if self.tone in W.P else QColor(self.tone)
        bg = QColor(col); bg.setAlpha(46 if W.DARK_MODE else 34)
        p.setPen(Qt.NoPen); p.setBrush(bg)
        p.drawRoundedRect(QRectF(self.rect()), 9, 9)
        p.setPen(col)
        p.setFont(W.icon_font(self.width() * 0.45))
        p.drawText(QRectF(self.rect()), kv(Qt.AlignCenter), W.G.get(self.glyph, self.glyph))
        p.end()


FILE_TONES = {"photo": "#30b0c7", "video": "#bf5af2", "music": "#ff375f", "doc": "#4c9cff"}


class TransferRow(Card):
    def __init__(self, tr: dict, parent=None):
        super().__init__(parent, radius=6)
        self.tr = tr
        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 10, 12, 10)
        lay.setSpacing(14)
        g = file_glyph(tr["name"])
        lay.addWidget(IconTile(g, 38, FILE_TONES[g]))
        col = QVBoxLayout()
        col.setSpacing(3)
        top = QHBoxLayout()
        top.setSpacing(8)
        self.arrow = Glyph("download" if tr["dir"] == "in" else "upload", 12, "text3")
        self.name = label(tr["name"], 14, 500)
        self.name.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        top.addWidget(self.name, 1)
        col.addLayout(top)
        self.sub = label("", 12, 400, "text2")
        col.addWidget(self.sub)
        self.bar = ProgressBar()
        col.addWidget(self.bar)
        lay.addLayout(col, 1)
        self.open_btn = Button(_("Open"), "standard", height=30)
        self.folder_btn = Button("", "subtle", "folder", height=30)
        self.folder_btn.setFixedWidth(34)
        self.folder_btn.setToolTip(_("Show in folder"))
        self.open_btn.clicked.connect(lambda: open_path(self.tr["path"]))
        self.folder_btn.clicked.connect(lambda: show_in_folder(self.tr["path"]))
        lay.addWidget(self.open_btn)
        lay.addWidget(self.folder_btn)
        self._t_last, self._b_last, self.speed = time.time(), 0, 0.0
        self.update_tr(tr)

    def update_tr(self, tr: dict):
        now = time.time()
        if now - self._t_last > 0.4:
            inst = (tr["done"] - self._b_last) / (now - self._t_last)
            self.speed = inst if not self.speed else self.speed * .6 + inst * .4
            self._t_last, self._b_last = now, tr["done"]
        self.tr = tr
        st = tr["state"]
        frac = tr["done"] / tr["size"] if tr["size"] else (1 if st == "done" else 0)
        self.bar.set_value(frac, st)
        who = _("from {device}", device=tr.get("device") or "") if tr["dir"] == "in" else _("to {device}", device=tr.get("device") or "")
        if st == "active":
            verb = _("Receiving") if tr["dir"] == "in" else _("Sending")
            sp = f"   {human_size(self.speed)}/s" if self.speed > 0 else ""
            self.sub.setText(f"{verb}   {human_size(tr['done'])} / {human_size(tr['size'])}{sp}")
        elif st == "done":
            verb = _("Received") if tr["dir"] == "in" else _("Sent")
            self.sub.setText(f"{verb}   {human_size(tr['size'])}   {who}")
        else:
            self.sub.setText(f"{_('Failed')}   {who}")
        done_in = st == "done" and tr["dir"] == "in"
        self.open_btn.setVisible(done_in)
        self.folder_btn.setVisible(st == "done")


def grow_in(w: QWidget, ms: int = 320):
    """Insert animation: the row opens up from zero height."""
    target = w.sizeHint().height()
    w.setMaximumHeight(0)
    a = W.anim(w, b"maximumHeight", target, ms, QEasingCurve.OutCubic, 0)
    a.finished.connect(lambda: w.setMaximumHeight(16777215))


class Steps(QWidget):
    def __init__(self, steps: list[str], parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)
        for i, s in enumerate(steps, 1):
            row = QHBoxLayout()
            row.setSpacing(12)
            num = QLabel(str(i))
            num.setFixedSize(26, 26)
            num.setAlignment(Qt.AlignCenter)
            num.setFont(font(13, 700))
            num.setStyleSheet(f"background:{W.P['accent_soft']}; color:{W.P['accent']}; border-radius:13px;")
            row.addWidget(num)
            row.addWidget(label(s, 15, 500), 1)
            lay.addLayout(row)


# ====================================================================== drop zone
class DropZone(Card):
    files = Signal(list)

    def __init__(self, parent=None):
        super().__init__(parent, radius=8, fill="card")
        self.setAcceptDrops(True)
        self.setMinimumHeight(200)
        self._over = 0.0
        self._dash = 0.0
        self._t = timer(self, 30, self._tick)
        self._a = va(self, 200)
        self._a.valueChanged.connect(lambda v: (setattr(self, "_over", float(v)), self.update()))
        lay = QVBoxLayout(self)
        lay.setAlignment(Qt.AlignCenter)
        lay.setSpacing(6)
        self.tile = IconTile("upload", 56)
        lay.addWidget(self.tile, 0, Qt.AlignHCenter)
        lay.addSpacing(6)
        lay.addWidget(label(_("Drop files here"), 18, 600, display=True), 0, Qt.AlignHCenter)
        lay.addWidget(label(_("They appear on your phone under Files. Tap to download."), 13, 400, "text2"), 0, Qt.AlignHCenter)
        lay.addSpacing(8)
        self.pick = Button(_("Choose files"), "accent", "add")
        lay.addWidget(self.pick, 0, Qt.AlignHCenter)

    def _tick(self):
        self._dash = (self._dash + 0.6) % 16
        self.update()

    def set_over(self, on: bool):
        self._a.stop(); self._a.setStartValue(self._over); self._a.setEndValue(1.0 if on else 0.0); self._a.start()
        self._t.start() if on else self._t.stop()

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction(); self.set_over(True)

    def dragLeaveEvent(self, e):
        self.set_over(False)

    def dropEvent(self, e):
        self.set_over(False)
        paths = [u.toLocalFile() for u in e.mimeData().urls() if u.isLocalFile()]
        if paths:
            self.files.emit(paths)

    def paintEvent(self, e):
        super().paintEvent(e)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(8, 8, -8, -8)
        col = QColor(c("accent")) if self._over > .01 else QColor(c("stroke2"))
        if self._over:
            fill = QColor(c("accent")); fill.setAlpha(int(26 * self._over))
            p.setBrush(fill)
        else:
            p.setBrush(Qt.NoBrush)
        pen = QPen(col, 1.6 + self._over, Qt.CustomDashLine, Qt.RoundCap)
        pen.setDashPattern([5, 4]); pen.setDashOffset(-self._dash)
        p.setPen(pen)
        p.drawRoundedRect(r, 8, 8)
        p.end()


# ====================================================================== power countdown
class Countdown(QWidget):
    """Small always-on-top card: the phone asked to shut down / restart / sleep, cancel within 10 s."""
    done = Signal(bool)

    def __init__(self, kind: str, device: str, seconds: int = 10):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.kind, self.total, self.t0 = kind, seconds, time.time()
        self.setFixedSize(420, 196)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(150, 30, 28, 24)
        title = {"shutdown": _("Shutting down"), "restart": _("Restarting"), "sleep": _("Going to sleep")}[kind]
        lay.addWidget(label(title, 20, 600, display=True))
        lay.addWidget(label(_("Requested from {device}", device=device), 13, 400, "text2"))
        lay.addStretch(1)
        row = QHBoxLayout()
        row.setSpacing(8)
        cancel = Button(_("Cancel"), "accent", height=34)
        now = Button(_("Do it now"), "standard", height=34)
        cancel.clicked.connect(lambda: self._finish(False))
        now.clicked.connect(lambda: self._finish(True))
        row.addWidget(cancel)
        row.addWidget(now)
        lay.addLayout(row)
        self._timer = timer(self, 16, self._tick)
        self._timer.start()
        scr = QGuiApplication.primaryScreen().availableGeometry()
        self.move(scr.center().x() - self.width() // 2, scr.top() + 80)
        self._fired = False

    def _tick(self):
        if time.time() - self.t0 >= self.total:
            self._finish(True)
        self.update()

    def _finish(self, go: bool):
        if self._fired:
            return
        self._fired = True
        self._timer.stop()
        self.done.emit(go)
        self.close()

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self._finish(False)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(10, 10, -10, -10)
        for i in range(10, 0, -2):  # soft shadow
            sh = QColor(0, 0, 0, 7)
            p.setPen(Qt.NoPen); p.setBrush(sh)
            p.drawRoundedRect(r.adjusted(-i / 2, -i / 2 + 3, i / 2, i / 2 + 3), 12, 12)
        p.setBrush(c("card2") if W.DARK_MODE else QColor("#ffffff"))
        p.setPen(QPen(c("stroke2"), 1))
        p.drawRoundedRect(r, 10, 10)
        left = max(0.0, self.total - (time.time() - self.t0))
        cx, cy, rad = 84, self.height() / 2, 44
        p.setPen(QPen(c("stroke2"), 6))
        p.drawEllipse(QPointF(cx, cy), rad, rad)
        col = c("red_fill") if self.kind != "sleep" else c("accent")
        p.setPen(QPen(col, 6, Qt.SolidLine, Qt.RoundCap))
        p.drawArc(QRectF(cx - rad, cy - rad, rad * 2, rad * 2), 90 * 16, int(360 * 16 * left / self.total))
        p.setPen(c("text"))
        p.setFont(font(30, 600, True))
        p.drawText(QRectF(cx - rad, cy - rad, rad * 2, rad * 2), kv(Qt.AlignCenter), str(int(left + 0.999)))
        p.end()


# ====================================================================== network help
class NetworkHelp(QDialog):
    def __init__(self, parent, port: int):
        super().__init__(parent)
        self.port = port
        self.setWindowTitle(_("Phone can't connect"))
        self.setMinimumWidth(500)
        self.setStyleSheet(f"QDialog {{ background: {W.P['bg']}; }}")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(10)
        lay.addWidget(label(_("Phone can't connect"), 20, 600, display=True))
        lay.addWidget(label(_("Windows may be blocking the connection. Bridgely can fix the two usual causes with one admin prompt."), 13, 400, "text2", wrap=True))
        self.report = label(_("Checking…"), 13, 500, wrap=True)
        lay.addWidget(self.report)
        lay.addWidget(label(_("Some networks (school, office, cafés) don't let devices see each other. Try your phone's hotspot."), 12, 400, "text3", wrap=True))
        lay.addSpacing(8)
        row = QHBoxLayout()
        row.addStretch(1)
        self.fix = Button(_("Fix it"), "accent", "shield")
        close = Button(_("Close"))
        row.addWidget(self.fix)
        row.addWidget(close)
        lay.addLayout(row)
        close.clicked.connect(self.reject)
        self.fix.clicked.connect(self._fix)
        threading.Thread(target=self._check, daemon=True).start()
        self._rep = None
        self._poll = timer(self, 200, self._show_report)
        self._poll.start()

    def _check(self):
        self._rep = winapi.phone_network_report()

    def _show_report(self):
        if self._rep is None:
            return
        self._poll.stop()
        rep, lines = self._rep, []
        if rep.get("public"):
            lines.append("•  " + _("Network set to Public: {names}", names=", ".join(rep["public"])))
        if rep.get("blocked"):
            lines.append("•  " + _("Firewall rules block Bridgely: {n}", n=rep["blocked"]))
        self.report.setText("\n".join(lines) or _("Nothing obvious found on this PC."))

    def _fix(self):
        if winapi.fix_phone_network(self.port, winapi.data_dir()):
            self.report.setText(_("Approve the Windows prompt, then try the QR code again."))


# ====================================================================== main window
class MainWindow(QWidget):
    def __init__(self, app: "Bridgely"):
        super().__init__()
        self.app = app
        self.setWindowTitle("Bridgely")
        self.setWindowIcon(app.icon)
        self.resize(1100, 740)
        self.setMinimumSize(880, 600)
        self.setAcceptDrops(True)
        self.rows: dict[str, TransferRow] = {}
        self.recent_rows: dict[str, TransferRow] = {}
        self.build()

    # -------------------------------------------------------------- build
    def build(self):
        old = self.layout()
        if old is not None:
            QWidget().setLayout(old)  # drop the previous UI (language / theme change)
        self.rows.clear()
        self.recent_rows.clear()
        self.setStyleSheet(self.app.stylesheet())
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self.nav = NavPane([("home", "home", _("Home")), ("transfers", "transfers", _("Transfers")),
                            ("send", "send", _("Send to phone")), ("deck", "keyboard", _("Shortcut keys")),
                            ("devices", "phone", _("Devices")), ("activity", "history", _("Activity")),
                            ("settings", "settings", _("Settings"))])
        brand = QHBoxLayout()
        brand.setSpacing(10)
        logo = QLabel()
        logo.setPixmap(app_icon_pixmap(64, self.app.accent).scaled(28, 28, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        logo.setFixedSize(28, 28)
        brand.addWidget(logo)
        col = QVBoxLayout()
        col.setSpacing(0)
        col.addWidget(label("Bridgely", 15, 600, display=True))
        self.brand_sub = label(socket.gethostname(), 12, 400, "text2")
        col.addWidget(self.brand_sub)
        brand.addLayout(col, 1)
        self.nav.header.addLayout(brand)
        root.addWidget(self.nav)
        self.stack = PageStack()
        root.addWidget(self.stack, 1)
        self.stack.add("home", self.build_home())
        self.stack.add("transfers", self.build_transfers())
        self.stack.add("send", self.build_send())
        self.stack.add("deck", self.build_deck())
        self.stack.add("devices", self.build_devices())
        self.stack.add("activity", self.build_activity())
        self.stack.add("settings", self.build_settings())
        self.nav.selected.connect(self.go)
        self.nav.select("home", emit=False)
        self.stack.current = None
        self.stack.show_page("home")
        self.refresh_qr()
        self.refresh_devices()
        self.refresh_outbox()
        for tr in self.app.transfers.values():
            self.on_transfer(tr, quiet=True)

    def go(self, key: str):
        self.nav.select(key, emit=False)
        self.stack.show_page(key)
        if key == "transfers":
            self.nav.items["transfers"].badge = 0
            self.nav.items["transfers"].update()

    # -------------------------------------------------------------- home
    def build_home(self) -> Page:
        pg = Page(_("Connect your phone"),
                  _("Files, clipboard, mouse, media and power. Over your own Wi-Fi, nothing goes through the internet."))
        hero = Card(radius=8)
        hl = QHBoxLayout(hero)
        hl.setContentsMargins(22, 22, 28, 22)
        hl.setSpacing(30)
        self.qr = QrView(size=236)
        hl.addWidget(self.qr, 0, Qt.AlignTop)
        right = QVBoxLayout()
        right.setSpacing(14)
        right.addWidget(Steps([_("Open the camera on your phone"), _("Point it at this code"),
                               _("Tap Connect on the page that opens")]))
        right.addSpacing(4)
        right.addWidget(label(_("Phone and PC must be on the same Wi-Fi."), 13, 400, "text2", wrap=True))
        url_row = QHBoxLayout()
        url_row.setSpacing(6)
        self.url_label = QLabel()
        self.url_label.setFont(QFont("Consolas", 9))
        self.url_label.setStyleSheet(f"color:{W.P['text2']};")
        self.url_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        url_row.addWidget(self.url_label, 1)
        copy = Button("", "subtle", "copy", height=28)
        copy.setFixedWidth(30)
        copy.setToolTip(_("Copy link"))
        copy.clicked.connect(self.copy_link)
        url_row.addWidget(copy)
        right.addLayout(url_row)
        right.addStretch(1)
        btns = QHBoxLayout()
        btns.setSpacing(8)
        new = Button(_("New QR code"), "standard", "refresh")
        new.clicked.connect(self.new_code)
        self.ip_btn = Button("", "standard", "wifi")
        self.ip_btn.setToolTip(_("Network"))
        self.ip_btn.clicked.connect(self.next_ip)
        help_ = Button(_("Can't connect?"), "subtle", "info")
        help_.clicked.connect(lambda: NetworkHelp(self, self.app.server.port).exec())
        btns.addWidget(new)
        btns.addWidget(self.ip_btn)
        btns.addWidget(help_)
        btns.addStretch(1)
        right.addLayout(btns)
        hl.addLayout(right, 1)
        pg.body.addWidget(hero)

        self.status = Card(radius=6)
        sl = QHBoxLayout(self.status)
        sl.setContentsMargins(16, 12, 16, 12)
        sl.setSpacing(10)
        self.status_dot = PulseDot("text3")
        sl.addWidget(self.status_dot)
        self.status_text = label(_("No phone connected yet"), 14, 500)
        sl.addWidget(self.status_text, 1)
        pg.body.addSpacing(4)
        pg.body.addWidget(self.status)

        pg.section(_("Send to phone"))
        grid = QHBoxLayout()
        grid.setSpacing(10)
        for glyph, title, sub, fn in (("upload", _("Send a file"), _("Pick files for your phone"), self.pick_files),
                                      ("message", _("Send text"), _("A note, link or code"), self.focus_text),
                                      ("ring", _("Find my phone"), _("Make it ring"), lambda: self.app.ring(None))):
            card = Card(radius=8, hover=True)
            cl = QVBoxLayout(card)
            cl.setContentsMargins(16, 16, 16, 16)
            cl.setSpacing(2)
            cl.addWidget(IconTile(glyph, 40))
            cl.addSpacing(10)
            cl.addWidget(label(title, 15, 600))
            cl.addWidget(label(sub, 12, 400, "text2"))
            card.clicked.connect(fn)
            grid.addWidget(card, 1)
        pg.body.addLayout(grid)

        pg.section(_("Recent activity"))
        self.recent_box = QVBoxLayout()
        self.recent_box.setSpacing(4)
        pg.body.addLayout(self.recent_box)
        self.recent_empty = label(_("Nothing has moved yet."), 13, 400, "text3")
        pg.body.addWidget(self.recent_empty)
        pg.finish()
        return pg

    def refresh_qr(self):
        ip = self.app.ip
        url = self.app.server.pair_url(ip)
        self.qr.set_data(url)
        self.url_label.setText(url.split("#")[0])
        self.ip_btn.setText(ip)
        self.ip_btn.setMinimumWidth(self.ip_btn.sizeHint().width())
        self.ip_btn.setVisible(len(self.app.ips) > 1)

    def next_ip(self):
        ips = self.app.ips
        self.app.ip = ips[(ips.index(self.app.ip) + 1) % len(ips)] if self.app.ip in ips else ips[0]
        self.refresh_qr()

    def new_code(self):
        self.app.server.new_pair_code()
        self.refresh_qr()
        show_toast(self, _("The old code no longer works. Phones that are already connected stay connected."), "refresh")

    def copy_link(self):
        QGuiApplication.clipboard().setText(self.app.server.pair_url(self.app.ip))
        show_toast(self, _("Link copied"), "copy")

    def set_status(self):
        online = [d for d in self.app.server.devices.values() if d.get("id") in self.app.server.online_ids()]
        if not online:
            self.status_dot.set_color("text3")
            self.status_text.setText(_("No phone connected yet"))
        else:
            self.status_dot.set_color("green")
            self.status_text.setText(_("{name} is connected", name=online[0]["name"]) if len(online) == 1
                                     else _("{n} phones connected", n=len(online)))

    # -------------------------------------------------------------- transfers
    def build_transfers(self) -> Page:
        pg = Page(_("Transfers"))
        bar = QHBoxLayout()
        bar.setSpacing(8)
        op = Button(_("Open folder"), "standard", "folder")
        op.clicked.connect(lambda: (os.makedirs(self.app.settings.download_dir(), exist_ok=True),
                                    open_path(self.app.settings.download_dir())))
        cl = Button(_("Clear finished"), "subtle", "delete")
        cl.clicked.connect(self.clear_finished)
        bar.addWidget(op)
        bar.addWidget(cl)
        bar.addStretch(1)
        pg.body.addLayout(bar)
        pg.body.addSpacing(8)
        self.tr_box = QVBoxLayout()
        self.tr_box.setSpacing(4)
        pg.body.addLayout(self.tr_box)
        self.tr_empty = label(_("Files from your phone and files your phone downloaded appear here."), 13, 400, "text3", wrap=True)
        pg.body.addWidget(self.tr_empty)
        pg.finish()
        return pg

    def on_transfer(self, tr: dict, quiet: bool = False):
        for box, rows, limit in ((self.tr_box, self.rows, 200), (self.recent_box, self.recent_rows, 4)):
            row = rows.get(tr["id"])
            if row is None:
                row = TransferRow(tr)
                rows[tr["id"]] = row
                box.insertWidget(0, row)
                if not quiet:
                    grow_in(row)
                while len(rows) > limit:
                    oldest = next(iter(rows))
                    rows.pop(oldest).deleteLater()
            else:
                row.update_tr(tr)
        self.tr_empty.setVisible(not self.rows)
        self.recent_empty.setVisible(not self.recent_rows)
        if not quiet and self.stack.current != "transfers" and tr["state"] == "active":
            self.nav.items["transfers"].badge = 1
            self.nav.items["transfers"].update()

    def clear_finished(self):
        for tid in [k for k, r in self.rows.items() if r.tr["state"] != "active"]:
            self.rows.pop(tid).deleteLater()
            if tid in self.recent_rows:
                self.recent_rows.pop(tid).deleteLater()
            self.app.transfers.pop(tid, None)
        self.tr_empty.setVisible(not self.rows)
        self.recent_empty.setVisible(not self.recent_rows)

    # -------------------------------------------------------------- send
    def build_send(self) -> Page:
        pg = Page(_("Send to phone"))
        self.drop = DropZone()
        self.drop.files.connect(self.app.send_files)
        self.drop.pick.clicked.connect(self.pick_files)
        pg.body.addWidget(self.drop)
        pg.section(_("Waiting on your phone"))
        self.out_box = QVBoxLayout()
        self.out_box.setSpacing(4)
        pg.body.addLayout(self.out_box)
        pg.section(_("Text for your phone"))
        tc = Card(radius=8)
        tl = QVBoxLayout(tc)
        tl.setContentsMargins(14, 14, 14, 14)
        self.text_edit = QPlainTextEdit()
        self.text_edit.setPlaceholderText(_("Type or paste…"))
        self.text_edit.setFixedHeight(96)
        tl.addWidget(self.text_edit)
        row = QHBoxLayout()
        row.addStretch(1)
        send = Button(_("Send"), "accent", "send")
        send.clicked.connect(self.send_text)
        row.addWidget(send)
        tl.addLayout(row)
        pg.body.addWidget(tc)
        pg.finish()
        return pg

    def pick_files(self):
        paths, _f = QFileDialog.getOpenFileNames(self, _("Send files to your phone"))
        if paths:
            self.app.send_files(paths)

    def focus_text(self):
        self.go("send")
        QTimer.singleShot(350, self.text_edit.setFocus)

    def send_text(self):
        s = self.text_edit.toPlainText()
        if not s.strip():
            return
        if not self.app.server.online_ids():
            show_toast(self, _("No phone is connected"), "warning", tone="orange")
            return
        self.app.server.broadcast({"t": "text", "s": s})
        self.text_edit.clear()
        show_toast(self, _("Sent to your phone"), "send")

    def refresh_outbox(self):
        while self.out_box.count():
            w = self.out_box.takeAt(0).widget()
            if w:
                w.deleteLater()
        for item in self.app.server.outbox:
            row = Card(radius=6)
            rl = QHBoxLayout(row)
            rl.setContentsMargins(14, 8, 10, 8)
            rl.setSpacing(12)
            g = file_glyph(item["name"])
            rl.addWidget(IconTile(g, 32, FILE_TONES[g]))
            col = QVBoxLayout()
            col.setSpacing(0)
            col.addWidget(label(item["name"], 14, 500))
            col.addWidget(label(f"{human_size(item['size'])}   {ago(item['added'])}", 12, 400, "text2"))
            rl.addLayout(col, 1)
            rm = Button(_("Remove"), "subtle", "cancel", height=30)
            rm.clicked.connect(lambda _=False, i=item["id"]: (self.app.server.remove_outbox(i), self.refresh_outbox()))
            rl.addWidget(rm)
            self.out_box.addWidget(row)
        if not self.app.server.outbox:
            self.out_box.addWidget(label("—", 13, 400, "text3"))

    # -------------------------------------------------------------- shortcut deck
    def build_deck(self) -> Page:
        from .deckui import DeckEditor
        pg = Page(_("Shortcut keys"),
                  _("Your own buttons on the phone, like a Stream Deck. Each one can press keys, type text, open "
                    "apps and links, control media, or do several of these in a row."))
        self.deck_editor = DeckEditor(self.app.settings["deck"], self.app.host.apps.public())
        self.deck_editor.saved.connect(lambda d: self.app.save_deck(d))
        self.deck_editor.test.connect(self.app.test_button)
        pg.body.addWidget(self.deck_editor)
        pg.finish()
        return pg

    # -------------------------------------------------------------- activity
    def build_activity(self) -> Page:
        pg = Page(_("Activity"), _("Everything your phones did on this PC, newest first."))
        bar = QHBoxLayout()
        clear = Button(_("Clear"), "subtle", "delete")
        clear.clicked.connect(self._clear_activity)
        bar.addWidget(clear)
        bar.addStretch(1)
        pg.body.addLayout(bar)
        self.activity_box = QVBoxLayout()
        self.activity_box.setSpacing(2)
        pg.body.addLayout(self.activity_box)
        self.activity_empty = label(_("Nothing yet."), 13, 400, "text3")
        pg.body.addWidget(self.activity_empty)
        for item in self.app.activity.items[-150:]:
            self.add_activity_row(item, animate=False)
        pg.finish()
        return pg

    def add_activity_row(self, item: dict, animate: bool):
        row = Card(radius=6)
        lay = QHBoxLayout(row)
        lay.setContentsMargins(14, 8, 14, 8)
        lay.setSpacing(12)
        lay.addWidget(Glyph(item.get("icon", "info"), 15, "text2"))
        text = label(item.get("text", ""), 13)
        text.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        lay.addWidget(text, 1)
        lay.addWidget(label(time.strftime("%d.%m %H:%M", time.localtime(item.get("ts", 0))), 12, 400, "text3"))
        self.activity_box.insertWidget(0, row)
        if animate:
            grow_in(row)
        while self.activity_box.count() > 200:
            w = self.activity_box.takeAt(self.activity_box.count() - 1).widget()
            if w:
                w.deleteLater()
        self.activity_empty.setVisible(False)

    def _clear_activity(self):
        self.app.activity.clear()
        while self.activity_box.count():
            w = self.activity_box.takeAt(0).widget()
            if w:
                w.deleteLater()
        self.activity_empty.setVisible(True)

    # -------------------------------------------------------------- tour
    def show_tour(self):
        from .tour import Tour
        self._tour = Tour(self, self.app.accent)
        self._tour.finished.connect(lambda: self.app.settings.__setitem__("tour_done", True))
        self._tour.show_over()

    # -------------------------------------------------------------- devices
    def build_devices(self) -> Page:
        pg = Page(_("Devices"))
        pg.section(_("Paired phones"))
        self.dev_box = QVBoxLayout()
        self.dev_box.setSpacing(4)
        pg.body.addLayout(self.dev_box)
        pg.finish()
        return pg

    def refresh_devices(self):
        while self.dev_box.count():
            w = self.dev_box.takeAt(0).widget()
            if w:
                w.deleteLater()
        online = self.app.server.online_ids()
        devs = sorted(self.app.server.devices.values(), key=lambda d: (d.get("id") not in online, -d.get("seen", 0)))
        for d in devs:
            on = d.get("id") in online
            row = Card(radius=6)
            rl = QHBoxLayout(row)
            rl.setContentsMargins(16, 12, 12, 12)
            rl.setSpacing(14)
            rl.addWidget(IconTile("phone", 40, "accent" if on else "text3"))
            col = QVBoxLayout()
            col.setSpacing(2)
            col.addWidget(label(d.get("name", "?"), 15, 600))
            line = QHBoxLayout()
            line.setSpacing(4)
            if on:
                line.addWidget(PulseDot("green", size=14))
                line.addWidget(label(_("Online"), 12, 500, "green"))
            else:
                line.addWidget(label(_("Last seen {ago}", ago=ago(d.get("seen", 0))), 12, 400, "text2"))
            pd = time.strftime("%d.%m.%Y", time.localtime(d.get("paired", 0)))
            line.addWidget(label("   " + _("paired {date}", date=pd), 12, 400, "text3"))
            line.addStretch(1)
            col.addLayout(line)
            rl.addLayout(col, 1)
            ring = Button(_("Ring"), "standard", "ring", height=30)
            ring.setEnabled(on)
            ring.clicked.connect(lambda _=False, dev=d: self.app.ring(dev))
            forget = Button(_("Forget"), "subtle", "delete", height=30)
            forget.clicked.connect(lambda _=False, dev=d: self.forget(dev))
            rl.addWidget(ring)
            rl.addWidget(forget)
            self.dev_box.addWidget(row)
        if not devs:
            self.dev_box.addWidget(label(_("No phones yet. Scan the QR code on the home page to add one."), 13, 400, "text3", wrap=True))
        self.set_status()

    def forget(self, dev: dict):
        from PySide6.QtWidgets import QMessageBox
        box = QMessageBox(self)
        box.setWindowTitle("Bridgely")
        box.setText(_("Forget {name}?", name=dev.get("name")))
        box.setInformativeText(_("It will need to scan the QR code again to connect."))
        box.setStandardButtons(QMessageBox.Yes | QMessageBox.Cancel)
        if box.exec() == QMessageBox.Yes:
            self.app.server.remove_device(dev["id"])
            self.refresh_devices()

    # -------------------------------------------------------------- settings
    def build_settings(self) -> Page:
        s = self.app.settings
        pg = Page(_("Settings"))
        pg.section(_("General"))
        lang = Segmented([("tr", "Türkçe"), ("en", "English")], s["lang"])
        lang.changed.connect(self.app.set_language)
        pg.body.addWidget(SettingRow("language", _("Language"), "", lang))
        theme = Segmented([("system", _("System")), ("dark", _("Dark")), ("light", _("Light"))], s["theme"])
        theme.changed.connect(self.app.set_theme)
        pg.body.addWidget(SettingRow("brush", _("Theme"), "", theme))
        auto = Toggle(winapi.autostart_enabled(APP_ID))
        auto.toggled.connect(lambda on: winapi.set_autostart(on, APP_ID))
        pg.body.addWidget(SettingRow("startup", _("Start with Windows"), _("Runs quietly in the tray"), auto))
        sendto = Toggle(bool(s["sendto"]))
        sendto.toggled.connect(self.app.set_sendto)
        pg.body.addWidget(SettingRow("send", _("\"Send to\" menu"), _("Right-click any file › Send to › Bridgely"), sendto))
        tray = Toggle(bool(s["close_to_tray"]))
        tray.toggled.connect(lambda on: s.__setitem__("close_to_tray", on))
        pg.body.addWidget(SettingRow("dismiss", _("Keep running when closed"), _("The window hides to the tray"), tray))

        pg.section(_("What your phone may do"))
        for perm, glyph, title, desc in (
                ("files", "doc", _("Send and receive files"), ""),
                ("clipboard", "clipboard", _("Clipboard and links"), _("Share what you copy, open links")),
                ("input", "mouse", _("Mouse and keyboard"), _("Touchpad, typing, shortcuts")),
                ("media", "play", _("Media keys"), _("Play, pause, volume, slides")),
                ("power", "power", _("Power"), _("Lock, sleep, restart, shut down")),
                ("screen", "screen", _("See the screen"), _("Live view and screenshots")),
                ("stats", "chart", _("PC status"), _("CPU, memory, disk, battery, network")),
                ("browse", "folder", _("Browse PC folders"), _("Desktop, Documents, Downloads, Pictures, Videos, Music")),
                ("deck", "keyboard", _("Shortcut keys"), _("Run the buttons on the Shortcut keys page")),
                ("apps", "app", _("Open apps and links"), _("Start programs from the phone"))):
            t = Toggle(bool(s["perms"].get(perm)))
            t.toggled.connect(lambda on, p=perm: self.app.set_perm(p, on))
            pg.body.addWidget(SettingRow(glyph, title, desc, t))

        pg.section(_("Automations"))
        auto = dict(s["auto"])

        def set_auto(key, val):
            a = dict(self.app.settings["auto"])
            a[key] = val
            self.app.settings["auto"] = a
        for key, glyph, title, desc in (
                ("lock_on_leave", "lock", _("Lock the PC when my phone leaves"),
                 _("After {n} seconds without a connected phone", n=auto.get("leave_delay", 30))),
                ("battery", "power", _("Tell my phone about the PC battery"), _("Low (20%) and fully charged")),
                ("downloads", "download", _("Tell my phone when a download finishes"), _("Watches the Downloads folder")),
                ("process", "cancel", _("Tell my phone when a watched program closes"),
                 _("Pick programs on the phone under PC › Programs"))):
            t = Toggle(bool(auto.get(key)))
            t.toggled.connect(lambda on, k=key: set_auto(k, on))
            pg.body.addWidget(SettingRow(glyph, title, desc, t))

        pg.section(_("Files"))
        box = QWidget()
        bl = QHBoxLayout(box)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(6)
        ch = Button(_("Change"), "standard", "folder")
        bl.addWidget(ch)
        self.dl_row = SettingRow("download", _("Save incoming files to"), s.download_dir(), box)
        ch.clicked.connect(self.change_folder)
        pg.body.addWidget(self.dl_row)
        addf = Button(_("Add folder"), "standard", "add")
        addf.clicked.connect(self.add_browse_folder)
        extra = ", ".join(s["browse_extra"]) or _("None")
        self.browse_row = SettingRow("folder", _("More folders the phone may browse"), extra, addf)
        pg.body.addWidget(self.browse_row)

        pg.section(_("Connection"))
        pbox = QWidget()
        pl = QHBoxLayout(pbox)
        pl.setContentsMargins(0, 0, 0, 0)
        pl.setSpacing(6)
        self.port_spin = QSpinBox()
        self.port_spin.setRange(1024, 65535)
        self.port_spin.setValue(int(s["port"]))
        self.port_spin.setFixedWidth(100)
        apply_ = Button(_("Apply"), "standard")
        apply_.clicked.connect(lambda: self.app.set_port(self.port_spin.value()))
        pl.addWidget(self.port_spin)
        pl.addWidget(apply_)
        pg.body.addWidget(SettingRow("plug", _("Port"), f"http://{self.app.ip}:{self.app.server.port}", pbox))

        pg.section(_("About"))
        gh = Button(_("Open source on GitHub"), "standard", "link")
        gh.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(GITHUB)))
        pg.body.addWidget(SettingRow("info", "Bridgely", _("Version {v}", v=__version__), gh))
        df = Button(_("Open folder"), "subtle", "folder")
        df.clicked.connect(lambda: open_path(winapi.data_dir()))
        pg.body.addWidget(SettingRow("folder", _("Data folder"), winapi.data_dir(), df))
        pg.finish()
        return pg

    def add_browse_folder(self):
        d = QFileDialog.getExistingDirectory(self, _("More folders the phone may browse"))
        if d:
            extra = list(self.app.settings["browse_extra"]) + [d]
            self.app.settings["browse_extra"] = extra[-8:]
            self.browse_row.desc.setText(", ".join(self.app.settings["browse_extra"]))

    def change_folder(self):
        d = QFileDialog.getExistingDirectory(self, _("Save incoming files to"), self.app.settings.download_dir())
        if d:
            self.app.settings["download_dir"] = d
            self.dl_row.desc.setText(d)

    # -------------------------------------------------------------- window events
    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()
            if self.stack.current != "send":
                self.go("send")
            self.drop.set_over(True)

    def dragLeaveEvent(self, e):
        self.drop.set_over(False)

    def dropEvent(self, e):
        self.drop.set_over(False)
        paths = [u.toLocalFile() for u in e.mimeData().urls() if u.isLocalFile()]
        if paths:
            self.app.send_files(paths)

    def closeEvent(self, e):
        if self.app.settings["close_to_tray"] and self.app.tray.isVisible():
            e.ignore()
            self.hide()
            if not self.app.settings["tray_tip_shown"]:
                self.app.settings["tray_tip_shown"] = True
                self.app.tray.showMessage("Bridgely", _("Bridgely keeps running here. Right-click for options."),
                                          self.app.icon, 4000)
        else:
            e.accept()
            self.app.quit_app()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        W.restack(self) if getattr(self, "_toasts", None) else None
        tour = getattr(self, "_tour", None)
        if tour is not None and tour.isVisible():
            tour.setGeometry(self.rect())

    def paintEvent(self, e):
        p = QPainter(self)
        p.fillRect(self.rect(), c("bg"))
        # content area sits on a slightly raised layer, like Windows Settings
        x = self.nav.width()
        r = QRectF(x, 0, self.width() - x + 12, self.height() + 12)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(c("stroke"), 1))
        p.setBrush(QColor(255, 255, 255, 6) if W.DARK_MODE else QColor(255, 255, 255, 120))
        p.drawRoundedRect(r, 8, 8)
        p.end()

    def showEvent(self, e):
        super().showEvent(e)
        QTimer.singleShot(0, self._native_frame)

    def _native_frame(self):
        if sys.platform != "win32":
            return
        try:
            import ctypes
            hwnd = int(self.winId())
            dwm = ctypes.windll.dwmapi
            dark = ctypes.c_int(1 if W.DARK_MODE else 0)
            dwm.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(dark), 4)  # dark title bar
            col = QColor(c("bg"))
            ref = ctypes.c_int(col.red() | (col.green() << 8) | (col.blue() << 16))
            dwm.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(ref), 4)  # caption colour = window (Win 11)
        except Exception:
            pass


# ====================================================================== activity log
class ActivityLog:
    def __init__(self, path: str):
        self.path = path
        self.items: list[dict] = []
        try:
            with open(path, encoding="utf-8") as f:
                self.items = json.load(f)[-500:]
        except (OSError, ValueError):
            pass
        self._dirty = False
        self._timer = None

    def add(self, icon: str, text: str) -> dict:
        item = {"ts": time.time(), "icon": icon, "text": text}
        self.items.append(item)
        self.items = self.items[-500:]
        self.save()
        return item

    def save(self):
        try:
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.items, f, ensure_ascii=False)
            os.replace(tmp, self.path)
        except OSError:
            pass

    def clear(self):
        self.items = []
        self.save()


# ====================================================================== application
class Bridgely(QObject):
    zipDone = Signal(str)

    def __init__(self, qapp: QApplication, background: bool, send_paths: list[str]):
        super().__init__()
        self.zipDone.connect(lambda path: (self.server.add_outbox(path), self.window.refresh_outbox()))
        self.qapp = qapp
        self.settings = Settings()
        i18n.set_lang(self.settings["lang"])
        W.init_fonts()
        self.accent = winapi.system_accent() or "#0078d4"
        self.apply_palette()
        self.icon = app_icon(self.accent)
        qapp.setWindowIcon(self.icon)
        qapp.setFont(font(14))
        self.transfers: dict[str, dict] = {}
        self._toasted: set[str] = set()
        self.ips = lan_ips()
        self.ip = self.ips[0]

        if not self.settings["deck"]:
            self.settings["deck"] = deckmod.default_deck(i18n.LANG)
        self.activity = ActivityLog(os.path.join(winapi.data_dir(), "activity.json"))
        self.host = QtHost(self.settings, self.accent)
        for s in (180, 192, 512):
            self.host.icons[s] = self._png(app_icon_pixmap(s, self.accent))
        self.server = BridgeServer(self.host, devices=dict(self.settings["devices"]), port=int(self.settings["port"]),
                                   state_dir=winapi.data_dir())
        self.host.server = self.server
        port_err = None
        try:
            used = self.server.start()
            if used != int(self.settings["port"]):
                port_err = _("Port {port} is busy. Bridgely is using {used}.", port=self.settings["port"], used=used)
        except OSError as exc:
            winapi.message_box("Bridgely", _("Couldn't start the connection server") + f"\n\n{exc}")
            raise SystemExit(1)

        self.host.transferSig.connect(self.on_transfer)
        self.host.deviceSig.connect(self.on_device)
        self.host.devicesSig.connect(self.save_devices)
        self.host.clipSig.connect(self.on_phone_clip)
        self.host.powerSig.connect(self.on_power)
        self.host.foundSig.connect(self.on_found)
        self.host.shotReq.connect(self.take_shot)
        self.host.typedSig.connect(lambda d: self.activity_add("keyboard", _("{device} typed on your PC", device=d.get("name"))))
        self.host.noteSig.connect(self.add_note)
        self.host.deckSig.connect(lambda d: self.save_deck(d, from_phone=True))
        self.host.logSig.connect(self.activity_add)
        self.host.appsLoaded.connect(self._make_app_icons)
        self.notes: dict[str, object] = {}
        for n in list(self.settings["notes"]):
            self.add_note(n, restore=True)
        self.watchers = Watchers(self.on_watch_event, lambda: self.settings["auto"])
        self.host.watchers = self.watchers
        self._watch_timer = timer(self, 5000, self.watchers.tick)
        self._watch_timer.start()
        self._leave_timer = timer(self, 30000, self._lock_if_alone, single=True)
        threading.Thread(target=self._media_loop, daemon=True, name="bridgely-media-push").start()

        self.clipboard = QGuiApplication.clipboard()
        self._clip_timer = timer(self, 180, self._push_clip, True)
        self.clipboard.dataChanged.connect(self._clip_timer.start)
        self._push_clip()

        self.window = MainWindow(self)
        self.make_tray()
        self.listen_single_instance()
        if self.settings["sendto"]:
            QTimer.singleShot(1500, lambda: self.set_sendto(True, quiet=True))
        self._ip_timer = timer(self, 15000, self._check_ips)
        self._ip_timer.start()
        if not background:
            self.window.show()
            if not self.settings["tour_done"]:
                QTimer.singleShot(700, self.window.show_tour)
        if send_paths:
            QTimer.singleShot(300, lambda: self.send_files(send_paths))
        if port_err:
            QTimer.singleShot(600, lambda: show_toast(self.window, port_err, "warning", ms=7000, tone="orange"))

    # -------------------------------------------------------------- look
    def apply_palette(self):
        theme = self.settings["theme"]
        dark = winapi.system_dark() if theme == "system" else theme == "dark"
        W.set_palette(dark, self.accent, False)

    def stylesheet(self) -> str:
        P = W.P
        return f"""
        QWidget {{ color: {P['text']}; }}
        QScrollArea, QScrollArea > QWidget > QWidget#pageInner, QWidget#pageInner {{ background: transparent; border: 0; }}
        QScrollBar:vertical {{ background: transparent; width: 10px; margin: 4px 2px; }}
        QScrollBar::handle:vertical {{ background: {P['text3']}; border-radius: 3px; min-height: 30px; margin: 0 2px; }}
        QScrollBar::handle:vertical:hover {{ background: {P['text2']}; margin: 0; }}
        QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page {{ height: 0; background: none; }}
        QPlainTextEdit, QSpinBox {{ background: {P['card2']}; border: 1px solid {P['stroke2']}; border-bottom: 1px solid {P['text3']};
            border-radius: 5px; padding: 6px 8px; selection-background-color: {P['accent']}; selection-color: {P['on_accent']};
            font-size: 14px; }}
        QPlainTextEdit:focus, QSpinBox:focus {{ border-bottom: 2px solid {P['accent']}; }}
        QSpinBox::up-button, QSpinBox::down-button {{ width: 0; border: 0; }}
        QToolTip {{ background: {P['card2']}; color: {P['text']}; border: 1px solid {P['stroke2']}; padding: 4px 8px; border-radius: 4px; }}
        QMenu {{ background: {P['card2']}; border: 1px solid {P['stroke2']}; border-radius: 8px; padding: 4px; }}
        QMenu::item {{ padding: 7px 28px 7px 12px; border-radius: 4px; margin: 1px 0; }}
        QMenu::item:selected {{ background: {P['hover']}; }}
        QMenu::separator {{ height: 1px; background: {P['stroke2']}; margin: 4px 6px; }}
        QMessageBox, QDialog {{ background: {P['bg']}; }}
        QMessageBox QLabel {{ color: {P['text']}; }}
        QMessageBox QPushButton {{ background: {P['card2']}; border: 1px solid {P['stroke2']}; border-radius: 5px; padding: 6px 18px; min-width: 70px; }}
        """

    def rebuild(self):
        self.apply_palette()
        self.qapp.setStyleSheet("")
        self.window.build()
        self.window.update()
        self.window._native_frame()
        self.make_tray_menu()

    def set_language(self, lang: str):
        self.settings["lang"] = lang
        i18n.set_lang(lang)
        # rebuild after the click has finished: the control that was clicked gets replaced
        QTimer.singleShot(220, lambda: (self.rebuild(), self.window.go("settings")))

    def set_theme(self, theme: str):
        self.settings["theme"] = theme
        QTimer.singleShot(220, lambda: (self.rebuild(), self.window.go("settings")))

    def set_perm(self, perm: str, on: bool):
        perms = dict(self.settings["perms"])
        perms[perm] = on
        self.settings["perms"] = perms
        self.server.broadcast({"t": "perms", "perms": {p: self.host.allowed(p) for p in perms}})
        if perm == "clipboard" and on:
            self._push_clip()

    def set_port(self, port: int):
        if port == self.server.port:
            return
        self.settings["port"] = port
        self.server.stop()
        old_outbox = self.server.outbox
        self.server = BridgeServer(self.host, devices=dict(self.settings["devices"]), port=port)
        self.server.outbox = old_outbox
        self.server.start()
        QTimer.singleShot(0, lambda: (self.window.build(), self.window.go("settings")))

    def set_sendto(self, on: bool, quiet: bool = False):
        if sys.platform != "win32":
            return
        if not quiet:
            self.settings["sendto"] = on
        folder = os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "SendTo")
        lnk = os.path.join(folder, "Bridgely.lnk")
        if not on:
            try:
                os.remove(lnk)
            except OSError:
                pass
            return
        if os.path.exists(lnk):
            return
        exe, args = winapi.launch_target()
        icon = exe if getattr(sys, "frozen", False) else self._ico_path()
        winapi.create_shortcut(lnk, exe, (args + " --send").strip(), icon, os.path.dirname(exe),
                               _("Send files to your phone"))

    def _ico_path(self) -> str:
        path = os.path.join(winapi.data_dir(), "bridgely.ico")
        if not os.path.exists(path):
            with open(path, "wb") as f:
                f.write(winapi.png_to_ico(self._png(app_icon_pixmap(256, self.accent))))
        return path

    @staticmethod
    def _png(pm) -> bytes:
        ba = QByteArray()
        buf = QBuffer(ba)
        buf.open(QIODevice.WriteOnly)
        pm.save(buf, "PNG")
        return bytes(ba)

    # -------------------------------------------------------------- tray
    def make_tray(self):
        self.tray = QSystemTrayIcon(self.icon, self)
        self.tray.setToolTip("Bridgely")
        self.tray.activated.connect(lambda r: self.show_window() if r in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick) else None)
        self.tray.messageClicked.connect(self.show_window)
        self.make_tray_menu()
        self.tray.show()

    def make_tray_menu(self):
        m = QMenu()
        m.setStyleSheet(self.stylesheet())
        m.addAction(_("Show Bridgely"), self.show_window)
        m.addAction(_("Send a file"), lambda: (self.show_window(), self.window.pick_files()))
        m.addAction(_("Find my phone"), lambda: self.ring(None))
        m.addAction(_("Open the copied link on the phone"), self.link_to_phone)
        m.addSeparator()
        m.addAction(_("Quit"), self.quit_app)
        self._menu = m
        self.tray.setContextMenu(m)

    def show_window(self):
        self.window.showNormal()
        self.window.raise_()
        self.window.activateWindow()

    def quit_app(self):
        winput.release_all()
        self.server.stop()
        self.tray.hide()
        self.qapp.quit()

    # -------------------------------------------------------------- single instance
    def listen_single_instance(self):
        name = f"Bridgely-{getpass.getuser()}"
        QLocalServer.removeServer(name)
        self.local = QLocalServer(self)
        self.local.newConnection.connect(self._on_local)
        self.local.listen(name)

    def _on_local(self):
        sock = self.local.nextPendingConnection()

        def read():
            try:
                msg = json.loads(bytes(sock.readAll()).decode("utf-8") or "{}")
            except ValueError:
                msg = {}
            if msg.get("send"):
                self.send_files(msg["send"])
            elif not msg.get("background"):
                self.show_window()
        sock.readyRead.connect(read)

    # -------------------------------------------------------------- events from phones
    def on_transfer(self, tr: dict):
        self.transfers[tr["id"]] = tr
        self.window.on_transfer(tr)
        if tr["state"] == "done" and tr["id"] not in self._toasted:
            self._toasted.add(tr["id"])
            self.activity_add("download" if tr["dir"] == "in" else "upload",
                              (_("{name} received", name=tr["name"]) if tr["dir"] == "in"
                               else _("{device} downloaded {name}", device=tr.get("device"), name=tr["name"])))
        if tr["state"] == "done" and tr["dir"] == "in" and tr["id"] not in getattr(self, "_toasted_in", set()):
            self._toasted_in = getattr(self, "_toasted_in", set()) | {tr["id"]}
            path = tr["path"]
            msg = _("{name} received", name=tr["name"])
            if self.window.isVisible() and not self.window.isMinimized():
                show_toast(self.window, msg, "download",
                           [(_("Open"), lambda: open_path(path)), (_("Show in folder"), lambda: show_in_folder(path))],
                           ms=6000)
            else:
                self.tray.showMessage("Bridgely", f"{msg}\n{_('From {device}', device=tr.get('device'))}", self.icon, 4000)

    def on_device(self, kind: str, dev: dict):
        self.window.refresh_devices()
        name = dev.get("name") or "?"
        if kind == "online":
            self._leave_timer.stop()
            self.activity_add("phone", _("{device} connected", device=name))
        elif kind == "offline":
            self.activity_add("phone", _("{device} disconnected", device=name))
            if self.settings["auto"].get("lock_on_leave"):
                self._leave_timer.start(int(self.settings["auto"].get("leave_delay", 30)) * 1000)
        elif kind == "paired":
            self.activity_add("add", _("New phone paired: {device}", device=name))
        if kind == "paired":
            self.window.qr.set_connected(True)
            show_toast(self.window, _("New phone paired: {device}", device=dev.get("name")), "phone")
            # one QR, one phone: issue a fresh code so a photo of the screen can't pair later
            self.server.new_pair_code()
            QTimer.singleShot(2800, self.window.refresh_qr)
        elif kind == "online":
            if self.window.isVisible():
                self.window.qr.set_connected(True)

    def save_devices(self):
        self.settings["devices"] = dict(self.server.devices)
        self.window.refresh_devices()

    def on_phone_clip(self, text: str, dev: dict):
        self.clipboard.setText(text)
        if dev.get("name") != "Bridgely":
            show_toast(self.window, _("{device} copied to your clipboard", device=dev.get("name")), "clipboard")
            self.activity_add("clipboard", _("{device} copied to your clipboard", device=dev.get("name")))

    def _push_clip(self):
        md = self.clipboard.mimeData()
        if md is None or not md.hasText() or not self.host.allowed("clipboard"):
            return
        text = md.text()
        if text and len(text) <= 100_000:
            self.server.push_clip(text)

    def take_shot(self, job: dict):
        try:
            screen = QGuiApplication.primaryScreen()
            pm = screen.grabWindow(0)
            if pm.width() > job["w"]:
                pm = pm.scaledToWidth(job["w"], Qt.SmoothTransformation)
            ba = QByteArray()
            buf = QBuffer(ba)
            buf.open(QIODevice.WriteOnly)
            pm.save(buf, "JPG", int(job["q"]))
            job["data"] = bytes(ba)
        finally:
            job["ev"].set()

    def on_power(self, kind: str, delay: float, dev: dict):
        name = dev.get("name") or "?"
        if kind == "cancel":
            if sys.platform == "win32":
                subprocess.Popen(["shutdown", "/a"], creationflags=0x08000000)
            self.host.scheduled_at = None
            self.server.broadcast({"t": "scheduled", "at": None})
            show_toast(self.window, _("Scheduled shutdown cancelled"), "power")
            return
        if kind == "shutdown" and delay > 0:
            if sys.platform == "win32":
                subprocess.Popen(["shutdown", "/s", "/t", str(int(delay))], creationflags=0x08000000)
            self.host.scheduled_at = time.time() + delay
            self.server.broadcast({"t": "scheduled", "at": self.host.scheduled_at})
            when = time.strftime("%H:%M", time.localtime(self.host.scheduled_at))
            show_toast(self.window, _("Shutdown scheduled for {time}", time=when), "power", ms=6000)
            self.tray.showMessage("Bridgely", _("Shutdown scheduled for {time}", time=when), self.icon, 5000)
            return
        cd = Countdown(kind, name, 10 if kind != "sleep" else 5)

        def finish(go: bool):
            if not go:
                return
            winput.release_all()
            if kind == "sleep":
                winput.sleep()
            else:
                self.server.stop()
                winput.shutdown(restart=kind == "restart")
        cd.done.connect(finish)
        cd.show()
        cd.raise_()
        self._countdown = cd

    def on_found(self, dev: dict):
        show_toast(self.window, _("{name} was found", name=dev.get("name")), "check", tone="green")

    # -------------------------------------------------------------- new features
    def activity_add(self, icon: str, text: str):
        item = self.activity.add(icon, text)
        if hasattr(self.window, "activity_box"):
            self.window.add_activity_row(item, animate=True)

    def save_deck(self, deck: dict, from_phone: bool = False):
        clean = deckmod.sanitize(deck, self.settings["deck"], allow_commands=not from_phone)
        self.settings["deck"] = clean
        self.server.broadcast({"t": "deck", "deck": clean})
        if from_phone and hasattr(self.window, "deck_editor"):
            self.window.deck_editor.set_deck(clean)

    def test_button(self, button: dict):
        blocked = self.host.runner.run(button)
        if blocked:
            show_toast(self.window, _("Turned off in Settings: {perm}", perm=blocked), "warning", tone="orange")

    def add_note(self, data: dict, restore: bool = False):
        from .notes import StickyNote
        note = StickyNote(data)
        if data.get("x") is None:
            scr = QGuiApplication.primaryScreen().availableGeometry()
            n = len(self.notes)
            note.move(scr.right() - note.width() - 40 - 24 * n, scr.top() + 60 + 24 * n)
        note.changed.connect(self._note_changed)
        note.removed.connect(self._note_removed)
        self.notes[note.data["id"]] = note
        note.show()
        if not restore:
            self._note_changed(dict(note.data, x=note.x(), y=note.y()))
            self.activity_add("note", _("{device} left a note on the desktop", device=data.get("from") or "?"))

    def _note_changed(self, d: dict):
        notes = [n for n in self.settings["notes"] if n.get("id") != d["id"]] + [d]
        self.settings["notes"] = notes[-30:]

    def _note_removed(self, nid: str):
        self.notes.pop(nid, None)
        self.settings["notes"] = [n for n in self.settings["notes"] if n.get("id") != nid]

    def on_watch_event(self, kind: str, key: str, body: str):
        self.server.broadcast({"t": "notify", "kind": kind, "key": key, "body": body, "ts": time.time()})
        icon = {"battery": "power", "process": "cancel", "download": "download"}.get(kind, "info")
        self.activity_add(icon, f"{_(key)}: {body}")

    def _media_loop(self):
        tick = 0
        while True:
            time.sleep(1.5)
            tick += 1
            try:
                if not self.server.running or not self.server.has_sub("media"):
                    continue
                if self.host.volume.available and self.host.allowed("media"):
                    self.server.broadcast({"t": "volume", **self.host.volume.read()}, sub="media")
                if self.host.np.available and tick % 2 == 0:
                    self.server.broadcast({"t": "np", **self.host.np.state}, sub="media")
            except Exception:
                pass

    def _make_app_icons(self):
        """Program icons for the phone's app grid, made a few at a time so the window stays smooth."""
        from PySide6.QtCore import QFileInfo
        from PySide6.QtWidgets import QFileIconProvider
        provider = QFileIconProvider()
        todo = [a for a in self.host.apps.items if a.get("path")]

        def step():
            for _i in range(6):
                if not todo:
                    t.stop()
                    return
                a = todo.pop(0)
                try:
                    pm = provider.icon(QFileInfo(a["path"])).pixmap(64, 64)
                    if not pm.isNull():
                        self.host.app_icons[a["id"]] = self._png(pm)
                except Exception:
                    pass
        t = timer(self, 30, step)
        t.start()
        self._icon_timer = t
        if hasattr(self.window, "deck_editor"):
            self.window.deck_editor.apps = self.host.apps.public()

    def _lock_if_alone(self):
        if self.settings["auto"].get("lock_on_leave") and not self.server.online_ids():
            winput.lock()
            self.activity_add("lock", _("PC locked because your phone left"))

    def link_to_phone(self):
        text = self.clipboard.text().strip()
        if not text.lower().startswith(("http://", "https://")):
            show_toast(self.window, _("There is no link on the clipboard"), "warning", tone="orange")
            return
        if not self.server.online_ids():
            show_toast(self.window, _("No phone is connected"), "warning", tone="orange")
            return
        self.server.broadcast({"t": "link", "url": text})
        show_toast(self.window, _("Sent to your phone"), "link")

    # -------------------------------------------------------------- actions
    def send_files(self, paths: list[str]):
        added = 0
        for p in paths:
            if os.path.isdir(p):
                self._zip_folder(p)
            elif self.server.add_outbox(p):
                added += 1
        self.window.refresh_outbox()
        if added:
            if not self.window.isVisible():
                self.show_window()
            self.window.go("send")
            show_toast(self.window, _("Added for your phone") + f"  ({added})", "send")

    def _zip_folder(self, folder: str):
        """Folders go to the phone as one .zip, made in the background."""
        import tempfile
        import zipfile
        show_toast(self.window, _("Packing {name}…", name=os.path.basename(folder)), "folder")
        out_dir = os.path.join(tempfile.gettempdir(), "Bridgely-zips")
        os.makedirs(out_dir, exist_ok=True)
        target = os.path.join(out_dir, (os.path.basename(folder.rstrip("\\/")) or "klasor") + ".zip")

        def work():
            try:
                with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=5) as z:
                    for root, _d, files in os.walk(folder):
                        for f in files:
                            full = os.path.join(root, f)
                            z.write(full, os.path.relpath(full, os.path.dirname(folder)))
                self.zipDone.emit(target)
            except OSError:
                pass
        threading.Thread(target=work, daemon=True).start()

    def ring(self, dev: dict | None):
        if not self.server.online_ids():
            show_toast(self.window, _("No phone is connected"), "warning", tone="orange")
            return
        self.server.send_to(dev.get("id") if dev else None, {"t": "ring"})
        name = dev.get("name") if dev else _("Find my phone")
        show_toast(self.window, _("Ringing {name}…", name=name), "ring",
                   [(_("Stop"), lambda: self.server.send_to(dev.get("id") if dev else None, {"t": "ring_stop"}))],
                   ms=10000)

    def _check_ips(self):
        ips = lan_ips()
        if ips != self.ips:
            self.ips = ips
            if self.ip not in ips:
                self.ip = ips[0]
            self.window.refresh_qr()


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv if argv is None else argv)
    send_paths: list[str] = []
    if "--send" in argv:
        send_paths = [os.path.abspath(a) for a in argv[argv.index("--send") + 1:] if not a.startswith("--")]
    background = "--background" in argv

    if hasattr(Qt, "HighDpiScaleFactorRoundingPolicy"):
        QGuiApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Bridgely.App")
        except Exception:
            pass
    qapp = QApplication(argv[:1])
    qapp.setApplicationName("Bridgely")
    qapp.setQuitOnLastWindowClosed(False)

    if "--write-icon" in argv:  # build.bat: the .ico for the exe and the installer
        path = argv[argv.index("--write-icon") + 1]
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "wb") as f:
            f.write(winapi.png_to_ico(Bridgely._png(app_icon_pixmap(256, "#0078d4"))))
        return 0
    if "--install" in argv:  # install.bat: Start menu + desktop shortcuts, start with Windows
        exe, args = winapi.launch_target()
        ico = os.path.join(winapi.data_dir(), "bridgely.ico")
        os.makedirs(winapi.data_dir(), exist_ok=True)
        with open(ico, "wb") as f:
            f.write(winapi.png_to_ico(Bridgely._png(app_icon_pixmap(256, winapi.system_accent() or "#0078d4"))))
        for folder in (winapi.known_folder("programs"), winapi.known_folder("desktop")):
            winapi.create_shortcut(os.path.join(folder, "Bridgely.lnk"), exe, args, ico, os.path.dirname(exe),
                                   "Bridgely")
        winapi.set_autostart(True, APP_ID)
        return 0

    # Already running? Hand over the files (or just show the window) and leave.
    sock = QLocalSocket()
    sock.connectToServer(f"Bridgely-{getpass.getuser()}")
    if sock.waitForConnected(400):
        sock.write(json.dumps({"send": send_paths} if send_paths else {"show": True, "background": background}).encode())
        sock.flush()
        sock.waitForBytesWritten(1000)
        sock.disconnectFromServer()
        return 0

    app = Bridgely(qapp, background, send_paths)
    qapp._bridgely = app  # keep alive
    return qapp.exec()
