"""Quiet Cut / Carbon custom-painted UI components for shüsh."""

from __future__ import annotations

import numpy as np
from PySide6.QtCore import (
    QEasingCurve, QEvent, QModelIndex, QPoint, QPointF, QRectF, QSize, Qt, QTimer,
    QVariantAnimation, Signal,
)
from PySide6.QtGui import (
    QColor, QFont, QFontMetrics, QGuiApplication, QPainter, QPen, QRadialGradient, QStandardItem,
    QStandardItemModel,
)
from PySide6.QtWidgets import (
    QAbstractButton, QFrame, QGraphicsDropShadowEffect, QHBoxLayout, QLabel, QLineEdit,
    QListView, QPushButton, QSizePolicy, QStyle, QStyledItemDelegate, QVBoxLayout, QWidget,
)

from .desktop_theme import logo_pixmap, svg_icon, svg_pixmap, tokens


def label(text: str, role: str | None = None) -> QLabel:
    widget = QLabel(text)
    widget.setTextFormat(Qt.TextFormat.PlainText)
    is_pill = role in ("pill", "pillOk", "heroPill", "heroPillActive")
    widget.setWordWrap(not is_pill)
    if is_pill:
        widget.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
    if role:
        widget.setObjectName(role)
    return widget


def button(text: str, slot, role: str | None = None, icon_name: str | None = None) -> QPushButton:
    widget = QPushButton(text)
    widget.clicked.connect(slot)
    widget.setCursor(Qt.CursorShape.PointingHandCursor)
    if role:
        widget.setObjectName(role)
    if icon_name:
        widget.setProperty("iconName", icon_name)
    return widget


def icon_button(icon_name: str, slot, tooltip: str, size: int = 32) -> QPushButton:
    btn = QPushButton("")
    btn.setObjectName("iconbtn")
    btn.setFixedSize(size, size)
    btn.setToolTip(tooltip)
    btn.setAccessibleName(tooltip)
    btn.setCursor(Qt.CursorShape.PointingHandCursor)
    btn.setProperty("iconName", icon_name)
    btn.clicked.connect(slot)
    return btn


def panel(layout_type=QVBoxLayout, role: str = "panel", *, margins=(12, 11, 12, 11), spacing: int = 8):
    frame = QFrame()
    frame.setObjectName(role)
    layout = layout_type(frame)
    layout.setContentsMargins(*margins)
    layout.setSpacing(spacing)
    return frame, layout


