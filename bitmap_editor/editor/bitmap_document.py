from PySide6.QtCore import QObject, Signal
import numpy as np

MAX_UNDO = 100


class BitmapDocument(QObject):
    """Edits ONE gallery drawing in place (undo/redo, dirty flag, save)."""
    changed = Signal()            # pixels or default colour changed
    structure_changed = Signal()  # a different drawing was opened / resized

    def __init__(self, gallery, parent=None):
        super().__init__(parent)
        self.gallery = gallery
        self.name: str | None = None
        self.dirty = False
        self._undo: list = []
        self._redo: list = []

    @property
    def asset(self):
        return self.gallery.get(self.name) if self.name else None

    def open(self, name):
        self.name = name if name in self.gallery else None
        self.dirty = False
        self._undo.clear()
        self._redo.clear()
        self.structure_changed.emit()
        self.changed.emit()

    def close(self):
        self.open(None)

    # ---- undo / redo (pixel snapshots) -------------------------------
    def push_undo(self):
        if self.asset is None:
            return
        self._undo.append(self.asset.bitmap.pixels.copy())
        if len(self._undo) > MAX_UNDO:
            self._undo.pop(0)
        self._redo.clear()

    def discard_last_undo(self):
        if self._undo:
            self._undo.pop()

    def undo(self):
        if self.asset is not None and self._undo:
            self._redo.append(self.asset.bitmap.pixels.copy())
            self.asset.bitmap.pixels[:, :] = self._undo.pop()
            self.mark_changed()

    def redo(self):
        if self.asset is not None and self._redo:
            self._undo.append(self.asset.bitmap.pixels.copy())
            self.asset.bitmap.pixels[:, :] = self._redo.pop()
            self.mark_changed()

    # ---- edits --------------------------------------------------------
    def mark_changed(self):
        self.dirty = True
        self.changed.emit()

    def set_default_color(self, rgb):
        if self.asset is not None and tuple(rgb) != self.asset.default_color:
            self.asset.default_color = tuple(rgb)
            self.mark_changed()

    def paste(self, bitmap, replace=False) -> bool:
        """Put `bitmap` on the open drawing at its top-left corner (clipped to its size).

        Default merges (set pixels are added, the rest is kept); replace=True
        clears the drawing first. One undo step. Returns False if nothing changed.
        """
        asset = self.asset
        if asset is None:
            return False
        dst = asset.bitmap.pixels
        before = dst.copy()
        self.push_undo()
        if replace:
            dst[:, :] = 0
        h, w = min(dst.shape[0], bitmap.height), min(dst.shape[1], bitmap.width)
        dst[:h, :w] |= bitmap.pixels[:h, :w]
        if np.array_equal(dst, before):
            self.discard_last_undo()
            return False
        self.mark_changed()
        return True

    def resize(self, width: int, height: int):
        if self.asset is None:
            return
        self.asset.bitmap = self.asset.bitmap.resized(width, height)
        self._undo.clear()
        self._redo.clear()
        self.dirty = True
        self.structure_changed.emit()
        self.changed.emit()

    def save(self):
        if self.name:
            self.gallery.save(self.name)
            self.dirty = False
