"""The shortcut deck editor on the PC: pages, a grid of buttons and an editor for the selected one."""

from __future__ import annotations

import copy

from PySide6.QtCore import QByteArray, QEasingCurve, QPointF, QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (QComboBox, QDialog, QGridLayout, QHBoxLayout, QInputDialog, QLineEdit, QMenu,
                               QPlainTextEdit, QScrollArea, QSizePolicy, QSpinBox, QFrame, QVBoxLayout, QWidget)

try:
    from PySide6.QtSvg import QSvgRenderer
except ImportError:  # very old PySide6 builds
    QSvgRenderer = None

from . import deck as D
from . import widgets as W
from .i18n import _
from .widgets import Button, Card, Glyph, c, font, kv, label, va

_cache: dict = {}


def icon_pixmap(name: str, size: int, color: str = "#ffffff") -> QPixmap:
    key = (name, size, color)
    if key in _cache:
        return _cache[key]
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    inner = D.ICONS.get(name) or D.ICONS.get("bolt", "")
    if QSvgRenderer is not None and inner:
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" '
               f'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{inner}</svg>')
        r = QSvgRenderer(QByteArray(svg.encode()))
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        r.render(p, QRectF(0, 0, size, size))
        p.end()
    _cache[key] = pm
    return pm


KEY_NAMES = {}


def _key_names():
    if KEY_NAMES:
        return KEY_NAMES
    for i in range(26):
        KEY_NAMES[int(kv(Qt.Key_A)) + i] = chr(ord("a") + i)
    for i in range(10):
        KEY_NAMES[int(kv(Qt.Key_0)) + i] = str(i)
    for i in range(12):
        KEY_NAMES[int(kv(Qt.Key_F1)) + i] = f"f{i + 1}"
    for qk, n in ((Qt.Key_Left, "left"), (Qt.Key_Right, "right"), (Qt.Key_Up, "up"), (Qt.Key_Down, "down"),
                  (Qt.Key_Return, "enter"), (Qt.Key_Enter, "enter"), (Qt.Key_Escape, "esc"), (Qt.Key_Tab, "tab"),
                  (Qt.Key_Backspace, "backspace"), (Qt.Key_Delete, "delete"), (Qt.Key_Home, "home"),
                  (Qt.Key_End, "end"), (Qt.Key_PageUp, "pageup"), (Qt.Key_PageDown, "pagedown"),
                  (Qt.Key_Space, "space"), (Qt.Key_Insert, "insert"), (Qt.Key_Print, "printscreen"),
                  (Qt.Key_Plus, "+"), (Qt.Key_Equal, "+"), (Qt.Key_Minus, "-"), (Qt.Key_Period, "."),
                  (Qt.Key_Comma, ",")):
        KEY_NAMES[int(kv(qk))] = n
    return KEY_NAMES


def pretty_keys(keys: list[str]) -> str:
    nice = {"ctrl": "Ctrl", "alt": "Alt", "shift": "Shift", "win": "Win", "esc": "Esc", "enter": "Enter",
            "tab": "Tab", "space": "Space", "left": "←", "right": "→", "up": "↑", "down": "↓",
            "backspace": "Backspace", "delete": "Del", "pageup": "PgUp", "pagedown": "PgDn"}
    return " + ".join(nice.get(k, k.upper()) for k in keys)


class KeyRecorder(QLineEdit):
    """Click, then press the shortcut. Typing 'ctrl+shift+s' by hand works too."""
    changed = Signal(list)

    def __init__(self, keys: list[str]):
        super().__init__("+".join(keys))
        self.setPlaceholderText(_("Click and press keys"))
        self.editingFinished.connect(lambda: self.changed.emit(self.keys()))

    def keys(self) -> list[str]:
        return [k.strip().lower() for k in self.text().replace(" ", "").split("+") if k.strip()]

    def keyPressEvent(self, e):
        k = int(kv(e.key()))
        mods = e.modifiers()
        if k in (int(kv(Qt.Key_Control)), int(kv(Qt.Key_Shift)), int(kv(Qt.Key_Alt)), int(kv(Qt.Key_Meta))):
            return
        name = _key_names().get(k)
        if not name:
            return super().keyPressEvent(e)
        out = []
        m = int(kv(mods))
        if m & int(kv(Qt.ControlModifier)):
            out.append("ctrl")
        if m & int(kv(Qt.AltModifier)):
            out.append("alt")
        if m & int(kv(Qt.ShiftModifier)):
            out.append("shift")
        if m & int(kv(Qt.MetaModifier)):
            out.append("win")
        if not out and name in ("backspace", "delete") and self.text():
            self.clear()
            self.changed.emit([])
            return
        out.append(name)
        self.setText("+".join(out))
        self.changed.emit(out)


