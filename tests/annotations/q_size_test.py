import unittest

from pydantic import BaseModel, ValidationError
from PySide6 import QtCore

from kr_toolkit.annotations import QSizeAnnotation


class Model(BaseModel):
    """测试模型。"""

    size: QSizeAnnotation


class QSizeTest(unittest.TestCase):
    """`QSize` 注解测试。"""

    def test_validate_from_json(self) -> None:
        """测试从 JSON 字典验证尺寸。"""
        model = Model.model_validate({"size": {"width": 3, "height": 4}})

        self.assertEqual(model.size, QtCore.QSize(3, 4))

    def test_validate_python_instance(self) -> None:
        """测试从 Python 实例验证尺寸。"""
        size = QtCore.QSize(3, 4)

        model = Model(size=size)

        self.assertIs(model.size, size)

    def test_serialize(self) -> None:
        """测试序列化尺寸。"""
        model = Model(size=QtCore.QSize(3, 4))

        self.assertEqual(model.model_dump(), {"size": {"width": 3, "height": 4}})
        self.assertEqual(
            model.model_dump_json(), '{"size":{"width":3,"height":4}}'
        )

    def test_round_trip(self) -> None:
        """测试往返序列化和反序列化。"""
        model = Model(size=QtCore.QSize(3, 4))
        dumped = model.model_dump()["size"]

        self.assertEqual(
            Model.model_validate({"size": dumped}).size,
            QtCore.QSize(3, 4),
        )

    def test_reject_missing_key(self) -> None:
        """测试拒绝缺少键的输入。"""
        with self.assertRaises(ValidationError):
            Model.model_validate({"size": {"width": 3}})

    def test_reject_wrong_type(self) -> None:
        """测试拒绝类型错误的输入。"""
        with self.assertRaises(ValidationError):
            Model.model_validate({"size": {"width": 3, "height": "a"}})


if __name__ == "__main__":
    unittest.main()
