import unittest

from pydantic import BaseModel, ValidationError
from PySide6 import QtCore

from kr_toolkit.annotations import QSizeFAnnotation


class Model(BaseModel):
    """测试模型。"""

    size: QSizeFAnnotation


class QSizeFTest(unittest.TestCase):
    """`QSizeF` 注解测试。"""

    def test_validate_from_json(self) -> None:
        """测试从 JSON 字典验证浮点尺寸。"""
        model = Model.model_validate({"size": {"width": 3.25, "height": 4.5}})

        self.assertEqual(model.size, QtCore.QSizeF(3.25, 4.5))

    def test_validate_python_instance(self) -> None:
        """测试从 Python 实例验证浮点尺寸。"""
        size = QtCore.QSizeF(3.25, 4.5)

        model = Model(size=size)

        self.assertIs(model.size, size)

    def test_serialize(self) -> None:
        """测试序列化浮点尺寸。"""
        model = Model(size=QtCore.QSizeF(3.25, 4.5))

        self.assertEqual(
            model.model_dump(), {"size": {"width": 3.25, "height": 4.5}}
        )
        self.assertEqual(
            model.model_dump_json(), '{"size":{"width":3.25,"height":4.5}}'
        )

    def test_int_input_converted_to_float(self) -> None:
        """测试整数输入被转换为浮点数。"""
        model = Model.model_validate({"size": {"width": 3, "height": 4}})

        self.assertIsInstance(model.size.width(), float)
        self.assertIsInstance(model.size.height(), float)

    def test_reject_missing_key(self) -> None:
        """测试拒绝缺少键的输入。"""
        with self.assertRaises(ValidationError):
            Model.model_validate({"size": {"width": 3.25}})

    def test_reject_wrong_type(self) -> None:
        """测试拒绝类型错误的输入。"""
        with self.assertRaises(ValidationError):
            Model.model_validate({"size": {"width": 3.25, "height": "a"}})


if __name__ == "__main__":
    unittest.main()
