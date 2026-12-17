from typing import Annotated, Any, ClassVar

from pydantic_core import core_schema
from PySide6 import QtCore

from .base_annotation import BaseAnnotation


class _QTimeAnnotation(BaseAnnotation[QtCore.QTime]):
    """`QTime` 注解。"""

    Q_TYPE: ClassVar = QtCore.QTime
    SCHEMA: ClassVar = core_schema.str_schema()

    @classmethod
    def validate(cls, value: Any) -> QtCore.QTime:
        """验证值是否符合注解类型并返回转换后的注解类型。"""
        if isinstance(value, str):
            time = QtCore.QTime.fromString(value, QtCore.Qt.DateFormat.ISODateWithMs)
            if not time.isValid():
                raise ValueError(f"无效的时间字符串：{value!r}")

            return time

        return super().validate(value)

    @classmethod
    def serialize(cls, time: QtCore.QTime) -> str:
        """将 `QtCore.QTime` 转换为 `HH:mm:ss.zzz` 格式字符串。"""
        return time.toString(QtCore.Qt.DateFormat.ISODateWithMs)


QTimeAnnotation = Annotated[QtCore.QTime, _QTimeAnnotation]
