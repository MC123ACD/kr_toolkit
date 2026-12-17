from dataclasses import dataclass
from enum import StrEnum

from PySide6 import QtCore, QtGui, QtWidgets


class MouseTool(StrEnum):
    """
    时间轴鼠标工具。
    """

    SELECT = "select"
    ADD = "add"
    DELETE = "delete"


@dataclass
class TimelineKey:
    """时间轴上的关键帧。"""

    time: int
    """关键帧所在时间。"""
    label: str = ""
    """关键帧标签。"""


class _TimelineCanvas(QtWidgets.QWidget):
    """
    时间轴画布，负责实际的绘制与鼠标交互。
    """

    key_selected = QtCore.Signal(int)
    selection_cleared = QtCore.Signal()
    add_requested = QtCore.Signal(int)
    delete_requested = QtCore.Signal(int)
    key_moved = QtCore.Signal(int, int)

    _MARGIN_LEFT = 12
    _MARGIN_RIGHT = 40
    _RULER_HEIGHT = 26
    _LANE_Y = 58
    _KEY_RADIUS = 7
    _MIN_TICK_PIXELS = 70
    _TICK_STEPS = (1, 2, 5, 10, 20, 30, 50, 100, 200, 500, 1000, 2000, 5000, 10000)

    _keys: list[TimelineKey]
    _selected_index: int | None
    _tool: MouseTool
    _locked_indices: set[int]
    _zoom: float
    _drag_index: int | None
    _press_x: int

    def __init__(self, parent: QtWidgets.QWidget | None = None) -> None:
        super().__init__(parent)
        self._keys = []
        self._selected_index = None
        self._tool = MouseTool.SELECT
        self._locked_indices = set()
        self._zoom = 1.0
        self._drag_index = None
        self._press_x = 0

        self.setMinimumHeight(100)
        self.setMouseTracking(False)

    def resizeEvent(self, event: QtGui.QResizeEvent) -> None:
        self._update_layout()
        super().resizeEvent(event)

    # region 公共方法

    def set_keys(self, keys: list[TimelineKey]) -> None:
        self._keys = keys
        self._update_layout()

    def set_selected_index(self, index: int | None) -> None:
        self._selected_index = index
        self.update()

    def set_tool(self, tool: MouseTool) -> None:
        self._tool = tool

    def set_locked_indices(self, indices: set[int]) -> None:
        self._locked_indices = indices

    # endregion

    # region 尺寸与缩放

    def _max_time(self) -> int:
        if not self._keys:
            return 60

        return max(max(key.time for key in self._keys) * 1.15, 60)

    def _available_width(self) -> int:
        parent = self.parentWidget()
        while parent is not None:
            if isinstance(parent, QtWidgets.QAbstractScrollArea):
                return parent.viewport().width()
            parent = parent.parentWidget()

        return max(self.width(), 200)

    def _scale(self) -> float:
        fit: float = (
            self._available_width() - self._MARGIN_LEFT - self._MARGIN_RIGHT
        ) / self._max_time()
        return max(fit * self._zoom, 0.001)

    def _update_layout(self) -> None:
        content_width: int = int(
            self._max_time() * self._scale() + self._MARGIN_LEFT + self._MARGIN_RIGHT
        )
        self.setMinimumWidth(content_width)
        self.update()

    def wheelEvent(self, event: QtGui.QWheelEvent) -> None:
        if event.modifiers() & QtCore.Qt.KeyboardModifier.ControlModifier:
            delta: int = event.angleDelta().y()
            self._zoom *= 1.25 if delta > 0 else 0.8
            self._zoom = max(0.05, min(self._zoom, 50.0))
            self._update_layout()
            event.accept()
            return

        event.ignore()

    # endregion

    # region 绘制

    def _time_to_x(self, time: float) -> float:
        return self._MARGIN_LEFT + time * self._scale()

    def _x_to_time(self, x: float) -> int:
        return max(0, round((x - self._MARGIN_LEFT) / self._scale()))

    def _tick_step(self) -> int:
        scale: float = self._scale()
        for step in self._TICK_STEPS:
            if step * scale >= self._MIN_TICK_PIXELS:
                return step

        return self._TICK_STEPS[-1]

    def paintEvent(self, event: QtGui.QPaintEvent) -> None:
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)

        palette: QtGui.QPalette = self.palette()
        text_color: QtGui.QColor = palette.color(QtGui.QPalette.ColorRole.Text)
        base_color: QtGui.QColor = palette.color(QtGui.QPalette.ColorRole.Base)
        key_color: QtGui.QColor = palette.color(QtGui.QPalette.ColorRole.Highlight)

        painter.fillRect(self.rect(), base_color)

        max_time: float = self._max_time()
        step: int = self._tick_step()

        # 刻度尺
        painter.setPen(text_color)
        painter.drawLine(
            0,
            self._RULER_HEIGHT,
            self.width(),
            self._RULER_HEIGHT,
        )
        t: int = 0
        while t <= max_time:
            x: float = self._time_to_x(t)
            painter.drawLine(int(x), self._RULER_HEIGHT - 6, int(x), self._RULER_HEIGHT)
            painter.drawText(
                QtCore.QRectF(x - 40, 2, 80, 18),
                QtCore.Qt.AlignmentFlag.AlignHCenter,
                str(t),
            )
            t += step

        # 泳道线
        lane_pen = QtGui.QPen(text_color)
        lane_pen.setStyle(QtCore.Qt.PenStyle.DashLine)
        painter.setPen(lane_pen)
        painter.drawLine(
            self._MARGIN_LEFT, self._LANE_Y, self.width() - 8, self._LANE_Y
        )

        # 空状态提示
        if not self._keys:
            hint_color = QtGui.QColor(text_color)
            hint_color.setAlpha(120)
            painter.setPen(hint_color)
            painter.drawText(
                self.rect(),
                QtCore.Qt.AlignmentFlag.AlignCenter,
                "（使用添加工具点击空白处插入 key）",
            )
            painter.end()
            return

        # 关键帧
        for index, key in enumerate(self._keys):
            x: float = self._time_to_x(key.time)
            selected: bool = index == self._selected_index
            locked: bool = index in self._locked_indices

            diamond = QtGui.QPolygonF(
                [
                    QtCore.QPointF(x, self._LANE_Y - self._KEY_RADIUS),
                    QtCore.QPointF(x + self._KEY_RADIUS, self._LANE_Y),
                    QtCore.QPointF(x, self._LANE_Y + self._KEY_RADIUS),
                    QtCore.QPointF(x - self._KEY_RADIUS, self._LANE_Y),
                ]
            )

            fill = QtGui.QColor(key_color)
            if not selected:
                fill.setAlpha(90 if locked else 160)
            painter.setBrush(QtGui.QBrush(fill))
            painter.setPen(QtGui.QPen(text_color, 2 if selected else 1))
            painter.drawPolygon(diamond)

            if key.label:
                font: QtGui.QFont = painter.font()
                font.setBold(selected)
                painter.setFont(font)
                painter.setPen(text_color)
                painter.drawText(
                    QtCore.QRectF(x - 60, self._LANE_Y + self._KEY_RADIUS + 4, 120, 18),
                    QtCore.Qt.AlignmentFlag.AlignHCenter,
                    key.label,
                )

        painter.end()

    # endregion

    # region 鼠标交互

    def _key_at(self, pos: QtCore.QPoint) -> int | None:
        for index, key in enumerate(self._keys):
            x: float = self._time_to_x(key.time)
            if abs(pos.x() - x) <= 9 and abs(pos.y() - self._LANE_Y) <= 12:
                return index

        return None

    def mousePressEvent(self, event: QtGui.QMouseEvent) -> None:
        if event.button() != QtCore.Qt.MouseButton.LeftButton:
            return

        self._press_x = event.position().x()
        hit: int | None = self._key_at(event.position())

        if self._tool is MouseTool.DELETE:
            if hit is not None:
                self.delete_requested.emit(hit)
            return

        if hit is None:
            if self._tool is MouseTool.ADD:
                self.add_requested.emit(self._x_to_time(event.position().x()))
            else:
                self._selected_index = None
                self.update()
                self.selection_cleared.emit()
            return

        if self._tool is MouseTool.SELECT and hit not in self._locked_indices:
            self._drag_index = hit
        else:
            self._drag_index = None

        if hit != self._selected_index:
            self._selected_index = hit
            self.update()
            self.key_selected.emit(hit)

    def mouseReleaseEvent(self, event: QtGui.QMouseEvent) -> None:
        if event.button() != QtCore.Qt.MouseButton.LeftButton:
            return

        if (
            self._drag_index is not None
            and abs(event.position().x() - self._press_x) > 3
        ):
            self.key_moved.emit(self._drag_index, self._x_to_time(event.position().x()))

        self._drag_index = None

    # endregion


