"""First-run tour: four cards over a dimmed window, sliding from one to the next."""

from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPoint, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from . import widgets as W
from .i18n import _
from .widgets import Button, Card, Glyph, anim, app_icon_pixmap, c, label, va


class _Dots(QWidget):
    def __init__(self, n: int):
        super().__init__()
        self.n, self.i, self._x = n, 0, 0.0
        self.setFixedSize(n * 16 + 12, 10)
        self._a = va(self, 300, QEasingCurve.OutCubic)
        self._a.valueChanged.connect(lambda v: (setattr(self, "_x", float(v)), self.update()))

    def set(self, i: int):
        self._a.stop(); self._a.setStartValue(self._x); self._a.setEndValue(float(i)); self._a.start()
        self.i = i

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        for k in range(self.n):
            p.setBrush(c("stroke2"))
            p.drawEllipse(QRectF(k * 16, 2, 6, 6))
        p.setBrush(c("accent"))
        p.drawRoundedRect(QRectF(self._x * 16, 2, 18, 6), 3, 3)
        p.end()


class Tour(QWidget):
    finished = Signal()

    def __init__(self, host: QWidget, accent: str):
        super().__init__(host)
        self.host = host
        self.steps = [
            ("logo", _("Welcome to Bridgely"),
             _("Your phone becomes a remote, a touchpad, a file bridge and a shortcut panel for this PC. "
               "Everything stays on your own Wi-Fi.")),
            ("qr", _("Connect in one scan"),
             _("Scan the QR code on the home page with your phone's camera. Nothing to install on the phone; "
               "add it to the home screen to use it like an app.")),
            ("keyboard", _("Make your own shortcut keys"),
             _("On the Shortcut keys page, build buttons that press keys, type text or open apps. "
               "They show up on your phone like a Stream Deck.")),
            ("send", _("Always within reach"),
             _("Closing the window keeps Bridgely in the tray. Right-click any file › Send to › Bridgely "
               "to put it on your phone.")),
        ]
        self.i = 0
        self.accent = accent
        self.card = Card(self, radius=12)
        self.card.setFixedSize(460, 330)
        lay = QVBoxLayout(self.card)
        lay.setContentsMargins(30, 30, 30, 22)
        lay.setSpacing(10)
        self.art = QLabel()
        self.art.setFixedSize(72, 72)
        self.art.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.art)
        lay.addSpacing(6)
        self.title = label("", 22, 600, display=True)
        lay.addWidget(self.title)
        self.body = label("", 14, 400, "text2", wrap=True)
        lay.addWidget(self.body)
        lay.addStretch(1)
        row = QHBoxLayout()
        self.dots = _Dots(len(self.steps))
        row.addWidget(self.dots)
        row.addStretch(1)
        self.skip = Button(_("Skip"), "subtle")
        self.skip.clicked.connect(self.close_tour)
        self.next = Button(_("Next"), "accent")
        self.next.clicked.connect(self.advance)
        row.addWidget(self.skip)
        row.addWidget(self.next)
        lay.addLayout(row)
        self._fill()

    def _fill(self):
        art, title, body = self.steps[self.i]
        if art == "logo":
            self.art.setPixmap(app_icon_pixmap(144, self.accent).scaled(72, 72, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            self.art.setStyleSheet("")
            self.art.setText("")
        else:
            self.art.clear()
            self.art.setText(W.G.get(art, art))
            self.art.setFont(W.icon_font(32))
            self.art.setStyleSheet(f"background:{W.P['accent_soft']}; color:{W.P['accent']}; border-radius:18px;")
        self.title.setText(title)
        self.body.setText(body)
        last = self.i == len(self.steps) - 1
        self.next.setText(_("Get started") if last else _("Next"))
        self.next.setMinimumWidth(self.next.sizeHint().width())
        self.skip.setVisible(not last)
        self.dots.set(self.i)

    def show_over(self):
        self.setGeometry(self.host.rect())
        self.show()
        self.raise_()
        self._center(offset=40)
        anim(self.card, b"pos", self._target(), 420, QEasingCurve.OutBack, self.card.pos())

    def _target(self) -> QPoint:
        return QPoint((self.width() - self.card.width()) // 2, (self.height() - self.card.height()) // 2)

    def _center(self, offset: int = 0):
        t = self._target()
        self.card.move(t.x() + offset, t.y())

    def advance(self):
        if self.i >= len(self.steps) - 1:
            return self.close_tour()
        self.i += 1
        self._center(offset=60)
        self._fill()
        anim(self.card, b"pos", self._target(), 380, QEasingCurve.OutCubic, self.card.pos())

    def close_tour(self):
        self.finished.emit()
        self.hide()
        self.deleteLater()

    def resizeEvent(self, e):
        self._center()

    def mousePressEvent(self, e):
        e.accept()  # clicks outside the card don't reach the window behind

    def paintEvent(self, e):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(0, 0, 0, 120))
        p.end()
