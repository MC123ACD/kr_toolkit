from PySide6 import QtCore

from .base_rect_spin_box import BaseRectSpinBox
from .point_spin_box import PointSpinBox
from .size_spin_box import SizeSpinBox
from .spin_box import SpinBox


class RectSpinBox(
    BaseRectSpinBox[
        int,
        QtCore.QRect,
        SpinBox,
        QtCore.QPoint,
        PointSpinBox,
        QtCore.QSize,
        SizeSpinBox,
    ]
):
    """矩形旋钮，`int` 类型。"""

    ...
