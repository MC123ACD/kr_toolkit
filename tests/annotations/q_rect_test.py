import unittest

from pydantic import BaseModel, ValidationError
from PySide6 import QtCore

from kr_toolkit.annotations import QRectAnnotation


class Model(BaseModel):
    """测试模型。"""

    rect: QRectAnnotation


class QRectTest(unittest.TestCase):
    """`QRect` 注解测试。"""

    def test_validate_from_json(self) -> None:
        """测试从 JSON 字典验证矩形。"""
        model = Model.model_validate(
            {"rect": {"x": 5, "y": 6, "width": 7, "height": 8}}
        )

        self.assertEqual(model.rect, QtCore.QRect(5, 6, 7, 8))

    def test_validate_python_instance(self) -> None:
        """测试从 Python 实例验证矩形。"""
        rect = QtCore.QRect(5, 6, 7, 8)

        model = Model(rect=rect)

        self.assertIs(model.rect, rect)

    def test_serialize(self) -> None:
        """测试序列化矩形。"""
        model = Model(rect=QtCore.QRect(5, 6, 7, 8))

        self.assertEqual(
            model.model_dump(),
            {"rect": {"x": 5, "y": 6, "width": 7, "height": 8}},
        )
        self.assertEqual(
            model.model_dump_json(),
            '{"rect":{"x":5,"y":6,"width":7,"height":8}}',
        )

    def test_round_trip(self) -> None:
        """测试往返序列化和反序列化。"""
        model = Model(rect=QtCore.QRect(5, 6, 7, 8))
        dumped = model.model_dump()["rect"]

        self.assertEqual(
            Model.model_validate({"rect": dumped}).rect,
            QtCore.QRect(5, 6, 7, 8),
        )

    def test_reject_missing_key(self) -> None:
        """测试拒绝缺少键的输入。"""
        with self.assertRaises(ValidationError):
            Model.model_validate(
                {"rect": {"x": 5, "y": 6, "width": 7}}
            )

    def test_reject_wrong_type(self) -> None:
        """测试拒绝类型错误的输入。"""
        with self.assertRaises(ValidationError):
            Model.model_validate(
                {"rect": {"x": 5, "y": 6, "width": 7, "height": "a"}}
            )


if __name__ == "__main__":
    unittest.main()
