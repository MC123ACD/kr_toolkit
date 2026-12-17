from typing import Annotated, ClassVar

from pydantic_core import core_schema
from PySide6 import QtCore

from .base_annotation import BaseAnnotation


class _QRectFAnnotation(BaseAnnotation[QtCore.QRectF]):
    """`QRectF` 注解。"""

    Q_TYPE: ClassVar = QtCore.QRectF
    SCHEMA: ClassVar = core_schema.typed_dict_schema(
        {
            "x": core_schema.typed_dict_field(core_schema.float_schema()),
            "y": core_schema.typed_dict_field(core_schema.float_schema()),
            "width": core_schema.typed_dict_field(core_schema.float_schema()),
            "height": core_schema.typed_dict_field(core_schema.float_schema()),
        }
    )

    @classmethod
    def serialize(cls, rect: QtCore.QRectF) -> dict[str, float]:
        """将 `QtCore.QRectF` 转换为字典。"""
        return {
            "x": rect.x(),
            "y": rect.y(),
            "width": rect.width(),
            "height": rect.height(),
        }


QRectFAnnotation = Annotated[QtCore.QRectF, _QRectFAnnotation]
