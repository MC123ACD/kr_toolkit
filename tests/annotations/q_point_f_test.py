import unittest

from pydantic import BaseModel, ValidationError
from PySide6 import QtCore

from kr_toolkit.annotations import QPointFAnnotation


class Model(BaseModel):
    """测试模型。"""

    point: QPointFAnnotation


class QPointFTest(unittest.TestCase):
    """`QPointF` 注解测试。"""

    def test_validate_from_json(self) -> None:
        """测试从 JSON 字典验证浮点点。"""
        model = Model.model_validate({"point": {"x": 1.5, "y": 2.5}})

        self.assertEqual(model.point, QtCore.QPointF(1.5, 2.5))

    def test_validate_python_instance(self) -> None:
        """测试从 Python 实例验证浮点点。"""
        point = QtCore.QPointF(1.5, 2.5)

        model = Model(point=point)

        self.assertIs(model.point, point)

    def test_serialize(self) -> None:
        """测试序列化浮点点。"""
        model = Model(point=QtCore.QPointF(1.5, 2.5))

        self.assertEqual(model.model_dump(), {"point": {"x": 1.5, "y": 2.5}})
        self.assertEqual(model.model_dump_json(), '{"point":{"x":1.5,"y":2.5}}')

    def test_int_input_converted_to_float(self) -> None:
        """测试整数输入被转换为浮点数。"""
        model = Model.model_validate({"point": {"x": 1, "y": 2}})

        self.assertIsInstance(model.point.x(), float)
        self.assertIsInstance(model.point.y(), float)

    def test_reject_missing_key(self) -> None:
        """测试拒绝缺少键的输入。"""
        with self.assertRaises(ValidationError):
            Model.model_validate({"point": {"x": 1.5}})

    def test_reject_wrong_type(self) -> None:
        """测试拒绝类型错误的输入。"""
        with self.assertRaises(ValidationError):
            Model.model_validate({"point": {"x": 1.5, "y": "a"}})


if __name__ == "__main__":
    unittest.main()