class SegmentedControl(QWidget):
    """Compact segmented control matching Quiet Cut's 4-tab nav and inline mode pickers."""

    changed = Signal(object)

    def __init__(self, items, *, compact: bool = False):
        super().__init__()
        self.dark = False
        self._compact = compact
        self._items = list(items)
        self._visible = [True] * len(self._items)
        self._current = 0
        self._hover = -1
        self._pill_x = 0.0
        self._pill_w = 0.0
        self._from_rect = QRectF()
        self._to_rect = QRectF()
        self._initialized = False
        self._kbd_focus = False
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)
        self.setFixedHeight(30 if compact else 36)
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(170)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(self._on_anim)
        self._anim.finished.connect(self._snap_pill)
        self._recompute_size()

    def _recompute_size(self):
        fm = QFontMetrics(self.font())
        pad_x = 10 if self._compact else 6
        total = 6
        for idx, (_, text, icon_name) in enumerate(self._items):
            if not self._visible[idx]:
                continue
            w = fm.horizontalAdvance(text) + pad_x * 2 + (18 if icon_name else 0)
            total += max(w, 54)
        self.setMinimumWidth(total)

    def set_item_visible(self, key, visible: bool):
        for i, (k, _, _) in enumerate(self._items):
            if k == key:
                self._visible[i] = visible
                self._recompute_size()
                self._snap_pill()
                self.update()
                return

    def current_key(self):
        return self._items[self._current][0]

    def set_current(self, key, *, emit: bool = False, animate: bool = True):
        for i, (k, _, _) in enumerate(self._items):
            if k == key:
                if i == self._current:
                    return
                old_rect = (
                    QRectF(self._pill_x, 3.0, self._pill_w, max(0.0, self.height() - 6.0))
                    if self._pill_w > 0 else self._item_rect(self._current)
                )
                self._current = i
                new_rect = self._item_rect(i)
                if animate and self._initialized and old_rect.width() > 0 and new_rect.width() > 0:
                    self._from_rect = old_rect
                    self._to_rect = new_rect
                    self._anim.stop()
                    self._anim.start()
                else:
                    self._anim.stop()
                    self._snap_pill()
                self.update()
                if emit:
                    self.changed.emit(key)
                return

    def _on_anim(self, progress):
        p = float(progress)
        self._pill_x = self._from_rect.x() + (self._to_rect.x() - self._from_rect.x()) * p
        self._pill_w = self._from_rect.width() + (self._to_rect.width() - self._from_rect.width()) * p
        self.update()

    def _snap_pill(self):
        r = self._item_rect(self._current)
        self._pill_x = float(r.x())
        self._pill_w = float(r.width())

    def _visible_indices(self):
        return [i for i, v in enumerate(self._visible) if v]

    def _item_rect(self, index: int) -> QRectF:
        vis = self._visible_indices()
        if index not in vis or not vis:
            return QRectF()
        avail = max(1.0, self.width() - 6.0)
        gap = 2.0
        w = (avail - gap * (len(vis) - 1)) / len(vis)
        pos = vis.index(index)
        return QRectF(3.0 + pos * (w + gap), 3.0, w, self.height() - 6.0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._snap_pill()
        self._initialized = True

    def mouseMoveEvent(self, event):
        pos = event.position()
        hovered = -1
        for i in self._visible_indices():
            if self._item_rect(i).contains(pos):
                hovered = i
                break
        if hovered != self._hover:
            self._hover = hovered
            self.setCursor(Qt.CursorShape.PointingHandCursor if hovered >= 0 else Qt.CursorShape.ArrowCursor)
            self.update()

    def leaveEvent(self, event):
        self._hover = -1
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            for i in self._visible_indices():
                if self._item_rect(i).contains(event.position()):
                    self.set_current(self._items[i][0], emit=True)
                    return

    def keyPressEvent(self, event):
        vis = self._visible_indices()
        if not vis:
            return
        pos = vis.index(self._current) if self._current in vis else 0
        if event.key() in (Qt.Key.Key_Right, Qt.Key.Key_Down):
            nxt = vis[(pos + 1) % len(vis)]
            self.set_current(self._items[nxt][0], emit=True)
        elif event.key() in (Qt.Key.Key_Left, Qt.Key.Key_Up):
            prv = vis[(pos - 1) % len(vis)]
            self.set_current(self._items[prv][0], emit=True)
        else:
            super().keyPressEvent(event)

    def focusInEvent(self, event):
        self._kbd_focus = event.reason() in (Qt.FocusReason.TabFocusReason, Qt.FocusReason.BacktabFocusReason)
        self.update()
        super().focusInEvent(event)

    def focusOutEvent(self, event):
        self._kbd_focus = False
        self.update()
        super().focusOutEvent(event)

    def paintEvent(self, event):
        t = tokens(self.dark)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        outer_r = 7.0 if self._compact else 9.0
        pill_r = 5.0 if self._compact else 6.0

        # Track
        if self.dark:
            track_bg = QColor("#151816" if self._compact else "#111412")
            track_border = QColor("#333934" if self._compact else "#2C322D")
            painter.setPen(QPen(track_border, 1))
        else:
            track_bg = QColor(t["soft"])
            painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(track_bg)
        painter.drawRoundedRect(QRectF(0.5, 0.5, self.width() - 1, self.height() - 1), outer_r, outer_r)

        # Hover tint
        if self._hover >= 0 and self._hover != self._current and not self._compact:
            hr = self._item_rect(self._hover)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#242925" if self.dark else t["hover"]))
            painter.drawRoundedRect(hr, pill_r, pill_r)

        # Active pill (always guaranteed to match _current when idle)
        pr = (
            QRectF(self._pill_x, 3.0, self._pill_w, self.height() - 6.0)
            if self._anim.state() == QVariantAnimation.State.Running and self._pill_w > 0
            else self._item_rect(self._current)
        )
        if pr.width() > 0:
            if self.dark:
                pill_bg = QColor("#363D36" if self._compact else "#303630")
                painter.setPen(QPen(QColor(255, 255, 255, 16), 1))
            else:
                pill_bg = QColor(t["surface"])
                painter.setPen(QPen(QColor(0, 0, 0, 14), 1))
            painter.setBrush(pill_bg)
            painter.drawRoundedRect(pr, pill_r, pill_r)

        # Labels & icons
        font = self.font()
        font.setPointSizeF(8.5)
        font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(font)
        fm = QFontMetrics(font)
        for i in self._visible_indices():
            _, text, icon_name = self._items[i]
            ir = self._item_rect(i)
            active = i == self._current
            text_color = t["ink"] if active else t["muted"]
            icon_color = (t["accent"] if (active and self.dark and not self._compact) else text_color)
            if icon_name:
                tw = fm.horizontalAdvance(text)
                isz = 14
                total_w = isz + 5 + tw
                sx = ir.center().x() - total_w / 2
                px = svg_pixmap(icon_name, icon_color, size=isz, dpr=self.devicePixelRatioF())
                painter.drawPixmap(QPointF(sx, ir.center().y() - isz / 2), px)
                painter.setPen(QColor(text_color))
                painter.drawText(
                    QRectF(sx + isz + 5, ir.y(), tw + 4, ir.height()),
                    Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, text,
                )
            else:
                painter.setPen(QColor(text_color))
                painter.drawText(ir, Qt.AlignmentFlag.AlignCenter, text)

        if self.hasFocus() and self._kbd_focus:
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(t["green"]), 1.5))
            painter.drawRoundedRect(QRectF(1, 1, self.width() - 2, self.height() - 2), outer_r, outer_r)


class ToggleSwitch(QAbstractButton):
    """34x20 Quiet Cut / Carbon toggle switch."""

    def __init__(self, text: str = ""):
        super().__init__()
        self.setCheckable(True)
        self.setText(text)
        self.dark = False
        self._pos = 0.0
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setFixedSize(34, 20)
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(160)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(self._set_pos)
        self.toggled.connect(self._animate)

    def _set_pos(self, v):
        self._pos = float(v)
        self.update()

    def _animate(self, checked: bool):
        self._anim.stop()
        self._anim.setStartValue(self._pos)
        self._anim.setEndValue(1.0 if checked else 0.0)
        self._anim.start()

    def setChecked(self, checked: bool):
        super().setChecked(checked)
        self._pos = 1.0 if checked else 0.0
        self.update()

    def paintEvent(self, event):
        t = tokens(self.dark)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if not self.isEnabled():
            painter.setOpacity(0.45)

        off_c = QColor(t["track"])
        on_c = QColor(t["accent"])
        p = self._pos
        track = QColor(
            round(off_c.red() + (on_c.red() - off_c.red()) * p),
            round(off_c.green() + (on_c.green() - off_c.green()) * p),
            round(off_c.blue() + (on_c.blue() - off_c.blue()) * p),
        )
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(track)
        painter.drawRoundedRect(QRectF(0, 0, 34, 20), 10, 10)

        off_thumb = QColor(t["switch_thumb"])
        on_thumb = QColor(t["on"])
        thumb = QColor(
            round(off_thumb.red() + (on_thumb.red() - off_thumb.red()) * p),
            round(off_thumb.green() + (on_thumb.green() - off_thumb.green()) * p),
            round(off_thumb.blue() + (on_thumb.blue() - off_thumb.blue()) * p),
        )
        painter.setBrush(thumb)
        painter.drawEllipse(QRectF(3.0 + 14.0 * p, 3.0, 14.0, 14.0))

        if self.hasFocus():
            painter.setOpacity(1.0)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(t["green"]), 1.5))
            painter.drawRoundedRect(QRectF(0.75, 0.75, 32.5, 18.5), 9.5, 9.5)


