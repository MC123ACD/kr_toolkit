import unittest

from pydantic import BaseModel, ValidationError
from PySide6.QtGui import QColor

from kr_toolkit.annotations import QColorAnnotation


class Model(BaseModel):
    """测试模型。"""

    color: QColorAnnotation


class QColorTest(unittest.TestCase):
    """`QColor` 注解测试。"""

    def test_validate_from_hex(self) -> None:
        """测试从十六进制字符串验证颜色。"""
        model = Model.model_validate({"color": "#80ff0000"})

        self.assertEqual(model.color, QColor(255, 0, 0, 128))

    def test_validate_python_instance(self) -> None:
        """测试从 Python 实例验证颜色。"""
        color = QColor(0, 128, 255)

        model = Model(color=color)

        self.assertIs(model.color, color)

    def test_serialize_with_alpha(self) -> None:
        """测试序列化包含 alpha 通道的颜色。"""
        model = Model(color=QColor(255, 0, 0, 128))

        self.assertEqual(model.model_dump()["color"], "#80ff0000")

    def test_round_trip(self) -> None:
        """测试往返序列化和反序列化。"""
        model = Model(color=QColor(255, 0, 0, 128))
        dumped = model.model_dump()["color"]

        self.assertEqual(
            Model.model_validate({"color": dumped}).color,
            QColor(255, 0, 0, 128),
        )

    def test_reject_invalid_type(self) -> None:
        """测试拒绝无效类型。"""
        with self.assertRaises(ValidationError):
            Model.model_validate({"color": 123})


if __name__ == "__main__":
    unittest.main()
