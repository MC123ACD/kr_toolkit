from typing import Annotated, ClassVar

from pydantic_core import core_schema
from PySide6 import QtGui

from .base_annotation import BaseAnnotation


class _QKeySequenceAnnotation(BaseAnnotation[QtGui.QKeySequence]):
    """`QKeySequence` 注解。"""

    Q_TYPE: ClassVar = QtGui.QKeySequence
    SCHEMA: ClassVar = core_schema.str_schema()

    @classmethod
    def serialize(cls, sequence: QtGui.QKeySequence) -> str:
        """将 `QtGui.QKeySequence` 转换为字符串。"""
        return sequence.toString()


QKeySequenceAnnotation = Annotated[QtGui.QKeySequence, _QKeySequenceAnnotation]