class _DropdownDelegate(QStyledItemDelegate):
    def __init__(self, owner: "ModernDropdown"):
        super().__init__(owner)
        self.owner = owner

    def sizeHint(self, option, index: QModelIndex) -> QSize:
        return QSize(option.rect.width(), 34)

    def paint(self, painter: QPainter, option, index: QModelIndex) -> None:
        t = tokens(self.owner.dark)
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(option.rect).adjusted(2, 1, -2, -1)
        selected = index.data(Qt.ItemDataRole.UserRole + 2) is True
        hovered = bool(option.state & QStyle.StateFlag.State_MouseOver) or bool(option.state & QStyle.StateFlag.State_Selected)

        if selected:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(t["selected"]))
            painter.drawRoundedRect(rect, 6, 6)
        elif hovered:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#363D36" if self.owner.dark else t["soft"]))
            painter.drawRoundedRect(rect, 6, 6)

        text = index.data(Qt.ItemDataRole.DisplayRole) or ""
        text_color = t["selected_ink"] if selected else t["ink"]
        right_pad = 26 if selected else 9
        text_rect = QRectF(rect.x() + 9, rect.y(), max(20.0, rect.width() - 9 - right_pad), rect.height())
        font = option.font
        font.setPointSizeF(9.0)
        font.setWeight(QFont.Weight.DemiBold if selected else QFont.Weight.Normal)
        painter.setFont(font)
        painter.setPen(QColor(text_color))
        elided = QFontMetrics(font).elidedText(text, Qt.TextElideMode.ElideRight, int(text_rect.width()))
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, elided)

        if selected:
            dpr = option.widget.devicePixelRatioF() if option.widget else 2.0
            chk = svg_pixmap("check", t["selected_ink"], size=14, dpr=dpr)
            painter.drawPixmap(QPointF(rect.right() - 20, rect.center().y() - 7), chk)
        painter.restore()


class _DropdownPopup(QFrame):
    picked = Signal(int)
    closed = Signal()

    def __init__(self, owner: "ModernDropdown"):
        super().__init__(owner, Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint | Qt.WindowType.NoDropShadowWindowHint)
        self.owner = owner
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 8)

        self.card = QFrame()
        self.card.setObjectName("dropdownCard")
        shadow = QGraphicsDropShadowEffect(self.card)
        shadow.setBlurRadius(22)
        shadow.setOffset(0, 6)
        shadow.setColor(QColor(0, 0, 0, 80))
        self.card.setGraphicsEffect(shadow)

        inner = QVBoxLayout(self.card)
        inner.setContentsMargins(4, 4, 4, 4)
        inner.setSpacing(4)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search…")
        self.search.textChanged.connect(self._filter)
        self.search.installEventFilter(self)
        inner.addWidget(self.search)

        self.list = QListView()
        self.list.setMouseTracking(True)
        self.list.setFrameShape(QFrame.Shape.NoFrame)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.list.setItemDelegate(_DropdownDelegate(owner))
        self.list.clicked.connect(self._on_click)
        self.list.installEventFilter(self)
        inner.addWidget(self.list)

        layout.addWidget(self.card)
        self._model = QStandardItemModel(self)
        self.list.setModel(self._model)
        self._indices: list[int] = []

    def populate(self):
        t = tokens(self.owner.dark)
        bg = "#262A27" if self.owner.dark else t["surface"]
        bd = "#444C45" if self.owner.dark else t["line"]
        self.card.setStyleSheet(
            f"QFrame#dropdownCard {{ background: {bg}; border: 1px solid {bd}; border-radius: 9px; }}"
            f"QListView {{ background: transparent; border: 0; outline: 0; }}"
            f"QLineEdit {{ background: {t['control']}; color: {t['ink']}; border: 1px solid {bd}; border-radius: 6px; padding: 5px 8px; font-size: 11.5px; }}"
        )
        self.search.setVisible(self.owner.count() > 6)
        self.search.clear()
        self._filter("")

    def _filter(self, query: str):
        self._model.clear()
        self._indices = []
        q = query.strip().casefold()
        cur = self.owner.currentIndex()
        selected_row = 0
        for i in range(self.owner.count()):
            text = self.owner.itemText(i)
            if q and q not in text.casefold():
                continue
            item = QStandardItem(text)
            item.setEditable(False)
            item.setData(i == cur, Qt.ItemDataRole.UserRole + 2)
            self._model.appendRow(item)
            if i == cur:
                selected_row = len(self._indices)
            self._indices.append(i)
        if self._indices:
            self.list.setCurrentIndex(self._model.index(selected_row, 0))

    def _on_click(self, idx: QModelIndex):
        row = idx.row()
        if 0 <= row < len(self._indices):
            self.picked.emit(self._indices[row])
            self.hide()

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.KeyPress:
            key = event.key()
            if key == Qt.Key.Key_Escape:
                self.hide()
                return True
            if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                cur = self.list.currentIndex()
                if cur.isValid():
                    self._on_click(cur)
                return True
            if obj is self.search and key in (Qt.Key.Key_Down, Qt.Key.Key_Up):
                self.list.setFocus()
                return False
        return super().eventFilter(obj, event)

    def hideEvent(self, event):
        super().hideEvent(event)
        self.closed.emit()


