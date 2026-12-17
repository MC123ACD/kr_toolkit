from PySide6 import QtCore

from .base_point_spin_box import BasePointSpinBox
from .spin_box import SpinBox


class PointSpinBox(BasePointSpinBox[int, QtCore.QPoint, SpinBox]):
    """点旋钮，`int` 类型。"""

    ...
