from typing import ClassVar

from PySide6 import QtCore, QtGui, QtWidgets

from kr_toolkit.constants.common_constants import INT_MAX


class BaseSpinBox[
    NumberT: int | float, QSpinBoxT: QtWidgets.QSpinBox | QtWidgets.QDoubleSpinBox
](QtWidgets.QWidget):
    """旋钮控件基类。"""

    value_changed = QtCore.Signal(int)
    """值改变时发出。

    Args:
        1 (int): 改变后的值。
    """

    # region 属性
    _QSPIN_BOX_CLASS: ClassVar = QtWidgets.QSpinBox
    """旋钮类。"""

    _qspin_box: QSpinBoxT
    """旋钮。"""
    _prefix_label: QtWidgets.QLabel
    """前缀标签。"""
    _suffix_label: QtWidgets.QLabel
    """后缀标签。"""
    # endregion

    def __init__(
        self,
        parent: QtWidgets.QWidget | None = None,
        prefix: str = "",
        suffix: str = "",
        single_step: NumberT = 1,
        minimum: NumberT = 0,
        maximum: NumberT = INT_MAX,
        value: NumberT = 0,
    ) -> None:
        super().__init__(parent)
        h_layout = QtWidgets.QHBoxLayout(self)
        h_layout.setContentsMargins(0, 0, 0, 0)

        self._prefix_label = QtWidgets.QLabel(prefix)
        self._prefix_label.setProperty("role", "spin_prefix")
        h_layout.addWidget(self._prefix_label)

        self._qspin_box = self._QSPIN_BOX_CLASS()
        self.set_range(minimum, maximum)
        self.set_single_step(single_step)
        self.set_value(value)
        self._qspin_box.valueChanged.connect(self.value_changed)
        self._qspin_box.setFixedWidth(100)
        h_layout.addWidget(self._qspin_box)

        self._suffix_label = QtWidgets.QLabel(suffix)
        self._suffix_label.setProperty("role", "spin_suffix")
        h_layout.addWidget(self._suffix_label)

    def get_prefix_label(self) -> QtWidgets.QLabel:
        """获取前缀标签。"""
        return self._prefix_label

    def get_prefix(self) -> str:
        """获取前缀。"""
        return self.get_prefix_label().text()

    def set_prefix(self, prefix: str) -> None:
        """设置前缀。"""
        self.get_prefix_label().setText(prefix)

    def get_suffix_label(self) -> QtWidgets.QLabel:
        """获取后缀标签。"""
        return self._suffix_label

    def get_suffix(self) -> str:
        """获取后缀。"""
        return self.get_suffix_label().text()

    def set_suffix(self, suffix: str) -> None:
        """设置后缀。"""
        self.get_suffix_label().setText(suffix)

    def get_single_step(self) -> NumberT:
        """获取单步长。"""
        return self.get_qspin_box().singleStep()

    def set_single_step(self, single_step: NumberT) -> None:
        """设置单步长。"""
        self.get_qspin_box().setSingleStep(single_step)

    def get_qspin_box(self) -> QSpinBoxT:
        """获取旋钮。"""
        return self._qspin_box

    def get_minimum(self) -> NumberT:
        """获取最小值。"""
        return self.get_qspin_box().minimum()

    def set_minimum(self, minimum: NumberT) -> None:
        """设置最小值。"""
        self.get_qspin_box().setMinimum(minimum)

    def get_maximum(self) -> NumberT:
        """获取最大值。"""
        return self.get_qspin_box().maximum()

    def set_maximum(self, maximum: NumberT) -> None:
        """设置最大值。"""
        self.get_qspin_box().setMaximum(maximum)

    def set_range(self, minimum: NumberT, maximum: NumberT) -> None:
        """设置范围。"""
        self.get_qspin_box().setRange(minimum, maximum)

    def set_range_from_tuple(self, range: tuple[NumberT, NumberT]) -> None:
        """根据元组设置范围。"""
        self.set_range(*range)

    def get_value(self) -> NumberT:
        """获取值。"""
        return self.get_qspin_box().value()

    def set_value(self, value: NumberT) -> None:
        """设置值。"""
        self.get_qspin_box().setValue(value)