class ModernDropdown(QWidget):
    """Quiet Cut / Carbon custom dropdown matching the HTML select trigger and popup."""

    currentIndexChanged = Signal(int)

    def __init__(self, icon_name: str | None = None):
        super().__init__()
        self.dark = False
        self._icon_name = icon_name
        self._items: list[tuple[str, object]] = []
        self._current = -1
        self._hovered = False
        self._open = False
        self._chev_deg = 0.0
        self.setFixedHeight(33)
        self.setMinimumWidth(130)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._popup = _DropdownPopup(self)
        self._popup.picked.connect(self._pick)
        self._popup.closed.connect(self._on_closed)
        self._chev_anim = QVariantAnimation(self)
        self._chev_anim.setDuration(140)
        self._chev_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._chev_anim.valueChanged.connect(self._set_chev)

    def _set_chev(self, v):
        self._chev_deg = float(v)
        self.update()

    def clear(self):
        self._items.clear()
        self._current = -1
        self.update()

    def addItem(self, text: str, data=None):
        self._items.append((text, data))
        if self._current < 0:
            self._current = 0
        self.update()

    def count(self) -> int:
        return len(self._items)

    def currentIndex(self) -> int:
        return self._current

    def setCurrentIndex(self, index: int):
        if not self._items:
            self._current = -1
            return
        index = max(0, min(len(self._items) - 1, index))
        if index != self._current:
            self._current = index
            self.update()
            self.currentIndexChanged.emit(index)

    def itemText(self, index: int) -> str:
        return self._items[index][0] if 0 <= index < len(self._items) else ""

    def itemData(self, index: int):
        return self._items[index][1] if 0 <= index < len(self._items) else None

    def currentText(self) -> str:
        return self.itemText(self._current)

    def currentData(self):
        return self.itemData(self._current)

    def findData(self, data) -> int:
        for i, (_, d) in enumerate(self._items):
            if d == data:
                return i
        return -1

    def findText(self, text: str) -> int:
        for i, (t, _) in enumerate(self._items):
            if t == text:
                return i
        return -1

    def _pick(self, index: int):
        self.setCurrentIndex(index)

    def _on_closed(self):
        self._open = False
        self._chev_anim.stop()
        self._chev_anim.setStartValue(self._chev_deg)
        self._chev_anim.setEndValue(0.0)
        self._chev_anim.start()

    def showPopup(self):
        if not self._items or not self.isEnabled():
            return
        self._popup.populate()
        rows = min(6, self._popup._model.rowCount())
        search_h = 34 if self._popup.search.isVisible() else 0
        pop_h = rows * 34 + search_h + 24
        pop_w = max(self.width(), 200)
        self._popup.resize(pop_w, pop_h)

        global_bl = self.mapToGlobal(QPoint(-4, self.height() + 2))
        screen = QGuiApplication.screenAt(global_bl) or QGuiApplication.primaryScreen()
        avail = screen.availableGeometry()
        x = max(avail.left() + 4, min(global_bl.x(), avail.right() - pop_w - 4))
        y = global_bl.y()
        if y + pop_h > avail.bottom() - 4:
            y = max(avail.top() + 4, self.mapToGlobal(QPoint(-4, -pop_h - 2)).y())
        self._popup.move(x, y)

        self._open = True
        self._chev_anim.stop()
        self._chev_anim.setStartValue(self._chev_deg)
        self._chev_anim.setEndValue(180.0)
        self._chev_anim.start()
        self._popup.show()
        if self._popup.search.isVisible():
            self._popup.search.setFocus()
        else:
            self._popup.list.setFocus()

    def enterEvent(self, event):
        self._hovered = True
        self.update()

    def leaveEvent(self, event):
        self._hovered = False
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self._open:
                self._popup.hide()
            else:
                self.showPopup()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Space, Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_F4):
            self.showPopup()
        elif event.key() == Qt.Key.Key_Down and self._current + 1 < len(self._items):
            self.setCurrentIndex(self._current + 1)
        elif event.key() == Qt.Key.Key_Up and self._current > 0:
            self.setCurrentIndex(self._current - 1)
        else:
            super().keyPressEvent(event)

    def paintEvent(self, event):
        t = tokens(self.dark)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if not self.isEnabled():
            painter.setOpacity(0.5)

        if self.dark:
            bg = QColor("#292E29" if (self._hovered or self._open) else t["control"])
            bd = QColor("#66765F" if (self._hovered or self._open) else "#3D443E")
        else:
            bg = QColor(t["hover"] if self._hovered else t["control"])
            bd = QColor(t["green"] if (self.hasFocus() or self._open) else t["line"])
        painter.setPen(QPen(bd, 1.3 if (self.hasFocus() or self._open) else 1.0))
        painter.setBrush(bg)
        painter.drawRoundedRect(QRectF(0.5, 0.5, self.width() - 1, self.height() - 1), 7, 7)

        x = 9.0
        dpr = self.devicePixelRatioF()
        if self._icon_name:
            px = svg_pixmap(self._icon_name, t["muted"], size=14, dpr=dpr)
            painter.drawPixmap(QPointF(x, (self.height() - 14) / 2), px)
            x += 21

        text = self.currentText() or "Select…"
        text_w = max(20.0, self.width() - x - 26)
        font = self.font()
        font.setPointSizeF(8.5)
        font.setWeight(QFont.Weight.Normal)
        painter.setFont(font)
        painter.setPen(QColor(t["ink"] if self._current >= 0 else t["muted"]))
        elided = QFontMetrics(font).elidedText(text, Qt.TextElideMode.ElideRight, int(text_w))
        painter.drawText(
            QRectF(x, 0, text_w, self.height()),
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, elided,
        )

        painter.save()
        painter.translate(self.width() - 14.0, self.height() / 2.0)
        painter.rotate(self._chev_deg)
        chev = svg_pixmap("chev", t["muted"], size=13, dpr=dpr)
        painter.drawPixmap(QPointF(-6.5, -6.5), chev)
        painter.restore()


