from PySide6 import QtCore

from .base_size_spin_box import BaseSizeSpinBox
from .spin_box import SpinBox


class SizeSpinBox(BaseSizeSpinBox[int, QtCore.QSize, SpinBox]):
    """大小旋钮，`int` 类型。"""

    ...
