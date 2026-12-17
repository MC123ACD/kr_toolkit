import unittest

from pydantic import BaseModel, ValidationError
from PySide6 import QtGui

from kr_toolkit.annotations import QKeySequenceAnnotation


class Model(BaseModel):
    """测试模型。"""

    shortcut: QKeySequenceAnnotation


class QKeySequenceTest(unittest.TestCase):
    """`QKeySequence` 注解测试。"""

    def test_validate_from_string(self) -> None:
        """测试从字符串验证快捷键。"""
        model = Model.model_validate({"shortcut": "Ctrl+C"})

        self.assertEqual(model.shortcut.toString(), "Ctrl+C")

    def test_validate_python_instance(self) -> None:
        """测试从 Python 实例验证快捷键。"""
        shortcut = QtGui.QKeySequence("Ctrl+Shift+Z")

        model = Model(shortcut=shortcut)

        self.assertIs(model.shortcut, shortcut)

    def test_serialize(self) -> None:
        """测试序列化快捷键。"""
        model = Model(shortcut=QtGui.QKeySequence("Ctrl+C"))

        self.assertEqual(model.model_dump_json(), '{"shortcut":"Ctrl+C"}')

    def test_round_trip(self) -> None:
        """测试往返序列化和反序列化。"""
        model = Model.model_validate({"shortcut": "Alt+F4"})

        self.assertEqual(
            Model.model_validate_json(model.model_dump_json()).shortcut,
            model.shortcut,
        )

    def test_reject_invalid_type(self) -> None:
        """测试拒绝无效类型。"""
        with self.assertRaises(ValidationError):
            Model.model_validate({"shortcut": 123})


if __name__ == "__main__":
    unittest.main()
