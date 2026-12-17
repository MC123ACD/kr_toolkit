"""控件工具函数模块。"""

from PIL import Image
from PySide6 import QtCore, QtGui, QtWidgets


def pil_image_to_pixmap(image: Image.Image) -> QtGui.QPixmap:
    """将 `PIL.Image` 转换为 `QPixmap`。"""
    qimage = QtGui.QImage(
        image.tobytes("raw", "RGBA"),
        image.width,
        image.height,
        4 * image.width,
        QtGui.QImage.Format.Format_RGBA8888,
    ).copy()
    return QtGui.QPixmap.fromImage(qimage)