class DeckTile(QWidget):
    clicked = Signal(str)

    def __init__(self, button: dict | None, size: int = 104):
        super().__init__()
        self.button = button
        self.setFixedSize(size, size)
        self.setCursor(Qt.PointingHandCursor)
        self.selected = False
        self._h = 0.0
        self._a = va(self, 140)
        self._a.valueChanged.connect(lambda v: (setattr(self, "_h", float(v)), self.update()))
        self.setAttribute(Qt.WA_Hover)

    def enterEvent(self, e):
        self._a.stop(); self._a.setStartValue(self._h); self._a.setEndValue(1.0); self._a.start()

    def leaveEvent(self, e):
        self._a.stop(); self._a.setStartValue(self._h); self._a.setEndValue(0.0); self._a.start()

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit(self.button["id"] if self.button else "")

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        lift = 2 * self._h
        r = QRectF(4, 4 - lift, self.width() - 8, self.height() - 8)
        if self.button is None:  # the "+" tile
            pen = QPen(c("stroke2"), 1.5, Qt.DashLine)
            p.setPen(pen); p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(r, 16, 16)
            p.setPen(QPen(c("text2"), 2, Qt.SolidLine, Qt.RoundCap))
            cx, cy = r.center().x(), r.center().y()
            p.drawLine(QPointF(cx - 10, cy), QPointF(cx + 10, cy))
            p.drawLine(QPointF(cx, cy - 10), QPointF(cx, cy + 10))
            p.end()
            return
        col = QColor(self.button.get("color", "#0a84ff"))
        if self._h:
            sh = QColor(col); sh.setAlpha(int(70 * self._h))
            p.setPen(Qt.NoPen); p.setBrush(sh)
            p.drawRoundedRect(r.adjusted(2, 6, -2, 6), 16, 16)
        p.setPen(Qt.NoPen)
        p.setBrush(col)
        p.drawRoundedRect(r, 16, 16)
        light = col.lightnessF() > 0.7
        fg = "#1c1c1e" if light else "#ffffff"
        pm = icon_pixmap(self.button.get("icon", "bolt"), 34, fg)
        p.drawPixmap(int(r.center().x() - 17), int(r.y() + 18), pm)
        p.setPen(QColor(fg))
        p.setFont(font(11.5, 600))
        text = p.fontMetrics().elidedText(self.button.get("label", ""), Qt.ElideRight, int(r.width() - 12))
        p.drawText(QRectF(r.x() + 6, r.bottom() - 34, r.width() - 12, 26), kv(Qt.AlignCenter), text)
        if self.selected:
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(c("accent"), 2.5))
            p.drawRoundedRect(r.adjusted(-3, -3, 3, 3), 18, 18)
        p.end()


