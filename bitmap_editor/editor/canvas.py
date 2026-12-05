import numpy as np
from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QColor, QPen
from PySide6.QtCore import Qt, Signal, QRect

from editor import tools as T
from editor.qt_utils import rgb_to_qimage

EMPTY_RGB = (56, 56, 56)


class GridCanvas(QWidget):
    """Shared geometry + painting for a zoomed pixel grid."""
    cursor_moved = Signal(int, int)   # pixel under the mouse (-1, -1 when outside)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(420, 300)
        self.setMouseTracking(True)

    def _size(self):                  # (w, h) in pixels of what is shown
        raise NotImplementedError

    def _geometry(self):
        w, h = self._size()
        cell = max(min(self.width() // max(w, 1), self.height() // max(h, 1)), 2)
        return cell, (self.width() - w * cell) // 2, (self.height() - h * cell) // 2

    def _pixel_at(self, pos, clamp=False):
        cell, ox, oy = self._geometry()
        w, h = self._size()
        x, y = (pos.x() - ox) // cell, (pos.y() - oy) // cell
        if clamp:
            x, y = min(max(x, 0), w - 1), min(max(y, 0), h - 1)
        return int(x), int(y)

    def _inside(self, x, y):
        w, h = self._size()
        return 0 <= x < w and 0 <= y < h

    def _draw_rgb(self, p, rgb):
        """Draw an (H, W, 3) array scaled with nearest neighbour, plus grid and outline."""
        h, w, _ = rgb.shape
        cell, ox, oy = self._geometry()
        p.drawImage(QRect(ox, oy, w * cell, h * cell), rgb_to_qimage(rgb))
        if cell >= 6:
            p.setPen(QPen(QColor(85, 85, 85), 1))
            for x in range(w + 1):
                p.drawLine(ox + x * cell, oy, ox + x * cell, oy + h * cell)
            for y in range(h + 1):
                p.drawLine(ox, oy + y * cell, ox + w * cell, oy + y * cell)
        p.setPen(QPen(QColor("#f1c40f"), 1))
        p.drawRect(ox, oy, w * cell, h * cell)

    def mouseMoveEvent(self, event):
        x, y = self._pixel_at(event.position().toPoint())
        self.cursor_moved.emit(*((x, y) if self._inside(x, y) else (-1, -1)))

    def leaveEvent(self, event):
        self.cursor_moved.emit(-1, -1)


class BitmapCanvas(GridCanvas):
    """Part 1: draw on a single gallery drawing."""

    def __init__(self, doc, parent=None):
        super().__init__(parent)
        self.doc = doc
        self.tool = T.PENCIL
        self._drawing = False
        self._value = 1
        self._last = None
        self._start = None
        self._preview = []
        self._before = None
        doc.changed.connect(self.update)
        doc.structure_changed.connect(self.update)

    def set_tool(self, tool):
        self.tool = tool

    def _size(self):
        a = self.doc.asset
        return (a.bitmap.width, a.bitmap.height) if a else (1, 1)

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#252525"))
        asset = self.doc.asset
        if asset is None:
            p.setPen(QColor("#aaaaaa"))
            p.drawText(self.rect(), Qt.AlignCenter, "Select a drawing from the gallery (or create one)")
            return
        b = asset.bitmap
        rgb = np.empty((b.height, b.width, 3), dtype=np.uint8)
        rgb[:, :] = EMPTY_RGB
        rgb[b.pixels.astype(bool)] = asset.default_color
        self._draw_rgb(p, rgb)
        if self._preview:
            cell, ox, oy = self._geometry()
            ghost = QColor(255, 255, 255, 110) if self._value else QColor(0, 0, 0, 140)
            for x, y in self._preview:
                if self._inside(x, y):
                    p.fillRect(ox + x * cell, oy + y * cell, cell, cell, ghost)

    def _plot(self, points):
        bm = self.doc.asset.bitmap
        for x, y in points:
            bm.set_pixel(x, y, self._value)

    def mousePressEvent(self, event):
        if event.button() not in (Qt.LeftButton, Qt.RightButton) or self.doc.asset is None:
            return
        self._value = 0 if (event.button() == Qt.RightButton or self.tool == T.ERASER) else 1
        pos = event.position().toPoint()
        x, y = self._pixel_at(pos)
        self.doc.push_undo()
        self._before = self.doc.asset.bitmap.pixels.copy()
        self._drawing = True
        if self.tool == T.FILL:
            if self._inside(x, y):
                T.flood_fill(self.doc.asset.bitmap.pixels, x, y, self._value)
            self._finish()
        elif self.tool in (T.PENCIL, T.ERASER):
            self._last = (x, y)
            self._plot([(x, y)])
            self.doc.mark_changed()
        else:
            self._start = self._pixel_at(pos, clamp=True)
            self._preview = [self._start]
            self.update()

    def mouseMoveEvent(self, event):
        super().mouseMoveEvent(event)
        if not self._drawing or self.doc.asset is None:
            return
        pos = event.position().toPoint()
        if self.tool in (T.PENCIL, T.ERASER):
            px, py = self._pixel_at(pos)
            if self._last is not None:
                self._plot(T.line_points(*self._last, px, py))     # no gaps on fast drags
            self._last = (px, py)
            self.doc.mark_changed()
        elif self.tool in (T.LINE, T.RECT, T.RECT_FILLED):
            ex, ey = self._pixel_at(pos, clamp=True)
            sx, sy = self._start
            self._preview = (T.line_points(sx, sy, ex, ey) if self.tool == T.LINE
                             else T.rect_points(sx, sy, ex, ey, filled=(self.tool == T.RECT_FILLED)))
            self.update()

    def mouseReleaseEvent(self, event):
        if not self._drawing:
            return
        if self.doc.asset is not None and self._preview and self.tool in (T.LINE, T.RECT, T.RECT_FILLED):
            self._plot(self._preview)
        self._finish()

    def _finish(self):
        asset = self.doc.asset
        if asset is not None and self._before is not None:
            if np.array_equal(asset.bitmap.pixels, self._before):
                self.doc.discard_last_undo()          # nothing changed -> no undo step
            else:
                self.doc.mark_changed()
        self._drawing = False
        self._last = self._start = self._before = None
        self._preview = []
        self.update()
