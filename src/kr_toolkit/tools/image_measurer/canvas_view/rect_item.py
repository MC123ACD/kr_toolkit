from PySide6 import QtCore, QtGui, QtWidgets


class RectQGraphicsItem(QtWidgets.QGraphicsRectItem):
    """矩形项。"""

    _border_color = QtGui.QColor(0, 148, 255, 255)
    """矩形边框颜色。"""
    _border_width: int = 1
    """矩形边框宽度。"""
    _border_pen: QtGui.QPen
    """边框的笔刷。"""

    _fill_color = QtGui.QColor(0, 148, 255, 100)
    """矩形填充颜色。"""
    _fill_brush: QtGui.QBrush
    """填充的刷。"""

    def __init__(self, parent: QtWidgets.QGraphicsItem | None = None) -> None:
        super().__init__(parent)

        self._border_pen = QtGui.QPen(self._border_color, self._border_width)
        self.setPen(self._border_pen)

        self._fill_brush = QtGui.QBrush(self._fill_color)
        self.setBrush(self._fill_brush)

    def get_border_color(self) -> QtGui.QColor:
        """获取边框颜色。"""
        return self._border_color

    def set_border_color(self, color: QtGui.QColor) -> None:
        """设置边框颜色。"""
        self._border_color = color
        self._border_pen.setColor(self._border_color)

    BorderColor = QtCore.Property(QtGui.QColor, get_border_color, set_border_color)

    def get_border_width(self) -> int:
        """获取边框宽度。"""
        return self._border_width

    def set_border_width(self, width: int) -> None:
        """设置边框宽度。"""
        self._border_width = width
        self._border_pen.setWidth(self._border_width)

    BorderWidth = QtCore.Property(int, get_border_width, set_border_width)

    def get_fill_color(self) -> QtGui.QColor:
        """获取填充颜色。"""
        return self._fill_color

    def set_fill_color(self, color: QtGui.QColor) -> None:
        """设置填充颜色。"""
        self._fill_color = color
        self._fill_brush.setColor(self._fill_color)

    FillColor = QtCore.Property(QtGui.QColor, get_fill_color, set_fill_color)
