import unittest

from pydantic import BaseModel, ValidationError
from PySide6 import QtCore

from kr_toolkit.annotations import QTimeAnnotation


class Model(BaseModel):
    """测试模型。"""

    time: QTimeAnnotation


class QTimeTest(unittest.TestCase):
    """`QTime` 注解测试。"""

    def test_validate_from_json(self) -> None:
        """测试从 JSON 字符串验证时间。"""
        model = Model.model_validate({"time": "14:30:15.123"})

        self.assertEqual(model.time, QtCore.QTime(14, 30, 15, 123))

    def test_validate_python_instance(self) -> None:
        """测试从 Python 实例验证时间。"""
        time = QtCore.QTime(14, 30, 15, 123)

        model = Model(time=time)

        self.assertIs(model.time, time)

    def test_serialize(self) -> None:
        """测试序列化时间。"""
        model = Model(time=QtCore.QTime(14, 30, 15, 123))

        self.assertEqual(model.model_dump(), {"time": "14:30:15.123"})
        self.assertEqual(model.model_dump_json(), '{"time":"14:30:15.123"}')

    def test_round_trip(self) -> None:
        """测试往返序列化和反序列化。"""
        model = Model(time=QtCore.QTime(14, 30, 15, 123))
        dumped = model.model_dump()["time"]

        self.assertEqual(
            Model.model_validate({"time": dumped}).time,
            QtCore.QTime(14, 30, 15, 123),
        )

    def test_reject_invalid_time(self) -> None:
        """测试拒绝无效的时间字符串。"""
        with self.assertRaises(ValidationError):
            Model.model_validate({"time": "25:00:00"})

    def test_reject_invalid_type(self) -> None:
        """测试拒绝无效类型。"""
        with self.assertRaises(ValidationError):
            Model.model_validate({"time": 123})


if __name__ == "__main__":
    unittest.main()
