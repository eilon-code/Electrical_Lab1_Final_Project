from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QPushButton, QCheckBox, QDialogButtonBox,
)
from PySide6.QtCore import Qt

from exporters.mif_exporter import mif_layout


class MifExportDialog(QDialog):
    """Pick the gallery drawings that go into one mask ROM, and their order.

    First ticked drawing starts at address 0; the list shows where each one lands.
    """

    def __init__(self, gallery, order=None, checked=None, pad=True, parent=None):
        super().__init__(parent)
        self.gallery = gallery
        self.setWindowTitle("Export mask ROM (.mif)")
        self.resize(460, 460)
        root = QVBoxLayout(self)
        root.addWidget(QLabel("Tick the drawings to put in the ROM. Memory order = list order\n"
                              "(first ticked drawing starts at address 0)."))

        names = [n for n in (order or []) if n in gallery]
        names += [n for n in gallery.names() if n not in names]
        self.list = QListWidget()
        for n in names:
            item = QListWidgetItem()
            item.setData(Qt.UserRole, n)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            on = checked is None or n in checked
            item.setCheckState(Qt.Checked if on else Qt.Unchecked)
            self.list.addItem(item)
        self.list.itemChanged.connect(lambda _item: self._relabel())
        root.addWidget(self.list, 1)

        move = QHBoxLayout()
        up, down = QPushButton("Move up"), QPushButton("Move down")
        up.clicked.connect(lambda: self._move(-1))
        down.clicked.connect(lambda: self._move(+1))
        move.addWidget(up)
        move.addWidget(down)
        move.addStretch()
        root.addLayout(move)

        self.pad = QCheckBox("Pad DEPTH up to a power of two (unused words = 0)")
        self.pad.setChecked(pad)
        self.pad.toggled.connect(lambda _on: self._relabel())
        root.addWidget(self.pad)

        self.summary = QLabel()
        root.addWidget(self.summary)

        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        root.addWidget(self.buttons)
        self._relabel()

    # ---- results -------------------------------------------------------
    def order(self):
        return [self.list.item(i).data(Qt.UserRole) for i in range(self.list.count())]

    def selected(self):
        return [self.list.item(i).data(Qt.UserRole) for i in range(self.list.count())
                if self.list.item(i).checkState() == Qt.Checked]

    def pad_pow2(self):
        return self.pad.isChecked()

    # ---- helpers ---------------------------------------------------------
    def _move(self, delta):
        row = self.list.currentRow()
        new = row + delta
        if row < 0 or not (0 <= new < self.list.count()):
            return
        item = self.list.takeItem(row)
        self.list.insertItem(new, item)
        self.list.setCurrentRow(new)
        self._relabel()

    def _relabel(self):
        items = [(n, self.gallery.get(n).bitmap) for n in self.selected()]
        self.buttons.button(QDialogButtonBox.Ok).setEnabled(bool(items))
        bases = {}
        if items:
            layout, total, depth, bits, digits = mif_layout(items, self.pad.isChecked())
            bases = {n: f"0x{b:0{digits}X}" for (n, _), b in zip(items, layout)}
            self.summary.setText(f"{len(items)} drawing(s), {total} words  ->  DEPTH {depth}, {bits} address bits")
        else:
            self.summary.setText("Tick at least one drawing.")
        self.list.blockSignals(True)
        for i in range(self.list.count()):
            item = self.list.item(i)
            n = item.data(Qt.UserRole)
            bm = self.gallery.get(n).bitmap
            where = f"base {bases[n]}" if n in bases else "not exported"
            item.setText(f"{n}    {bm.width}x{bm.height}    {where}")
        self.list.blockSignals(False)
