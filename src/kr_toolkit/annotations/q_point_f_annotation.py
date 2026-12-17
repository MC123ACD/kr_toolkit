from typing import Annotated, ClassVar

from pydantic_core import core_schema
from PySide6 import QtCore

from .base_annotation import BaseAnnotation


class _QPointFAnnotation(BaseAnnotation[QtCore.QPointF]):
    """`QPointF` 注解。"""

    Q_TYPE: ClassVar = QtCore.QPointF
    SCHEMA: ClassVar = core_schema.typed_dict_schema(
        {
            "x": core_schema.typed_dict_field(core_schema.float_schema()),
            "y": core_schema.typed_dict_field(core_schema.float_schema()),
        }
    )

    @classmethod
    def serialize(cls, point: QtCore.QPointF) -> dict[str, float]:
        """将 `QtCore.QPointF` 转换为字典。"""
        return {"x": point.x(), "y": point.y()}


QPointFAnnotation = Annotated[QtCore.QPointF, _QPointFAnnotation]
