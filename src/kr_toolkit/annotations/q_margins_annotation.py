from typing import Annotated, ClassVar

from pydantic_core import core_schema
from PySide6 import QtCore

from .base_annotation import BaseAnnotation


class _QMarginsAnnotation(BaseAnnotation[QtCore.QMargins]):
    """`QMargins` 注解。"""

    Q_TYPE: ClassVar = QtCore.QMargins
    SCHEMA: ClassVar = core_schema.typed_dict_schema(
        {
            "left": core_schema.typed_dict_field(core_schema.int_schema()),
            "top": core_schema.typed_dict_field(core_schema.int_schema()),
            "right": core_schema.typed_dict_field(core_schema.int_schema()),
            "bottom": core_schema.typed_dict_field(core_schema.int_schema()),
        }
    )

    @classmethod
    def serialize(cls, margins: QtCore.QMargins) -> dict[str, int]:
        """将 `QtCore.QMargins` 转换为字典。"""
        return {
            "left": margins.left(),
            "top": margins.top(),
            "right": margins.right(),
            "bottom": margins.bottom(),
        }


QMarginsAnnotation = Annotated[QtCore.QMargins, _QMarginsAnnotation]