class PowerButton(QPushButton):
    """72x72 Quiet Cut power button inside the deep-forest hero card."""

    def __init__(self, slot):
        super().__init__("")
        self.setObjectName("power")
        self.setFixedSize(74, 74)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clicked.connect(slot)
        self.dark = False
        self.live = False
        self.listening = False
        self._pulse = 0.0
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(1000)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setLoopCount(-1)
        self._anim.valueChanged.connect(self._on_pulse)

    def _on_pulse(self, v):
        self._pulse = float(v)
        if self.isVisible():
            self.update()

    def set_live(self, live: bool, *, listening: bool = False):
        self.live = live
        self.listening = listening
        if live and listening:
            if self._anim.state() != QVariantAnimation.State.Running:
                self._anim.start()
        else:
            self._anim.stop()
            self._pulse = 0.0
        self.update()

    def paintEvent(self, event):
        t = tokens(self.dark)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if not self.isEnabled():
            painter.setOpacity(0.55)

        if self.live and self.listening:
            ring_alpha = round(65 * (1.0 - abs(self._pulse * 2.0 - 1.0)))
            painter.setPen(QPen(QColor(183, 227, 93, ring_alpha), 4))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(QRectF(2, 2, 70, 70))

        outer_border = QColor(t["accent"] if self.live else t["power_ring"])
        outer_bg = QColor("#19221B" if self.dark else "transparent")
        painter.setPen(QPen(outer_border, 1.2))
        painter.setBrush(outer_bg)
        painter.drawEllipse(QRectF(4, 4, 66, 66))

        inner_bg = QColor(t["accent"] if self.live else t["power_inner"])
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(inner_bg)
        painter.drawEllipse(QRectF(10, 10, 54, 54))

        icon_col = t["on"] if self.live else t["power_ink"]
        px = svg_pixmap("power", icon_col, size=26, dpr=self.devicePixelRatioF())
        painter.drawPixmap(QPointF(24, 24), px)


class HeroBars(QWidget):
    """16-bar horizontal meter inside the Quiet Cut hero card."""

    def __init__(self, bars: int = 16):
        super().__init__()
        self._bars = bars
        self._value = -60
        self.dark = False
        self.setFixedHeight(6)

    def value(self) -> int:
        return self._value

    def setValue(self, db: float):
        v = max(-60, min(0, round(db)))
        if v != self._value:
            self._value = v
            self.update()

    def paintEvent(self, event):
        t = tokens(self.dark)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        gap = 3.0
        bw = max(2.0, (self.width() - gap * (self._bars - 1)) / self._bars)
        lit = round(((self._value + 60) / 60) * self._bars) if self._value > -60 else 0
        for i in range(self._bars):
            painter.setBrush(QColor(t["accent"] if i < lit else t["bar_track"]))
            painter.drawRoundedRect(QRectF(i * (bw + gap), 0, bw, self.height()), 2, 2)


