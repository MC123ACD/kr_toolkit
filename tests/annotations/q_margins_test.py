import unittest

from pydantic import BaseModel, ValidationError
from PySide6 import QtCore

from kr_toolkit.annotations import QMarginsAnnotation


class Model(BaseModel):
    """测试模型。"""

    margins: QMarginsAnnotation


class QMarginsTest(unittest.TestCase):
    """`QMargins` 注解测试。"""

    def test_validate_from_json(self) -> None:
        """测试从 JSON 字典验证边距。"""
        model = Model.model_validate(
            {"margins": {"left": 1, "top": 2, "right": 3, "bottom": 4}}
        )

        self.assertEqual(model.margins, QtCore.QMargins(1, 2, 3, 4))

    def test_validate_python_instance(self) -> None:
        """测试从 Python 实例验证边距。"""
        margins = QtCore.QMargins(1, 2, 3, 4)

        model = Model(margins=margins)

        self.assertIs(model.margins, margins)

    def test_serialize(self) -> None:
        """测试序列化边距。"""
        model = Model(margins=QtCore.QMargins(1, 2, 3, 4))

        self.assertEqual(
            model.model_dump(),
            {"margins": {"left": 1, "top": 2, "right": 3, "bottom": 4}},
        )
        self.assertEqual(
            model.model_dump_json(),
            '{"margins":{"left":1,"top":2,"right":3,"bottom":4}}',
        )

    def test_round_trip(self) -> None:
        """测试往返序列化和反序列化。"""
        model = Model(margins=QtCore.QMargins(1, 2, 3, 4))
        dumped = model.model_dump()["margins"]

        self.assertEqual(
            Model.model_validate({"margins": dumped}).margins,
            QtCore.QMargins(1, 2, 3, 4),
        )

    def test_reject_missing_key(self) -> None:
        """测试拒绝缺少键的输入。"""
        with self.assertRaises(ValidationError):
            Model.model_validate(
                {"margins": {"left": 1, "top": 2, "right": 3}}
            )

    def test_reject_wrong_type(self) -> None:
        """测试拒绝类型错误的输入。"""
        with self.assertRaises(ValidationError):
            Model.model_validate(
                {"margins": {"left": 1, "top": 2, "right": 3, "bottom": "a"}}
            )


if __name__ == "__main__":
    unittest.main()
