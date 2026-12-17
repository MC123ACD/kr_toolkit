from typing import Annotated, ClassVar

from pydantic_core import core_schema
from PySide6 import QtCore

from .base_annotation import BaseAnnotation


class _QSizeAnnotation(BaseAnnotation[QtCore.QSize]):
    """`QSize` 注解。"""

    Q_TYPE: ClassVar = QtCore.QSize
    SCHEMA: ClassVar = core_schema.typed_dict_schema(
        {
            "width": core_schema.typed_dict_field(core_schema.int_schema()),
            "height": core_schema.typed_dict_field(core_schema.int_schema()),
        }
    )

    @classmethod
    def serialize(cls, size: QtCore.QSize) -> dict[str, int]:
        """将 `QtCore.QSize` 转换为字典。"""
        return {"width": size.width(), "height": size.height()}


QSizeAnnotation = Annotated[QtCore.QSize, _QSizeAnnotation]
