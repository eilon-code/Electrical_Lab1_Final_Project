from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QLabel, QInputDialog, QSpinBox,
)
from PySide6.QtGui import QColor, QPixmap, QIcon
from PySide6.QtCore import Qt, Signal


class LayerPanel(QWidget):
    """Top of the list = top of the stack. Layers are gallery drawings placed on the canvas."""
    copy_requested = Signal()     # "Copy drawing" button

    def __init__(self, doc, parent=None):
        super().__init__(parent)
        self.doc = doc
        self._refreshing = False

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(QLabel("Layers (top = drawn last)"))

        self.list = QListWidget()
        self.list.currentRowChanged.connect(self._row_changed)
        self.list.itemChanged.connect(self._item_changed)
        self.list.itemDoubleClicked.connect(self._rename)
        root.addWidget(self.list, 1)

        def buttons(*specs):
            row = QHBoxLayout()
            for text, slot in specs:
                b = QPushButton(text)
                b.clicked.connect(lambda _=False, s=slot: s())
                row.addWidget(b)
            root.addLayout(row)

        buttons(("Up", lambda: doc.move_layer(+1)), ("Down", lambda: doc.move_layer(-1)),
                ("Dup", doc.duplicate_layer), ("Del", doc.remove_layer))
        buttons(("Copy drawing", self.copy_requested.emit),)

        pos = QHBoxLayout()
        pos.addWidget(QLabel("X:"))
        self.x_spin = QSpinBox()
        self.y_spin = QSpinBox()
        for s in (self.x_spin, self.y_spin):
            s.setRange(-2048, 2048)
            s.valueChanged.connect(self._offset_edited)
        pos.addWidget(self.x_spin)
        pos.addWidget(QLabel("Y:"))
        pos.addWidget(self.y_spin)
        root.addLayout(pos)

        doc.structure_changed.connect(self.refresh)
        doc.active_changed.connect(self._sync_active)
        self.refresh()

    # ---- model -> view -----------------------------------------------
    def refresh(self):
        self._refreshing = True
        self.list.clear()
        layers = self.doc.layers
        gallery = self.doc.project.gallery
        for display_row, idx in enumerate(reversed(range(len(layers)))):
            layer = layers[idx]
            label = layer.name
            if layer.asset not in gallery:
                label += "  (missing drawing!)"
            if layer.locked:
                label += "  [locked]"
            item = QListWidgetItem(label)
            item.setData(Qt.UserRole, idx)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Checked if layer.visible else Qt.Unchecked)
            pm = QPixmap(14, 14)
            pm.fill(QColor(*layer.color))
            item.setIcon(QIcon(pm))
            self.list.addItem(item)
            if idx == self.doc.active:
                self.list.setCurrentRow(display_row)
        self._refreshing = False
        self._sync_offsets()

    def _sync_active(self):
        self._refreshing = True
        for row in range(self.list.count()):
            if self.list.item(row).data(Qt.UserRole) == self.doc.active:
                self.list.setCurrentRow(row)
        self._refreshing = False
        self._sync_offsets()

    def _sync_offsets(self):
        layer = self.doc.active_layer
        self._refreshing = True
        self.x_spin.setValue(layer.x if layer else 0)
        self.y_spin.setValue(layer.y if layer else 0)
        self.x_spin.setEnabled(layer is not None and not layer.locked)
        self.y_spin.setEnabled(layer is not None and not layer.locked)
        self._refreshing = False

    # ---- view -> model -----------------------------------------------
    def _row_changed(self, row):
        if self._refreshing or row < 0:
            return
        self.doc.set_active(self.list.item(row).data(Qt.UserRole))

    def _item_changed(self, item):
        if not self._refreshing:
            self.doc.set_layer_visible(item.data(Qt.UserRole), item.checkState() == Qt.Checked)

    def _offset_edited(self, _value):
        if not self._refreshing and self.doc.active_layer is not None:
            self.doc.set_layer_offset(self.doc.active, self.x_spin.value(), self.y_spin.value())

    def _rename(self, item):
        self.rename_index(item.data(Qt.UserRole))

    def rename_active(self):
        if self.doc.active_layer is not None:
            self.rename_index(self.doc.active)

    def rename_index(self, idx):
        name, ok = QInputDialog.getText(self, "Rename layer", "Name:", text=self.doc.layers[idx].name)
        if ok:
            self.doc.rename_layer(idx, name.strip())
