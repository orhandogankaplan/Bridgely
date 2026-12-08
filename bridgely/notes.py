"""Sticky notes on the desktop, created from the phone."""

from __future__ import annotations

import secrets

from PySide6.QtCore import QPoint, QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QHBoxLayout, QPlainTextEdit, QVBoxLayout, QWidget

from . import widgets as W
from .widgets import font, kv

NOTE_COLORS = {"yellow": ("#fff1a8", "#5c4b00"), "blue": ("#cfe7ff", "#0a3a66"), "green": ("#d4f5d8", "#1d4d24"),
               "pink": ("#ffd6e7", "#6a1838"), "purple": ("#e6dcff", "#3d2a73"), "gray": ("#ececec", "#333333")}


class StickyNote(QWidget):
    changed = Signal(dict)
    removed = Signal(str)

    def __init__(self, data: dict):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.data = {"id": data.get("id") or secrets.token_hex(4), "text": data.get("text", ""),
                     "color": data.get("color") if data.get("color") in NOTE_COLORS else "yellow",
                     "x": data.get("x"), "y": data.get("y"), "w": data.get("w", 280), "h": data.get("h", 240),
                     "from": data.get("from", "")}
        bg, fg = NOTE_COLORS[self.data["color"]]
        self.bg, self.fg = QColor(bg), QColor(fg)
        self.resize(int(self.data["w"]), int(self.data["h"]))
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 34, 14, 14)
        self.edit = QPlainTextEdit(self.data["text"])
        self.edit.setFrameShape(QPlainTextEdit.NoFrame)
        self.edit.setStyleSheet(f"QPlainTextEdit {{ background: transparent; color: {fg}; border: 0; "
                                f"font-size: 15px; selection-background-color: {fg}; selection-color: {bg}; }}")
        self.edit.setFont(font(15))
        lay.addWidget(self.edit)
        self._save = QTimer(self)
        self._save.setSingleShot(True)
        self._save.setInterval(600)
        self._save.timeout.connect(self._emit)
        self.edit.textChanged.connect(self._save.start)
        self._drag = None
        self._resize = None
        if self.data["x"] is not None:
            self.move(int(self.data["x"]), int(self.data["y"]))

    def _emit(self):
        self.data.update(text=self.edit.toPlainText(), x=self.x(), y=self.y(), w=self.width(), h=self.height())
        self.changed.emit(dict(self.data))

    def _close_rect(self) -> QRectF:
        return QRectF(self.width() - 34, 6, 24, 24)

    def mousePressEvent(self, e):
        pos = e.position()
        if self._close_rect().contains(pos):
            self.removed.emit(self.data["id"])
            self.close()
            return
        if pos.x() > self.width() - 18 and pos.y() > self.height() - 18:
            self._resize = (e.globalPosition().toPoint(), self.size())
        elif pos.y() < 32:
            self._drag = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if self._drag is not None:
            self.move(e.globalPosition().toPoint() - self._drag)
        elif self._resize is not None:
            start, size = self._resize
            d = e.globalPosition().toPoint() - start
            self.resize(max(200, size.width() + d.x()), max(140, size.height() + d.y()))

    def mouseReleaseEvent(self, e):
        if self._drag is not None or self._resize is not None:
            self._drag = self._resize = None
            self._emit()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(6, 6, -6, -6)
        for i in range(6, 0, -1):
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(0, 0, 0, 8))
            p.drawRoundedRect(r.adjusted(-i / 2, -i / 2 + 2, i / 2, i / 2 + 2), 10, 10)
        p.setBrush(self.bg)
        p.drawRoundedRect(r, 8, 8)
        strip = QColor(self.fg)
        strip.setAlpha(26)
        p.setBrush(strip)
        p.drawRoundedRect(QRectF(r.x(), r.y(), r.width(), 26), 8, 8)
        p.drawRect(QRectF(r.x(), r.y() + 18, r.width(), 8))
        p.setPen(self.fg)
        p.setFont(font(11, 600))
        if self.data.get("from"):
            p.drawText(QRectF(r.x() + 10, r.y(), r.width() - 50, 26), kv(Qt.AlignVCenter | Qt.AlignLeft),
                       self.data["from"])
        cr = self._close_rect()
        p.setPen(QPen(self.fg, 1.6, Qt.SolidLine, Qt.RoundCap))
        m = 7
        p.drawLine(QPointF(cr.x() + m, cr.y() + m), QPointF(cr.right() - m, cr.bottom() - m))
        p.drawLine(QPointF(cr.right() - m, cr.y() + m), QPointF(cr.x() + m, cr.bottom() - m))
        p.setPen(QPen(QColor(self.fg.red(), self.fg.green(), self.fg.blue(), 90), 1.4))
        for k in (5, 9):
            p.drawLine(QPointF(r.right() - k, r.bottom() - 2), QPointF(r.right() - 2, r.bottom() - k))
        p.end()