class IconPicker(QDialog):
    def __init__(self, parent, current: str, color: str):
        super().__init__(parent)
        self.setWindowTitle(_("Icon"))
        self.choice = current
        self.setStyleSheet(f"QDialog {{ background: {W.P['bg']}; }}")
        lay = QVBoxLayout(self)
        grid = QGridLayout()
        grid.setSpacing(6)
        for i, name in enumerate(D.ICONS):
            b = Button("", "subtle", height=44)
            b.setFixedWidth(44)
            b.setToolTip(name)
            b.glyph = None
            b.setIcon(icon_pixmap(name, 22, W.P["text"]))
            b.setIconSize(QSize(22, 22))
            b.clicked.connect(lambda _=False, n=name: self._pick(n))
            grid.addWidget(b, i // 10, i % 10)
        lay.addLayout(grid)

    def _pick(self, n):
        self.choice = n
        self.accept()


ACTION_LABELS = lambda: {  # noqa: E731
    "keys": _("Key combination"), "text": _("Type text"), "open": _("Open link, program or file"),
    "app": _("Open an app"), "media": _("Media key"), "power": _("Lock / display off"),
    "clip": _("Put on clipboard"), "wait": _("Wait"), "command": _("Run command"),
}
MEDIA_NAMES = lambda: {"play": _("Play / pause"), "next": _("Next"), "prev": _("Previous"), "stop": _("Stop"),  # noqa
                       "volup": _("Volume up"), "voldown": _("Volume down"), "mute": _("Mute")}
POWER_NAMES = lambda: {"lock": _("Lock"), "monitor": _("Display off")}  # noqa: E731


class ActionRow(Card):
    changed = Signal()
    remove = Signal(object)
    move = Signal(object, int)

    def __init__(self, action: dict, apps: list[dict]):
        super().__init__(radius=6, fill="card2")
        self.action = action
        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 8, 6, 10)
        lay.setSpacing(6)
        head = QHBoxLayout()
        head.addWidget(label(ACTION_LABELS()[action["type"]], 12, 600, "text2"), 1)
        for glyph, fn in (("\ue70e", lambda: self.move.emit(self, -1)), ("\ue70d", lambda: self.move.emit(self, 1)),
                          ("delete", lambda: self.remove.emit(self))):
            b = Button("", "subtle", glyph, height=24)
            b.setFixedWidth(26)
            b.clicked.connect(fn)
            head.addWidget(b)
        lay.addLayout(head)
        t = action["type"]
        if t == "keys":
            w = KeyRecorder(action.get("keys", []))
            w.changed.connect(lambda ks: (action.__setitem__("keys", ks), self.changed.emit()))
        elif t in ("text", "clip"):
            w = QPlainTextEdit(action.get("text", ""))
            w.setFixedHeight(64)
            w.textChanged.connect(lambda: (action.__setitem__("text", w.toPlainText()), self.changed.emit()))
        elif t in ("open", "command"):
            field = "target" if t == "open" else "cmd"
            w = QLineEdit(action.get(field, ""))
            w.setPlaceholderText("https://…   notepad   C:\\…" if t == "open" else "powershell -c \"…\"")
            w.textChanged.connect(lambda s: (action.__setitem__(field, s), self.changed.emit()))
        elif t in ("media", "power", "app"):
            w = QComboBox()
            items = (MEDIA_NAMES() if t == "media" else POWER_NAMES() if t == "power"
                     else {a["id"]: a["name"] for a in apps})
            for k, v in items.items():
                w.addItem(v, k)
            cur = action.get("key" if t != "app" else "app")
            idx = w.findData(cur)
            w.setCurrentIndex(max(0, idx))
            if idx < 0 and items:
                first = next(iter(items))
                action["key" if t != "app" else "app"] = first
            if t == "app":
                w.setEditable(False)

            def pick(_i, w=w, t=t):
                if t == "app":
                    action["app"], action["name"] = w.currentData(), w.currentText()
                else:
                    action["key"] = w.currentData()
                self.changed.emit()
            w.currentIndexChanged.connect(pick)
        else:  # wait
            w = QSpinBox()
            w.setRange(0, 10000)
            w.setSingleStep(100)
            w.setSuffix(" ms")
            w.setValue(int(action.get("ms", 300)))
            w.valueChanged.connect(lambda v: (action.__setitem__("ms", v), self.changed.emit()))
        lay.addWidget(w)