class ChoiceCard(QAbstractButton):
    """Radio-style selection card for Automatic vs Personal voice sample."""

    def __init__(self, title: str, subtitle: str, badge: str | None = None):
        super().__init__()
        self.setCheckable(True)
        self.dark = False
        self._title = title
        self._subtitle = subtitle
        self._badge = badge
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(74)

    def paintEvent(self, event):
        t = tokens(self.dark)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        sel = self.isChecked()
        bg = QColor(("#29342A" if self.dark else t["soft"]) if sel else t["surface"])
        bd = QColor(("#829B59" if self.dark else t["green"]) if sel else t["line"])
        painter.setPen(QPen(bd, 1.3 if sel else 1.0))
        painter.setBrush(bg)
        painter.drawRoundedRect(QRectF(0.5, 0.5, self.width() - 1, self.height() - 1), 10, 10)

        # Radio circle
        ry = 15.0
        if sel:
            painter.setPen(QPen(QColor(t["green"]), 5))
            painter.setBrush(QColor(t["surface"]))
            painter.drawEllipse(QRectF(14, ry, 14, 14))
        else:
            painter.setPen(QPen(QColor(t["muted"]), 1.2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(QRectF(12.5, ry - 1.5, 16, 16))

        # Title + optional badge
        font = self.font()
        font.setPointSizeF(9.5)
        font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(font)
        painter.setPen(QColor(t["ink"]))
        tx = 38.0
        fm = QFontMetrics(font)
        painter.drawText(QRectF(tx, 12, self.width() - tx - 12, 20),
                         Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self._title)

        if self._badge:
            bx = tx + fm.horizontalAdvance(self._title) + 8
            bf = QFont(font)
            bf.setPointSizeF(7.5)
            painter.setFont(bf)
            bw = QFontMetrics(bf).horizontalAdvance(self._badge) + 14
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(t["surface"] if sel else t["soft"]))
            painter.drawRoundedRect(QRectF(bx, 13, bw, 18), 5, 5)
            painter.setPen(QColor(t["muted"]))
            painter.drawText(QRectF(bx, 13, bw, 18), Qt.AlignmentFlag.AlignCenter, self._badge)

        # Subtitle
        sf = self.font()
        sf.setPointSizeF(8.3)
        sf.setWeight(QFont.Weight.Normal)
        painter.setFont(sf)
        painter.setPen(QColor(t["muted"]))
        painter.drawText(QRectF(tx, 34, self.width() - tx - 14, self.height() - 42),
                         Qt.TextFlag.TextWordWrap, self._subtitle)


class ThemeCard(QAbstractButton):
    """Quiet Cut / Carbon theme swatch card (Light / Dark / System)."""

    def __init__(self, key: str, title: str):
        super().__init__()
        self.key = key
        self.setCheckable(True)
        self.setText(title)
        self.dark = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(74)

    def paintEvent(self, event):
        t = tokens(self.dark)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        sel = self.isChecked()
        bg = QColor("#2B3529" if (sel and self.dark) else t["surface"])
        bd = QColor(t["accent"] if (sel and self.dark) else (t["green"] if sel else t["line"]))
        painter.setPen(QPen(bd, 1.5 if sel else 1.0))
        painter.setBrush(bg)
        painter.drawRoundedRect(QRectF(0.5, 0.5, self.width() - 1, self.height() - 1), 8, 8)

        sw = QRectF(7, 7, self.width() - 14, 38)
        painter.setPen(Qt.PenStyle.NoPen)
        if self.key == "light":
            painter.setBrush(QColor("#F5F7F2"))
            painter.drawRoundedRect(sw, 5, 5)
            painter.setBrush(QColor("#B7E35D"))
            painter.drawRoundedRect(QRectF(sw.x() + 6, sw.y() + 6, 14, 26), 2, 2)
            painter.setBrush(QColor("#D7E0D2"))
            painter.drawRoundedRect(QRectF(sw.x() + 24, sw.y() + 6, sw.width() - 30, 26), 2, 2)
        elif self.key == "dark":
            painter.setBrush(QColor("#171918"))
            painter.drawRoundedRect(sw, 5, 5)
            painter.setBrush(QColor("#B7E35D"))
            painter.drawRoundedRect(QRectF(sw.x() + 6, sw.y() + 6, 14, 26), 2, 2)
            painter.setBrush(QColor("#3B433D"))
            painter.drawRoundedRect(QRectF(sw.x() + 24, sw.y() + 6, sw.width() - 30, 26), 2, 2)
        else:
            painter.setBrush(QColor("#F5F7F2"))
            painter.drawRoundedRect(sw, 5, 5)
            painter.setClipRect(QRectF(sw.x() + sw.width() / 2, sw.y(), sw.width() / 2, sw.height()))
            painter.setBrush(QColor("#171918"))
            painter.drawRoundedRect(sw, 5, 5)
            painter.setClipping(False)
            painter.setBrush(QColor("#B7E35D"))
            painter.drawRoundedRect(QRectF(sw.x() + 6, sw.y() + 6, 14, 26), 2, 2)

        font = self.font()
        font.setPointSizeF(8.0)
        font.setWeight(QFont.Weight.DemiBold if sel else QFont.Weight.Normal)
        painter.setFont(font)
        painter.setPen(QColor(t["ink"]))
        painter.drawText(QRectF(8, 48, self.width() - 16, 20),
                         Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self.text())


class StepBars(QWidget):
    """6-segment horizontal progress bar for the Setup wizard."""

    def __init__(self, steps: int = 6):
        super().__init__()
        self._steps = steps
        self._current = 0
        self.dark = False
        self.setFixedHeight(6)

    def set_step(self, step: int):
        self._current = max(0, min(self._steps - 1, step))
        self.update()

    def paintEvent(self, event):
        t = tokens(self.dark)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        gap = 4.0
        bw = max(6.0, (self.width() - gap * (self._steps - 1)) / self._steps)
        for i in range(self._steps):
            painter.setBrush(QColor(t["green"] if i <= self._current else t["line"]))
            painter.drawRoundedRect(QRectF(i * (bw + gap), 0, bw, 4), 2, 2)


class OnboardingHero(QWidget):
    """Animated deep-forest onboarding stage with welcome title, logo, and step visuals."""

    def __init__(self, steps: int = 3):
        super().__init__()
        self._steps = steps
        self._step = 0
        self._icon = "mark"
        self._phase = 0.0
        self._pop = 1.0
        self._intro = 0.0
        self.dark = False
        self.setFixedHeight(164)

        self._anim = QVariantAnimation(self)
        self._anim.setDuration(2600)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setLoopCount(-1)
        self._anim.valueChanged.connect(self._on_tick)

        self._pop_anim = QVariantAnimation(self)
        self._pop_anim.setDuration(320)
        self._pop_anim.setEasingCurve(QEasingCurve.Type.OutBack)
        self._pop_anim.setStartValue(0.75)
        self._pop_anim.setEndValue(1.0)
        self._pop_anim.valueChanged.connect(self._on_pop)

        self._intro_anim = QVariantAnimation(self)
        self._intro_anim.setDuration(550)
        self._intro_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._intro_anim.setStartValue(0.0)
        self._intro_anim.setEndValue(1.0)
        self._intro_anim.valueChanged.connect(self._on_intro)

    def _on_tick(self, v):
        self._phase = float(v)
        if self.isVisible():
            self.update()

    def _on_pop(self, v):
        self._pop = float(v)
        if self.isVisible():
            self.update()

    def _on_intro(self, v):
        self._intro = float(v)
        if self.isVisible():
            self.update()

    def set_step(self, step: int, icon_name: str):
        changed = (step != self._step) or (icon_name != self._icon)
        self._step = max(0, min(self._steps - 1, step))
        self._icon = icon_name
        if changed:
            self._pop_anim.stop()
            self._pop_anim.start()
            self._intro = 0.0
            self._intro_anim.stop()
            self._intro_anim.start()
        self.update()

    def showEvent(self, event):
        super().showEvent(event)
        if self._anim.state() != QVariantAnimation.State.Running:
            self._anim.start()
        self._intro = 0.0
        self._intro_anim.stop()
        self._intro_anim.start()

    def hideEvent(self, event):
        super().hideEvent(event)
        self._anim.stop()

    def paintEvent(self, event):
        t = tokens(self.dark)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = float(self.width()), float(self.height())
        dpr = self.devicePixelRatioF()
        rect = QRectF(0.5, 0.5, w - 1.0, h - 1.0)

        # Deep-forest hero card
        painter.setPen(QPen(QColor(t["hero_line"]), 1.0))
        painter.setBrush(QColor(t["hero"]))
        painter.drawRoundedRect(rect, 14, 14)

        cx = w * 0.5
        cy = h * (0.56 if self._step == 0 else 0.50)
        accent = QColor(t["accent"])
        hero_ink = QColor(t["hero_ink"])
        hero_muted = QColor(t["hero_muted"])
        breath = 0.5 + 0.5 * float(np.sin(self._phase * 2.0 * np.pi))

        # Gentle organic breathing glow behind the center badge
        glow = QRadialGradient(cx, cy, 88.0)
        glow_c = QColor(accent)
        glow_c.setAlpha(round((26 + 18 * breath) * (0.3 + 0.7 * self._intro)))
        glow.setColorAt(0.0, glow_c)
        glow.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(glow)
        painter.drawEllipse(QPointF(cx, cy), 88.0, 62.0)

        # Step pill (top-right)
        pill_text = f"Step {self._step + 1} of {self._steps}"
        pf = QFont(self.font())
        pf.setPointSize(9)
        pf.setWeight(QFont.Weight.DemiBold)
        painter.setFont(pf)
        tw = QFontMetrics(pf).horizontalAdvance(pill_text) + 18
        pill_rect = QRectF(w - tw - 14, 12, tw, 22)
        painter.setBrush(QColor(t["hero_pill"]))
        painter.drawRoundedRect(pill_rect, 11, 11)
        painter.setPen(QColor(t["hero_pill_ink"]))
        painter.drawText(pill_rect, Qt.AlignmentFlag.AlignCenter, pill_text)

        # Smooth slide/fade entrance per step
        slide = (1.0 - self._intro) * 6.0
        painter.save()
        painter.setOpacity(0.15 + 0.85 * self._intro)

        if self._step == 0:
            painter.drawPixmap(QPointF(cx - 53, 12 + slide * 0.5), logo_pixmap(t["hero_ink"], 106, 28, dpr))
            sub_f = QFont(self.font())
            sub_f.setPointSize(10)
            sub_f.setWeight(QFont.Weight.Medium)
            painter.setFont(sub_f)
            painter.setPen(hero_ink)
            painter.drawText(QRectF(16, h - 32 + slide * 0.4, w - 32, 22), Qt.AlignmentFlag.AlignCenter,
                             "Welcome — your voice, nothing else.")

            # Calm, organic studio voice wave (bell-curved, smooth traveling sine)
            painter.setPen(Qt.PenStyle.NoPen)
            for side in (-1, 1):
                for i in range(7):
                    bx = cx + side * (40 + i * 10) - 1.5
                    env = float(np.exp(-((i / 4.2) ** 2)))
                    wave = 0.5 + 0.5 * float(np.sin(self._phase * 2.0 * np.pi - i * 0.55 + (0.0 if side < 0 else 0.8)))
                    bh = 5.0 + 18.0 * env * (0.35 + 0.65 * wave)
                    vcol = QColor(accent)
                    vcol.setAlpha(round((65 + 125 * wave) * (0.35 + 0.65 * env)))
                    painter.setBrush(vcol)
                    painter.drawRoundedRect(QRectF(bx, cy - bh * 0.5, 3.0, bh), 1.5, 1.5)
        else:
            painter.drawPixmap(QPointF(14, 12), logo_pixmap(t["hero_ink"], 82, 22, dpr))
            cap_f = QFont(self.font())
            cap_f.setPointSize(10)
            cap_f.setWeight(QFont.Weight.Medium)
            painter.setFont(cap_f)
            painter.setPen(hero_muted)
            caption = "Route clean audio to your calling apps" if self._step == 1 else "Personalize your voice & you’re ready"
            painter.drawText(QRectF(16, h - 30 + slide * 0.4, w - 32, 20), Qt.AlignmentFlag.AlignCenter, caption)

            if self._step == 1:
                # Clean Mic -> shüsh -> Call App pill bridge with gentle pulse
                line_col = QColor(t["hero_line"])
                painter.setPen(QPen(line_col, 1.5))
                painter.drawLine(QPointF(cx - 88, cy), QPointF(cx + 88, cy))
                node_f = QFont(self.font())
                node_f.setPointSize(8)
                node_f.setWeight(QFont.Weight.DemiBold)
                painter.setFont(node_f)
                for nx, lbl in ((cx - 94, "Mic"), (cx + 94, "Calls")):
                    nr = QRectF(nx - 26, cy - 12, 52, 24)
                    painter.setPen(QPen(line_col, 1.0))
                    painter.setBrush(QColor(t["hero_pill"]))
                    painter.drawRoundedRect(nr, 12, 12)
                    painter.setPen(QColor(t["hero_pill_ink"]))
                    painter.drawText(nr, Qt.AlignmentFlag.AlignCenter, lbl)
            else:
                # Soft breathing 5-bar voiceprint on each side
                painter.setPen(Qt.PenStyle.NoPen)
                for side in (-1, 1):
                    for i in range(5):
                        bx = cx + side * (40 + i * 10) - 1.5
                        env = float(np.exp(-((i / 3.4) ** 2)))
                        wave = 0.5 + 0.5 * float(np.sin(self._phase * 2.0 * np.pi - i * 0.6))
                        bh = 5.0 + 16.0 * env * (0.4 + 0.6 * wave)
                        vcol = QColor(accent)
                        vcol.setAlpha(round((75 + 115 * wave) * (0.4 + 0.6 * env)))
                        painter.setBrush(vcol)
                        painter.drawRoundedRect(QRectF(bx, cy - bh * 0.5, 3.0, bh), 1.5, 1.5)

        painter.restore()

        # Subtle breathing outer ring (no spinning arc / radar)
        halo_col = QColor(accent)
        halo_col.setAlpha(round(32 + 42 * breath))
        painter.setPen(QPen(halo_col, 2.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(QPointF(cx, cy), 27.0 + 2.5 * breath, 27.0 + 2.5 * breath)

        # Central tactile badge with step icon
        badge_r = 24.0 * self._pop
        painter.setPen(QPen(accent, 1.4))
        painter.setBrush(QColor(t["power_inner"]))
        painter.drawEllipse(QPointF(cx, cy), badge_r, badge_r)

        ic_size = max(18, round(24 * self._pop))
        px = svg_pixmap(self._icon, t["accent"], size=ic_size, dpr=dpr)
        painter.drawPixmap(QPointF(cx - ic_size * 0.5, cy - ic_size * 0.5), px)


class HelpItem(QFrame):
    """Expandable accordion row matching Quiet Cut's <details class='help-item'>."""

    def __init__(self, title: str, details: str, action_btn: QPushButton | None = None):
        super().__init__()
        self.dark = False
        self._expanded = False
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 6, 0, 6)
        lay.setSpacing(4)

        self.hdr = QPushButton(f"▸  {title}")
        self.hdr.setObjectName("ghost")
        self.hdr.setCursor(Qt.CursorShape.PointingHandCursor)
        self.hdr.setStyleSheet("text-align: left; padding: 2px 0; min-height: 24px; font-size: 12px; font-weight: 600;")
        self.hdr.clicked.connect(self.toggle)
        self._title = title
        lay.addWidget(self.hdr)

        self.body = QWidget()
        bl = QVBoxLayout(self.body)
        bl.setContentsMargins(14, 2, 0, 4)
        bl.setSpacing(6)
        bl.addWidget(label(details, "muted"))
        if action_btn is not None:
            bl.addWidget(action_btn, alignment=Qt.AlignmentFlag.AlignLeft)
        self.body.hide()
        lay.addWidget(self.body)

    def toggle(self):
        self._expanded = not self._expanded
        self.hdr.setText(f"{'▾' if self._expanded else '▸'}  {self._title}")
        self.body.setVisible(self._expanded)


class Waveform(QWidget):
    """Quiet Cut 76px audio waveform with clean empty state."""

    def __init__(self):
        super().__init__()
        self.setFixedHeight(76)
        self.setAccessibleName("Recording waveform")
        self.bins = None
        self.progress = 0.0
        self.dark = False

    def clear(self):
        self.bins = None
        self.progress = 0.0
        self.update()

    def set_audio(self, data, reference_peak: float):
        self.bins = np.asarray([np.max(np.abs(part)) for part in np.array_split(data, 54)])
        self.bins /= max(0.01, reference_peak)
        self.update()

    def paintEvent(self, event):
        t = tokens(self.dark)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor(t["line"]), 1))
        painter.setBrush(QColor("#151816" if self.dark else t["bg"]))
        painter.drawRoundedRect(QRectF(0.5, 0.5, self.width() - 1, self.height() - 1), 8, 8)

        if self.bins is None:
            painter.setPen(QColor(t["muted"]))
            font = self.font()
            font.setPointSizeF(8.3)
            painter.setFont(font)
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No recording yet")
            return

        painter.setPen(Qt.PenStyle.NoPen)
        count = len(self.bins)
        gap = 3.0
        pad_x = 12.0
        bar_w = min(5.0, max(2.0, (self.width() - 2 * pad_x - gap * (count - 1)) / count))
        total_w = count * bar_w + (count - 1) * gap
        sx = (self.width() - total_w) / 2.0
        base = QColor(t["track"])
        active = QColor(t["green"])
        for index, magnitude in enumerate(self.bins):
            h = max(3.0, min(1.0, float(magnitude)) * (self.height() - 24))
            painter.setBrush(active if (index / count) <= self.progress or self.progress == 0.0 else base)
            painter.drawRoundedRect(
                QRectF(sx + index * (bar_w + gap), (self.height() - h) / 2, bar_w, h),
                bar_w / 2, bar_w / 2,
            )


class Toast(QFrame):
    """Non-blocking notification pill matching Quiet Cut's bottom toast."""

    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.dark = False
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setObjectName("toast")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 9, 12, 9)
        self._text = label("", "muted")
        lay.addWidget(self._text)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.hide)
        self.hide()

    def show_message(self, text: str, duration_ms: int = 2600):
        t = tokens(self.dark)
        self._text.setText(text)
        self._text.setStyleSheet(f"color: {t['bg']}; background: transparent; font-size: 11px;")
        self.setStyleSheet(f"QFrame#toast {{ background: {t['ink']}; border-radius: 8px; }}")
        self.adjustSize()
        self.reposition()
        self.show()
        self.raise_()
        self._timer.start(duration_ms)

    def reposition(self):
        p = self.parentWidget()
        if p is not None:
            self.setFixedWidth(max(180, p.width() - 24))
            self.adjustSize()
            self.move(12, max(12, p.height() - self.height() - 40))
