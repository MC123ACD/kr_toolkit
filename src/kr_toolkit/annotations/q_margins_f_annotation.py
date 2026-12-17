from typing import Annotated, ClassVar

from pydantic_core import core_schema
from PySide6 import QtCore

from .base_annotation import BaseAnnotation


class _QMarginsFAnnotation(BaseAnnotation[QtCore.QMarginsF]):
    """`QMarginsF` 注解。"""

    Q_TYPE: ClassVar = QtCore.QMarginsF
    SCHEMA: ClassVar = core_schema.typed_dict_schema(
        {
            "left": core_schema.typed_dict_field(core_schema.float_schema()),
            "top": core_schema.typed_dict_field(core_schema.float_schema()),
            "right": core_schema.typed_dict_field(core_schema.float_schema()),
            "bottom": core_schema.typed_dict_field(core_schema.float_schema()),
        }
    )

    @classmethod
    def serialize(cls, margins: QtCore.QMarginsF) -> dict[str, float]:
        """将 `QtCore.QMarginsF` 转换为字典。"""
        return {
            "left": margins.left(),
            "top": margins.top(),
            "right": margins.right(),
            "bottom": margins.bottom(),
        }


QMarginsFAnnotation = Annotated[QtCore.QMarginsF, _QMarginsFAnnotation]
