from PySide6.QtCore import QObject, Signal

from assets.layer import Layer
from assets.project import Project

MAX_UNDO = 100


class Document(QObject):
    """Composition: project + current variant + active layer + undo."""
    changed = Signal()            # something visible changed -> repaint
    structure_changed = Signal()  # layers / variants added, removed, renamed, reordered
    active_changed = Signal()     # only the selected layer changed

    def __init__(self, project: Project, parent=None):
        super().__init__(parent)
        self.project = project
        self.variant = next(iter(project.variants))
        self.active = len(self.layers) - 1
        self._undo: list = []
        self._redo: list = []

    # ---- accessors ----------------------------------------------------
    @property
    def layers(self) -> list[Layer]:
        return self.project.variants[self.variant]

    @property
    def active_layer(self) -> Layer | None:
        return self.layers[self.active] if 0 <= self.active < len(self.layers) else None

    def set_project(self, project: Project):
        self.project = project
        self.variant = next(iter(project.variants))
        self.active = len(self.layers) - 1
        self._undo.clear()
        self._redo.clear()
        self.structure_changed.emit()

    def set_variant(self, name: str):
        if name in self.project.variants and name != self.variant:
            self.variant = name
            self.active = len(self.layers) - 1
            self.structure_changed.emit()

    def set_active(self, index: int):
        if 0 <= index < len(self.layers) and index != self.active:
            self.active = index
            self.active_changed.emit()

    # ---- undo / redo --------------------------------------------------
    def _snapshot(self):
        return (self.variant, [l.copy() for l in self.layers], self.active)

    def push_undo(self):
        self._undo.append(self._snapshot())
        if len(self._undo) > MAX_UNDO:
            self._undo.pop(0)
        self._redo.clear()

    def discard_last_undo(self):
        if self._undo:
            self._undo.pop()

    def _restore(self, snap):
        variant, layers, active = snap
        if variant not in self.project.variants:
            return
        self.variant = variant
        self.project.variants[variant] = [l.copy() for l in layers]
        self.active = min(active, len(layers) - 1)
        self.structure_changed.emit()
        self.changed.emit()

    def undo(self):
        if self._undo:
            self._redo.append(self._snapshot())
            self._restore(self._undo.pop())

    def redo(self):
        if self._redo:
            self._undo.append(self._snapshot())
            self._restore(self._redo.pop())

    # ---- layer operations (each one is undoable) ---------------------
    def _insert(self, layer: Layer):
        self.push_undo()
        pos = self.active + 1 if self.active_layer is not None else len(self.layers)
        self.layers.insert(pos, layer)
        self.active = pos
        self.structure_changed.emit()
        self.changed.emit()

    def add_layer(self, asset_name: str):
        """New layer showing a gallery drawing, in that drawing's default colour."""
        asset = self.project.gallery.get(asset_name)
        color = asset.default_color if asset else (231, 76, 60)
        self._insert(Layer(asset_name, color=color))

    def duplicate_layer(self):
        if self.active_layer is not None:
            copy = self.active_layer.copy()
            copy.name += " copy"
            self._insert(copy)

    def remove_layer(self):
        if self.active_layer is None:
            return
        self.push_undo()
        del self.layers[self.active]
        self.active = min(self.active, len(self.layers) - 1)
        self.structure_changed.emit()
        self.changed.emit()

    def move_layer(self, delta: int):
        """delta=+1 moves the active layer up (towards the top of the stack)."""
        new = self.active + delta
        if self.active_layer is None or not (0 <= new < len(self.layers)):
            return
        self.push_undo()
        self.layers[self.active], self.layers[new] = self.layers[new], self.layers[self.active]
        self.active = new
        self.structure_changed.emit()
        self.changed.emit()

    def rename_layer(self, index: int, name: str):
        if 0 <= index < len(self.layers) and name and name != self.layers[index].name:
            self.push_undo()
            self.layers[index].name = name
            self.structure_changed.emit()

    def set_layer_color(self, index: int, rgb):
        if 0 <= index < len(self.layers) and tuple(rgb) != self.layers[index].color:
            self.push_undo()
            self.layers[index].color = tuple(rgb)
            self.structure_changed.emit()
            self.changed.emit()

    def set_layer_visible(self, index: int, visible: bool):
        if 0 <= index < len(self.layers) and self.layers[index].visible != visible:
            self.push_undo()
            self.layers[index].visible = visible
            self.changed.emit()

    def set_layer_locked(self, index: int, locked: bool):
        if 0 <= index < len(self.layers) and self.layers[index].locked != locked:
            self.push_undo()
            self.layers[index].locked = locked
            self.structure_changed.emit()

    def set_layer_offset(self, index: int, x: int, y: int, undo=True):
        """Move a layer. Pass undo=False while dragging (caller pushes one undo step)."""
        if not (0 <= index < len(self.layers)):
            return
        layer = self.layers[index]
        if layer.locked or (layer.x, layer.y) == (x, y):
            return
        if undo:
            self.push_undo()
        layer.x, layer.y = int(x), int(y)
        self.changed.emit()
        self.active_changed.emit()        # refreshes the X/Y boxes

    # ---- variants / canvas -------------------------------------------
    def add_variant(self, name: str, copy_current=True):
        self.push_undo()
        self.project.add_variant(name, copy_from=self.variant if copy_current else None)
        self.variant = name
        self.active = len(self.layers) - 1
        self.structure_changed.emit()
        self.changed.emit()

    def rename_variant(self, new: str):
        if new and new != self.variant:
            self.project.rename_variant(self.variant, new)
            self.variant = new
            self._undo.clear()
            self._redo.clear()
            self.structure_changed.emit()

    def remove_variant(self):
        self.project.remove_variant(self.variant)
        self.variant = next(iter(self.project.variants))
        self.active = len(self.layers) - 1
        self._undo.clear()
        self._redo.clear()
        self.structure_changed.emit()
        self.changed.emit()

    def resize(self, width: int, height: int):
        self.project.resize(width, height)
        self.structure_changed.emit()
        self.changed.emit()

    def rename_asset(self, old: str, new: str):
        self.project.rename_asset(old, new)
        self._undo.clear()      # old snapshots would still point at the old name
        self._redo.clear()
        self.structure_changed.emit()
