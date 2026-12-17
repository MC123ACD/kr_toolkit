from PySide6 import QtCore, QtGui, QtWidgets


class GridQGraphicsItem(QtWidgets.QGraphicsRectItem):
    """网格项。"""

    _size: int = 16
    """大小。"""

    _color = QtGui.QColor("#000000")
    """颜色。"""
    _width: int = 1
    """宽度。"""
    _pen: QtGui.QPen

    def __init__(self, parent: QtWidgets.QWidget | None = None) -> None:
        super().__init__(parent)
        self._pen = QtGui.QPen(self._color, self._width)

    def get_size(self) -> int:
        """获取大小。"""
        return self._size

    def set_size(self, size: int) -> None:
        """设置大小。"""
        self._size = size

    size = QtCore.Property(int, get_size, set_size)

    def get_width(self) -> int:
        """获取宽度。"""
        return self._width

    def set_width(self, width: int) -> None:
        """设置宽度。"""
        self._width = width
        pen = QtGui.QPen(self._color)
        pen.setWidth(self._width)
        self.setPen(pen)

    width = QtCore.Property(int, get_width, set_width)

    def get_color(self) -> QtGui.QColor:
        """获取颜色。"""
        return self._color

    def set_color(self, color: QtGui.QColor) -> None:
        """设置颜色。"""
        self._color = color

    color = QtCore.Property(QtGui.QColor, get_color, set_color)

    def paint(
        self,
        painter: QtGui.QPainter,
        option: QtWidgets.QStyleOptionGraphicsItem,
        widget: QtWidgets.QWidget | None = None,
    ) -> None:
        show_rect = self.rect()

        lines: list[QtCore.QLine] = []

        min_x = int(show_rect.left())
        min_y = int(show_rect.top())
        max_x = int(show_rect.right())
        max_y = int(show_rect.bottom())
        for x in range(min_x, max_x + 1, self._size):
            lines.append(QtCore.QLine(x, min_y, x, max_y))

        for y in range(min_y, max_y + 1, self._size):
            lines.append(QtCore.QLine(min_x, y, max_x, y))

        painter.setPen(self._pen)
        painter.drawLines(lines)
