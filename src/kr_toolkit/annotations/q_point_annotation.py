from typing import Annotated, ClassVar

from pydantic_core import core_schema
from PySide6 import QtCore

from .base_annotation import BaseAnnotation


class _QPointAnnotation(BaseAnnotation[QtCore.QPoint]):
    """`QPoint` 注解。"""

    Q_TYPE: ClassVar = QtCore.QPoint
    SCHEMA: ClassVar = core_schema.typed_dict_schema(
        {
            "x": core_schema.typed_dict_field(core_schema.int_schema()),
            "y": core_schema.typed_dict_field(core_schema.int_schema()),
        }
    )

    @classmethod
    def serialize(cls, point: QtCore.QPoint) -> dict[str, int]:
        """将 `QtCore.QPoint` 转换为字典。"""
        return {"x": point.x(), "y": point.y()}


QPointAnnotation = Annotated[QtCore.QPoint, _QPointAnnotation]
