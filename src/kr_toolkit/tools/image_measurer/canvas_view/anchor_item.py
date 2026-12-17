from PySide6 import QtCore, QtGui, QtWidgets


class AnchorQGraphicsItem(QtWidgets.QGraphicsItem):
    """锚点项。"""

    _radius: int = 10
    """半径。"""

    _color = QtGui.QColor("#ff0000")
    """颜色。"""
    _width: int = 1
    """宽度。"""
    _pen: QtGui.QPen
    """笔刷。"""

    def __init__(self) -> None:
        super().__init__()
        self._pen = QtGui.QPen(self._color, self._width)

    def get_radius(self) -> int:
        """获取半径。"""
        return self._radius

    def set_radius(self, radius: int) -> None:
        """设置半径。"""
        self._radius = radius

    radius = QtCore.Property(int, get_radius, set_radius)

    def get_color(self) -> QtGui.QColor:
        """获取颜色。"""
        return self._color

    def set_color(self, color: QtGui.QColor) -> None:
        """设置颜色。"""
        self._color = color
        self._pen.setColor(self._color)

    color = QtCore.Property(QtGui.QColor, get_color, set_color)

    def get_width(self) -> int:
        """获取宽度。"""
        return self._width

    def set_width(self, width: int) -> None:
        """设置宽度。"""
        self._width = width
        self._pen.setWidth(self._width)

    width = QtCore.Property(int, get_width, set_width)

    def paint(
        self,
        painter: QtGui.QPainter,
        option: QtWidgets.QStyleOptionGraphicsItem,
        widget: QtWidgets.QWidget | None = None,
    ) -> None:
        painter.setPen(self._pen)

        radius: int = self._radius
        x: int = self.x()
        y: int = self.y()

        painter.drawLine(x - radius, y, x + radius, y)
        painter.drawLine(x, y - radius, y, y + radius)
        painter.drawEllipse(x, y, radius, radius)

    def boundingRect(self) -> QtCore.QRectF:
        """获取边界框。"""
        return QtCore.QRectF(
            -self._radius, -self._radius, self._radius * 2, self._radius * 2
        )
