from PySide6.QtGui import QPainter, QColor, QPen
from PySide6.QtCore import Qt

from editor.canvas import GridCanvas, EMPTY_RGB


class ComposeCanvas(GridCanvas):
    """Part 2: shows the composition. Drag with the mouse to move the active layer.

    Clicking on a pixel of another layer selects that layer (topmost wins).
    """

    def __init__(self, doc, parent=None):
        super().__init__(parent)
        self.doc = doc
        self.setFocusPolicy(Qt.StrongFocus)
        self._drag_from = None
        self._orig = None
        self._before = None
        doc.changed.connect(self.update)
        doc.structure_changed.connect(self.update)
        doc.active_changed.connect(self.update)

    def _size(self):
        return self.doc.project.width, self.doc.project.height

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#252525"))
        proj = self.doc.project
        self._draw_rgb(p, proj.composite(self.doc.variant, EMPTY_RGB))

        layer = self.doc.active_layer           # dashed box = extent of the active layer
        asset = proj.gallery.get(layer.asset) if layer else None
        if asset is not None:
            cell, ox, oy = self._geometry()
            pen = QPen(QColor("#2ecc71"), 1, Qt.DashLine)
            p.setPen(pen)
            p.drawRect(ox + layer.x * cell, oy + layer.y * cell,
                       asset.bitmap.width * cell, asset.bitmap.height * cell)

    def _pick(self, x, y):
        """Index of the topmost visible layer that has a set pixel at (x, y)."""
        proj = self.doc.project
        if not self._inside(x, y):
            return None
        for i in range(len(self.doc.layers) - 1, -1, -1):
            layer = self.doc.layers[i]
            if layer.visible and proj.layer_mask(layer)[y, x]:
                return i
        return None

    def keyPressEvent(self, event):
        steps = {Qt.Key_Left: (-1, 0), Qt.Key_Right: (1, 0), Qt.Key_Up: (0, -1), Qt.Key_Down: (0, 1)}
        layer = self.doc.active_layer
        if event.key() in steps and layer is not None:
            k = 8 if event.modifiers() & Qt.ShiftModifier else 1
            dx, dy = steps[event.key()]
            self.doc.set_layer_offset(self.doc.active, layer.x + dx * k, layer.y + dy * k)
        else:
            super().keyPressEvent(event)

    def mousePressEvent(self, event):
        if event.button() != Qt.LeftButton:
            return
        self.setFocus()
        pos = self._pixel_at(event.position().toPoint())
        picked = self._pick(*pos)
        if picked is not None:
            self.doc.set_active(picked)
        layer = self.doc.active_layer
        if layer is None or layer.locked:
            return
        self.doc.push_undo()
        self._before = (layer.x, layer.y)
        self._drag_from = pos

    def mouseMoveEvent(self, event):
        super().mouseMoveEvent(event)
        layer = self.doc.active_layer
        if self._drag_from is None or layer is None:
            return
        x, y = self._pixel_at(event.position().toPoint())
        self.doc.set_layer_offset(self.doc.active,
                                  self._before[0] + x - self._drag_from[0],
                                  self._before[1] + y - self._drag_from[1], undo=False)

    def mouseReleaseEvent(self, event):
        if self._drag_from is None:
            return
        layer = self.doc.active_layer
        if layer is None or (layer.x, layer.y) == self._before:
            self.doc.discard_last_undo()
        self._drag_from = self._before = None
