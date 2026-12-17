from PySide6 import QtCore

from .base_rect_spin_box import BaseRectSpinBox
from .multi_spin_box_f_mixin import MultiSpinBoxFMixin
from .point_f_spin_box import PointFSpinBox
from .size_f_spin_box import SizeFSpinBox
from .spin_box_f import SpinBoxF


class RectFSpinBox(
    MultiSpinBoxFMixin[QtCore.QRectF],
    BaseRectSpinBox[
        float,
        QtCore.QRectF,
        SpinBoxF,
        QtCore.QPointF,
        PointFSpinBox,
        QtCore.QSizeF,
        SizeFSpinBox,
    ],
):
    """矩形旋钮，`float` 类型。"""

    value_changed = QtCore.Signal(QtCore.QRectF)
    """矩形值改变时发出。

    Args:
        1 (QtCore.QRectF): 改变后的矩形值。
    """

    POSITION_SPIN_BOX_CLASS = PointFSpinBox
    SIZE_SPIN_BOX_CLASS = SizeFSpinBox