class TimelineWidget(QtWidgets.QWidget):
    """通用时间轴组件（带横向滚动与缩放）。"""

    def __init__(self, parent: QtWidgets.QWidget | None = None) -> None:
        super().__init__(parent)

        self._canvas = _TimelineCanvas(self)

        scroll_area = QtWidgets.QScrollArea(self)
        scroll_area.setWidget(self._canvas)
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(
            QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        scroll_area.setVerticalScrollBarPolicy(
            QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        scroll_area.setFrameShape(QtWidgets.QFrame.Shape.StyledPanel)

        v_layout = QtWidgets.QVBoxLayout(self)
        v_layout.setContentsMargins(0, 0, 0, 0)
        v_layout.addWidget(scroll_area)

        # 透传画布信号
        self.key_selected = self._canvas.key_selected
        """点击选中 key。"""
        self.selection_cleared = self._canvas.selection_cleared
        """点击空白取消选中。"""
        self.add_requested = self._canvas.add_requested
        """添加工具下点击空白，参数为时间。"""
        self.delete_requested = self._canvas.delete_requested
        """删除工具下点击 key。"""
        self.key_moved = self._canvas.key_moved
        """拖动 key 结束，参数为索引和新时间。"""

    def set_keys(self, keys: list[TimelineKey]) -> None:
        self._canvas.set_keys(keys)

    def set_selected_index(self, index: int | None) -> None:
        self._canvas.set_selected_index(index)

    def set_tool(self, tool: MouseTool) -> None:
        self._canvas.set_tool(tool)

    def set_locked_indices(self, indices: set[int]) -> None:
        self._canvas.set_locked_indices(indices)
