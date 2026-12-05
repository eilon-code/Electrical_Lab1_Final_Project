import numpy as np
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtCore import Qt


def rgb_to_qimage(rgb: np.ndarray) -> QImage:
    rgb = np.ascontiguousarray(rgb, dtype=np.uint8)
    h, w, _ = rgb.shape
    return QImage(rgb.data, w, h, w * 3, QImage.Format_RGB888).copy()   # copy: detach from numpy


def bitmap_thumbnail(bitmap, color, size=64, background=(40, 40, 40)) -> QPixmap:
    rgb = np.empty((bitmap.height, bitmap.width, 3), dtype=np.uint8)
    rgb[:, :] = background
    rgb[bitmap.pixels.astype(bool)] = color
    return QPixmap.fromImage(rgb_to_qimage(rgb)).scaled(
        size, size, Qt.KeepAspectRatio, Qt.FastTransformation)
