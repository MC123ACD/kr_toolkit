from typing import Annotated, ClassVar

from pydantic_core import core_schema
from PySide6 import QtGui

from .base_annotation import BaseAnnotation


class _QColorAnnotation(BaseAnnotation[QtGui.QColor]):
    """`QColor` 注解。"""

    Q_TYPE: ClassVar = QtGui.QColor
    SCHEMA: ClassVar = core_schema.str_schema()

    @classmethod
    def serialize(cls, color: QtGui.QColor) -> str:
        """将 `QtGui.QColor` 转换为 `#AARRGGBB` 格式字符串。"""
        return color.name(QtGui.QColor.NameFormat.HexArgb)


QColorAnnotation = Annotated[QtGui.QColor, _QColorAnnotation]
