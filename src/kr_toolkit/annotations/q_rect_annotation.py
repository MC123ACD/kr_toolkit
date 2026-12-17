from typing import Annotated, ClassVar

from pydantic_core import core_schema
from PySide6 import QtCore

from .base_annotation import BaseAnnotation


class _QRectAnnotation(BaseAnnotation[QtCore.QRect]):
    """`QRect` 注解。"""

    Q_TYPE: ClassVar = QtCore.QRect
    SCHEMA: ClassVar = core_schema.typed_dict_schema(
        {
            "x": core_schema.typed_dict_field(core_schema.int_schema()),
            "y": core_schema.typed_dict_field(core_schema.int_schema()),
            "width": core_schema.typed_dict_field(core_schema.int_schema()),
            "height": core_schema.typed_dict_field(core_schema.int_schema()),
        }
    )

    @classmethod
    def serialize(cls, rect: QtCore.QRect) -> dict[str, int]:
        """将 `QtCore.QRect` 转换为字典。"""
        return {
            "x": rect.x(),
            "y": rect.y(),
            "width": rect.width(),
            "height": rect.height(),
        }


QRectAnnotation = Annotated[QtCore.QRect, _QRectAnnotation]
