import unittest

from pydantic import BaseModel, ValidationError
from PySide6 import QtCore

from kr_toolkit.annotations import QPointAnnotation


class Model(BaseModel):
    """测试模型。"""

    point: QPointAnnotation


class QPointTest(unittest.TestCase):
    """`QPoint` 注解测试。"""

    def test_validate_from_json(self) -> None:
        """测试从 JSON 字典验证点。"""
        model = Model.model_validate({"point": {"x": 1, "y": 2}})

        self.assertEqual(model.point, QtCore.QPoint(1, 2))

    def test_validate_python_instance(self) -> None:
        """测试从 Python 实例验证点。"""
        point = QtCore.QPoint(1, 2)

        model = Model(point=point)

        self.assertIs(model.point, point)

    def test_serialize(self) -> None:
        """测试序列化点。"""
        model = Model(point=QtCore.QPoint(1, 2))

        self.assertEqual(model.model_dump(), {"point": {"x": 1, "y": 2}})
        self.assertEqual(model.model_dump_json(), '{"point":{"x":1,"y":2}}')

    def test_round_trip(self) -> None:
        """测试往返序列化和反序列化。"""
        model = Model(point=QtCore.QPoint(1, 2))
        dumped = model.model_dump()["point"]

        self.assertEqual(
            Model.model_validate({"point": dumped}).point,
            QtCore.QPoint(1, 2),
        )

    def test_reject_missing_key(self) -> None:
        """测试拒绝缺少键的输入。"""
        with self.assertRaises(ValidationError):
            Model.model_validate({"point": {"x": 1}})

    def test_reject_wrong_type(self) -> None:
        """测试拒绝类型错误的输入。"""
        with self.assertRaises(ValidationError):
            Model.model_validate({"point": {"x": 1, "y": "a"}})


if __name__ == "__main__":
    unittest.main()
