from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QListWidget, QListWidgetItem, QLabel, QDialog, QFormLayout,
    QLineEdit, QSpinBox, QDialogButtonBox,
)
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt, Signal, QSize

from editor.qt_utils import bitmap_thumbnail


class GalleryList(QWidget):
    """Thumbnails of every drawing in the gallery."""
    asset_selected = Signal(str)     # single click / arrow keys
    asset_activated = Signal(str)    # double click

    def __init__(self, gallery, title="Gallery", parent=None):
        super().__init__(parent)
        self.gallery = gallery
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(QLabel(title))
        self.list = QListWidget()
        self.list.setViewMode(QListWidget.IconMode)
        self.list.setIconSize(QSize(64, 64))
        self.list.setGridSize(QSize(92, 96))
        self.list.setResizeMode(QListWidget.Adjust)
        self.list.setMovement(QListWidget.Static)
        self.list.setWordWrap(True)
        self.list.currentItemChanged.connect(self._current_changed)
        self.list.itemDoubleClicked.connect(lambda it: self.asset_activated.emit(it.data(Qt.UserRole)))
        root.addWidget(self.list, 1)
        gallery.add_listener(self.refresh)
        self.refresh()

    def current_name(self):
        item = self.list.currentItem()
        return item.data(Qt.UserRole) if item else None

    def select(self, name, notify=False):
        self.list.blockSignals(not notify)
        for i in range(self.list.count()):
            if self.list.item(i).data(Qt.UserRole) == name:
                self.list.setCurrentRow(i)
                break
        else:
            self.list.setCurrentRow(-1)
        self.list.blockSignals(False)

    def refresh(self):
        keep = self.current_name()
        self.list.blockSignals(True)
        self.list.clear()
        for name in self.gallery.names():
            asset = self.gallery.get(name)
            item = QListWidgetItem(QIcon(bitmap_thumbnail(asset.bitmap, asset.default_color)), name)
            item.setData(Qt.UserRole, name)
            item.setToolTip(f"{name}  ({asset.bitmap.width}×{asset.bitmap.height})")
            self.list.addItem(item)
        self.list.blockSignals(False)
        self.select(keep)

    def update_thumb(self, name):
        asset = self.gallery.get(name)
        for i in range(self.list.count()):
            item = self.list.item(i)
            if asset and item.data(Qt.UserRole) == name:
                item.setIcon(QIcon(bitmap_thumbnail(asset.bitmap, asset.default_color)))

    def _current_changed(self, item, _previous):
        if item is not None:
            self.asset_selected.emit(item.data(Qt.UserRole))


class NewAssetDialog(QDialog):
    def __init__(self, parent=None, default_name="new_drawing", w=32, h=16):
        super().__init__(parent)
        self.setWindowTitle("New drawing")
        form = QFormLayout(self)
        self.name = QLineEdit(default_name)
        self.w = QSpinBox()
        self.w.setRange(1, 256)
        self.w.setValue(w)
        self.h = QSpinBox()
        self.h.setRange(1, 256)
        self.h.setValue(h)
        form.addRow("Name:", self.name)
        form.addRow("Width:", self.w)
        form.addRow("Height:", self.h)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def values(self):
        return self.name.text().strip(), self.w.value(), self.h.value()
