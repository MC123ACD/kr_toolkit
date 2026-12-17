from typing import ClassVar

from PySide6 import QtCore, QtWidgets

from kr_toolkit.constants.common_constants import INT_MAX

from .spin_box import SpinBox
from .spin_box_f import SpinBoxF


class BaseMultiSpinBox[NumberT: int | float, ValueT, SpinBoxT: SpinBox | SpinBoxF](
    QtWidgets.QWidget
):
    """
    多旋钮基类。

    Node:
        - `Pyside6` 不支持泛型信号参数，只能通过子类手动实现 `value_changed` 信号。
    """

    value_changed: QtCore.Signal
    """值改变信号。"""

    SPIN_BOX_CLASS: ClassVar[SpinBoxT] = SpinBox
    """旋钮类。"""
    DEFAULT_VALUE: ClassVar[ValueT]
    """默认值。"""

    _spin_boxes: list[SpinBoxT]
    """所有旋钮。"""
    _suffix: str
    """后缀。"""
    _single_step: NumberT
    """单步长。"""
    _maximum: NumberT
    """最大值。"""
    _minimum: NumberT
    """最小值。"""
    _value: ValueT
    """当前值。"""

    _main_layout: QtWidgets.QHBoxLayout
    """主布局。"""
    _spin_box_layout: QtWidgets.QVBoxLayout
    """旋钮布局。"""
    _text_label: QtWidgets.QLabel
    """文本标签。"""

    def __init__(
        self,
        parent: QtWidgets.QWidget | None = None,
        text: str = "",
        suffix: str = "",
        single_step: NumberT = 1,
        minimum: NumberT = 0,
        maximum: NumberT = INT_MAX,
        value: ValueT = None,
    ) -> None:
        super().__init__(parent)

        self._value = value or self.DEFAULT_VALUE
        self._spin_boxes = []

        self._main_layout = QtWidgets.QHBoxLayout(self)
        self._main_layout.setContentsMargins(0, 0, 0, 0)

        self._text_label = QtWidgets.QLabel()
        self.set_text(text)
        self._main_layout.addWidget(self._text_label)

        self._main_layout.addStretch()

        spin_box_section = QtWidgets.QWidget()
        self._spin_box_layout = QtWidgets.QVBoxLayout(spin_box_section)
        self._spin_box_layout.setContentsMargins(0, 0, 0, 0)
        self._spin_box_layout.setSpacing(0)

        self.on_init_spin_boxes()

        self._main_layout.addWidget(spin_box_section)

        self.set_suffix(suffix)
        self.set_single_step(single_step)
        self.set_maximum(maximum)
        self.set_minimum(minimum)
        self.set_value(self._value)

    def on_init_spin_boxes(self) -> None:
        """初始化旋钮时调用的回调方法。"""
        ...

    def on_set_value(self, value: ValueT) -> None:
        """设置当前值时调用的回调方法。"""
        ...

    def get_spin_boxes(self) -> list[SpinBoxT]:
        """获取所有旋钮。"""
        return self._spin_boxes

    def register_spin_box(self, spin_box: SpinBoxT) -> None:
        """注册旋钮到视图中。"""
        spin_box.value_changed.connect(self._on_spin_box_value_changed)
        self._spin_boxes.append(spin_box)
        self._spin_box_layout.addWidget(spin_box)

    def get_text(self) -> str:
        """获取文本。"""
        return self._text_label.text()

    def set_text(self, text: str) -> None:
        """设置文本。"""
        self._text_label.setText(text)
        self._text_label.setVisible(text != "")

    def get_suffix(self) -> str:
        """获取后缀。"""
        return self._suffix

    def set_suffix(self, suffix: str) -> None:
        """设置后缀。"""
        self._suffix = suffix
        for spin_box in self.get_spin_boxes():
            spin_box.set_suffix(suffix)

    def get_single_step(self) -> NumberT:
        """获取单步长。"""
        return self._single_step

    def set_single_step(self, single_step: NumberT) -> None:
        """设置单步长。"""
        self._single_step = single_step
        for spin_box in self.get_spin_boxes():
            spin_box.set_single_step(single_step)

    def get_minimum(self) -> NumberT:
        """获取最小值。"""
        return self._minimum

    def set_minimum(self, minimum: NumberT) -> None:
        """设置最小值。"""
        self._minimum = minimum
        for spin_box in self.get_spin_boxes():
            spin_box.set_minimum(minimum)

    def get_maximum(self) -> NumberT:
        """获取最大值。"""
        return self._maximum

    def set_maximum(self, maximum: NumberT) -> None:
        """设置最大值。"""
        self._maximum = maximum
        for spin_box in self.get_spin_boxes():
            spin_box.set_maximum(maximum)

    def set_range(self, minimum: NumberT, maximum: NumberT) -> None:
        """设置范围。"""
        self.set_minimum(minimum)
        self.set_maximum(maximum)

    def set_range_from_tuple(self, range: tuple[NumberT, NumberT]) -> None:
        """根据元组设置范围。"""
        self.set_range(*range)

    def get_value(self) -> ValueT:
        """获取当前值。"""
        return self._value

    def set_value(self, value: ValueT) -> None:
        """设置当前值。"""
        self._value = value
        self.on_set_value(value)
        self.emit_value_changed()

    def emit_value_changed(self) -> None:
        """触发 `value_changed` 信号。"""
        self.value_changed.emit(self.get_value())

    def _on_spin_box_value_changed(self, _value: NumberT) -> None:
        """旋钮值改变时调用的回调方法。"""
        self.emit_value_changed()
