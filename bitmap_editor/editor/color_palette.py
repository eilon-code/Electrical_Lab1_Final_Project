from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QColorDialog
from PySide6.QtGui import QColor
from PySide6.QtCore import Signal


class ColorPalette(QWidget):
    """Colour button for the *active layer*. Emits color_changed on pick."""
    color_changed = Signal(QColor)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.color = QColor("#e74c3c")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.preview = QPushButton("Layer color")
        self.preview.clicked.connect(self.choose_color)
        layout.addWidget(self.preview)
        self._update_button()

    def set_color(self, color: QColor):
        """Update the button without emitting (used when the active layer changes)."""
        self.color = QColor(color)
        self._update_button()

    def choose_color(self):
        color = QColorDialog.getColor(self.color, self, "Layer color")
        if color.isValid():
            self.color = color
            self._update_button()
            self.color_changed.emit(color)

    def _update_button(self):
        text = "white" if self.color.lightness() < 140 else "black"
        self.preview.setStyleSheet(
            f"QPushButton {{ background-color: {self.color.name()}; "
            f"color: {text}; padding: 6px; border: 1px solid #555; }}"
        )
