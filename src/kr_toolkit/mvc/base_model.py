from typing import ClassVar

from PySide6 import QtCore

from kr_toolkit.packages.base_config import BaseConfig
from kr_toolkit.utils.class_utils import check_undefined_class_attr


class BaseModel[ConfigT: BaseConfig](QtCore.QObject):
    """模型基类。"""

    changed = QtCore.Signal()
    """模型改变信号。"""

    CONFIG_CLASS: ClassVar[ConfigT]
    """配置类。子类必须定义。"""

    _config: ConfigT
    """配置。"""

    def __init__(self) -> None:
        super().__init__()
        self._config = self.CONFIG_CLASS.load()

    def __init_subclass__(cls, **kwargs) -> None:
        super().__init_subclass__(**kwargs)
        check_undefined_class_attr(cls, "CONFIG_CLASS")

    def get_config(self) -> ConfigT:
        """获取配置。"""
        return self._config

    def emit_changed(self) -> None:
        """发送模型改变信号。"""
        self.changed.emit()