class DeckEditor(QWidget):
    """Whole deck page body: page chips, button grid, editor panel."""
    saved = Signal(dict)
    test = Signal(dict)

    def __init__(self, deck: dict, apps: list[dict]):
        super().__init__()
        self.deck = copy.deepcopy(deck)
        self.apps = apps
        self.page_i = 0
        self.sel: str | None = None
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(18)
        left = QVBoxLayout()
        left.setSpacing(12)
        self.chips = QHBoxLayout()
        self.chips.setSpacing(6)
        left.addLayout(self.chips)
        self.grid_host = QWidget()
        self.grid = QGridLayout(self.grid_host)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(6)
        self.grid.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        left.addWidget(self.grid_host)
        left.addStretch(1)
        root.addLayout(left, 1)
        self.panel = Card(radius=8)
        self.panel.setFixedWidth(340)
        self.panel_lay = QVBoxLayout(self.panel)
        self.panel_lay.setContentsMargins(16, 16, 16, 16)
        self.panel_lay.setSpacing(10)
        root.addWidget(self.panel, 0, Qt.AlignTop)
        self._save = QTimer(self)
        self._save.setSingleShot(True)
        self._save.setInterval(400)
        self._save.timeout.connect(lambda: self.saved.emit(copy.deepcopy(self.deck)))
        self.render()

    # ------------------------------------------------------------ data helpers
    @property
    def page(self) -> dict:
        pages = self.deck["pages"]
        self.page_i = max(0, min(self.page_i, len(pages) - 1))
        return pages[self.page_i]

    def button(self) -> dict | None:
        return next((b for b in self.page["buttons"] if b["id"] == self.sel), None)

    def touch(self):
        self._save.start()

    def set_deck(self, deck: dict):
        """A phone changed the deck: show it, keep the selection if it still exists."""
        self.deck = copy.deepcopy(deck)
        if not self.button():
            self.sel = None
        self.render()

    # ------------------------------------------------------------ render
    def render(self):
        self._render_chips()
        self._render_grid()
        self._render_panel()

    def _clear(self, lay):
        while lay.count():
            it = lay.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
            elif it.layout():
                self._clear(it.layout())

    def _render_chips(self):
        self._clear(self.chips)
        for i, p in enumerate(self.deck["pages"]):
            b = Button(p["name"], "accent" if i == self.page_i else "standard", height=30)
            b.clicked.connect(lambda _=False, i=i: self._go_page(i))
            b.setContextMenuPolicy(Qt.CustomContextMenu)
            b.customContextMenuRequested.connect(lambda _pos, i=i, b=b: self._page_menu(i, b))
            self.chips.addWidget(b)
        add = Button(_("Page"), "subtle", "add", height=30)
        add.clicked.connect(self._add_page)
        self.chips.addWidget(add)
        self.chips.addStretch(1)

    def _render_grid(self):
        self._clear(self.grid)
        cols = 5
        items = self.page["buttons"] + [None]
        for i, b in enumerate(items):
            t = DeckTile(b)
            t.selected = b is not None and b["id"] == self.sel
            t.clicked.connect(self._tile_clicked)
            self.grid.addWidget(t, i // cols, i % cols)

    def _render_panel(self):
        self._clear(self.panel_lay)
        b = self.button()
        if not b:
            self.panel_lay.addWidget(label(_("Shortcut keys"), 18, 600, display=True))
            self.panel_lay.addWidget(label(_("These buttons appear on your phone under Keys. Pick one to edit it, "
                                             "or add a new one with +. Right-click a page to rename or delete it."),
                                           13, 400, "text2", wrap=True))
            return
        top = QHBoxLayout()
        ib = Button("", "standard", height=44)
        ib.glyph = None
        ib.setFixedWidth(44)
        ib.setIcon(icon_pixmap(b["icon"], 24, W.P["text"]))
        ib.setIconSize(QSize(24, 24))
        ib.setToolTip(_("Icon"))
        ib.clicked.connect(self._pick_icon)
        top.addWidget(ib)
        name = QLineEdit(b["label"])
        name.setPlaceholderText(_("Button name"))
        name.textChanged.connect(lambda s: (b.__setitem__("label", s), self._render_grid(), self.touch()))
        top.addWidget(name, 1)
        self.panel_lay.addLayout(top)
        sw = QHBoxLayout()
        sw.setSpacing(6)
        for col in D.COLORS:
            s = QWidget()
            s.setFixedSize(24, 24)
            s.setCursor(Qt.PointingHandCursor)
            border = W.P["accent"] if col == b["color"] else "transparent"
            s.setStyleSheet(f"background:{col}; border-radius:12px; border:2px solid {border};")
            s.mousePressEvent = (lambda _e, col=col: (b.__setitem__("color", col), self.render(), self.touch()))
            sw.addWidget(s)
        sw.addStretch(1)
        self.panel_lay.addLayout(sw)
        self.panel_lay.addWidget(label(_("Steps"), 13, 600))
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: transparent; border: 0; }")
        host = QWidget()
        host.setStyleSheet("background: transparent;")
        acts = QVBoxLayout(host)
        acts.setContentsMargins(0, 0, 0, 0)
        acts.setSpacing(6)
        for a in b["actions"]:
            row = ActionRow(a, self.apps)
            row.changed.connect(self.touch)
            row.remove.connect(lambda r, a=a: (b["actions"].remove(a), self._render_panel(), self.touch()))
            row.move.connect(lambda r, d, a=a: self._move_action(b, a, d))
            acts.addWidget(row)
        if not b["actions"]:
            acts.addWidget(label(_("No steps yet. Add what this button should do."), 12, 400, "text3", wrap=True))
        acts.addStretch(1)
        scroll.setWidget(host)
        scroll.setMinimumHeight(260)
        self.panel_lay.addWidget(scroll, 1)
        add = Button(_("Add step"), "standard", "add")
        menu = QMenu(add)
        for t, text in ACTION_LABELS().items():
            menu.addAction(text, lambda t=t: self._add_action(b, t))
        add.clicked.connect(lambda: menu.exec(add.mapToGlobal(add.rect().bottomLeft())))
        self.panel_lay.addWidget(add)
        row = QHBoxLayout()
        test = Button(_("Try it"), "accent", "play")
        test.clicked.connect(lambda: self.test.emit(copy.deepcopy(b)))
        left_b = Button("", "subtle", "\ue76b", height=32)
        left_b.setFixedWidth(34)
        left_b.setToolTip(_("Move left"))
        left_b.clicked.connect(lambda: self._move_button(-1))
        right_b = Button("", "subtle", "\ue76c", height=32)
        right_b.setFixedWidth(34)
        right_b.setToolTip(_("Move right"))
        right_b.clicked.connect(lambda: self._move_button(1))
        dele = Button("", "subtle", "delete", height=32)
        dele.setFixedWidth(34)
        dele.setToolTip(_("Delete button"))
        dele.clicked.connect(self._delete_button)
        row.addWidget(test)
        row.addStretch(1)
        row.addWidget(left_b)
        row.addWidget(right_b)
        row.addWidget(dele)
        self.panel_lay.addLayout(row)

    # ------------------------------------------------------------ actions
    def _go_page(self, i):
        self.page_i = i
        self.sel = None
        self.render()

    def _page_menu(self, i, w):
        m = QMenu(self)
        m.addAction(_("Rename"), lambda: self._rename_page(i))
        if len(self.deck["pages"]) > 1:
            m.addAction(_("Delete page"), lambda: self._delete_page(i))
        m.exec(w.mapToGlobal(w.rect().bottomLeft()))

    def _rename_page(self, i):
        name, ok = QInputDialog.getText(self, _("Rename"), _("Page name"), text=self.deck["pages"][i]["name"])
        if ok and name.strip():
            self.deck["pages"][i]["name"] = name.strip()[:24]
            self.render()
            self.touch()

    def _delete_page(self, i):
        del self.deck["pages"][i]
        self.page_i = 0
        self.sel = None
        self.render()
        self.touch()

    def _add_page(self):
        name, ok = QInputDialog.getText(self, _("New page"), _("Page name"))
        if ok and name.strip():
            self.deck["pages"].append({"id": D._id(), "name": name.strip()[:24], "buttons": []})
            self.page_i = len(self.deck["pages"]) - 1
            self.sel = None
            self.render()
            self.touch()

    def _tile_clicked(self, bid: str):
        if not bid:
            b = {"id": D._id(), "label": _("New button"), "icon": "bolt", "color": D.COLORS[0], "actions": []}
            self.page["buttons"].append(b)
            bid = b["id"]
            self.touch()
        self.sel = bid
        self.render()

    def _pick_icon(self):
        b = self.button()
        dlg = IconPicker(self, b["icon"], b["color"])
        if dlg.exec():
            b["icon"] = dlg.choice
            self.render()
            self.touch()

    def _add_action(self, b, t):
        a = {"type": t}
        a.update({"keys": {"keys": []}, "text": {"text": ""}, "clip": {"text": ""}, "open": {"target": ""},
                  "command": {"cmd": ""}, "media": {"key": "play"}, "power": {"key": "lock"},
                  "wait": {"ms": 300}, "app": {"app": self.apps[0]["id"] if self.apps else "",
                                               "name": self.apps[0]["name"] if self.apps else ""}}[t])
        b["actions"].append(a)
        self._render_panel()
        self.touch()

    def _move_action(self, b, a, d):
        i = b["actions"].index(a)
        j = i + d
        if 0 <= j < len(b["actions"]):
            b["actions"][i], b["actions"][j] = b["actions"][j], b["actions"][i]
            self._render_panel()
            self.touch()

    def _move_button(self, d):
        bs = self.page["buttons"]
        i = next(k for k, x in enumerate(bs) if x["id"] == self.sel)
        j = i + d
        if 0 <= j < len(bs):
            bs[i], bs[j] = bs[j], bs[i]
            self._render_grid()
            self.touch()

    def _delete_button(self):
        self.page["buttons"] = [x for x in self.page["buttons"] if x["id"] != self.sel]
        self.sel = None
        self.render()
        self.touch()
