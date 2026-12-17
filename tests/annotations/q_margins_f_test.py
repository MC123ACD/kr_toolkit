import unittest

from pydantic import BaseModel, ValidationError
from PySide6 import QtCore

from kr_toolkit.annotations import QMarginsFAnnotation


class Model(BaseModel):
    """测试模型。"""

    margins: QMarginsFAnnotation


class QMarginsFTest(unittest.TestCase):
    """`QMarginsF` 注解测试。"""

    def test_validate_from_json(self) -> None:
        """测试从 JSON 字典验证浮点边距。"""
        model = Model.model_validate(
            {"margins": {"left": 0.5, "top": 1.5, "right": 2.5, "bottom": 3.5}}
        )

        self.assertEqual(model.margins, QtCore.QMarginsF(0.5, 1.5, 2.5, 3.5))

    def test_validate_python_instance(self) -> None:
        """测试从 Python 实例验证浮点边距。"""
        margins = QtCore.QMarginsF(0.5, 1.5, 2.5, 3.5)

        model = Model(margins=margins)

        self.assertIs(model.margins, margins)

    def test_serialize(self) -> None:
        """测试序列化浮点边距。"""
        model = Model(margins=QtCore.QMarginsF(0.5, 1.5, 2.5, 3.5))

        self.assertEqual(
            model.model_dump(),
            {"margins": {"left": 0.5, "top": 1.5, "right": 2.5, "bottom": 3.5}},
        )
        self.assertEqual(
            model.model_dump_json(),
            '{"margins":{"left":0.5,"top":1.5,"right":2.5,"bottom":3.5}}',
        )

    def test_int_input_converted_to_float(self) -> None:
        """测试整数输入被转换为浮点数。"""
        model = Model.model_validate(
            {"margins": {"left": 1, "top": 2, "right": 3, "bottom": 4}}
        )

        self.assertIsInstance(model.margins.left(), float)
        self.assertIsInstance(model.margins.bottom(), float)

    def test_reject_missing_key(self) -> None:
        """测试拒绝缺少键的输入。"""
        with self.assertRaises(ValidationError):
            Model.model_validate(
                {"margins": {"left": 0.5, "top": 1.5, "right": 2.5}}
            )

    def test_reject_wrong_type(self) -> None:
        """测试拒绝类型错误的输入。"""
        with self.assertRaises(ValidationError):
            Model.model_validate(
                {
                    "margins": {
                        "left": 0.5,
                        "top": 1.5,
                        "right": 2.5,
                        "bottom": "a",
                    }
                }
            )


if __name__ == "__main__":
    unittest.main()
