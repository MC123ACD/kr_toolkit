from typing import Annotated, ClassVar

from pydantic_core import core_schema
from PySide6 import QtCore

from .base_annotation import BaseAnnotation


class _QSizeFAnnotation(BaseAnnotation[QtCore.QSizeF]):
    """`QSizeF` 注解。"""

    Q_TYPE: ClassVar = QtCore.QSizeF
    SCHEMA: ClassVar = core_schema.typed_dict_schema(
        {
            "width": core_schema.typed_dict_field(core_schema.float_schema()),
            "height": core_schema.typed_dict_field(core_schema.float_schema()),
        }
    )

    @classmethod
    def serialize(cls, size: QtCore.QSizeF) -> dict[str, float]:
        """将 `QtCore.QSizeF` 转换为字典。"""
        return {"width": size.width(), "height": size.height()}


QSizeFAnnotation = Annotated[QtCore.QSizeF, _QSizeFAnnotation]
