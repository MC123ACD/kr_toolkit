from PySide6 import QtCore, QtGui, QtWidgets

from ..model import Model
from .anchor_item import AnchorQGraphicsItem
from .grid_item import GridQGraphicsItem
from .rect_item import RectQGraphicsItem


class CanvasView(QtWidgets.QGraphicsView):
    """图像测量器画布视图。"""

    # region 属性
    anchor_moved = QtCore.Signal(QtCore.QPoint)
    """锚点移动时发出。

    Args:
        1 (QtCore.QPoint): 锚点位置。
    """
    rect_drag_started = QtCore.Signal(QtCore.QPoint)
    """矩形拖拽开始时发出。

    Args:
        1 (QtCore.QPoint): 矩形开始拖拽位置。
    """
    rect_drag_moved = QtCore.Signal(QtCore.QPoint)
    """矩形拖拽移动时发出。

    Args:
        1 (QtCore.QPoint): 矩形拖拽移动位置。
    """
    rect_drag_finished = QtCore.Signal(QtCore.QPoint)
    """矩形拖拽结束时发出。

    Args:
        1 (QtCore.QPoint): 矩形拖拽结束位置。
    """
    cursor_moved = QtCore.Signal(QtCore.QPoint)
    """光标移动时发出。

    Args:
        1 (QtCore.QPoint): 光标位置。
    """
    zoom_requested = QtCore.Signal(bool)
    """缩放请求时发出。

    Args:
        1 (bool): 是否往大缩放。
    """

    _zoom_mouse_position: QtCore.QPointF = QtCore.QPointF(0, 0)
    """缩放鼠标位置。"""

    _scene: QtWidgets.QGraphicsScene
    """场景。"""
    _pixmap_item: QtWidgets.QGraphicsPixmapItem
    """图像项。"""
    _anchor_item: AnchorQGraphicsItem
    """锚点项。"""
    _rect_item: RectQGraphicsItem
    """矩形项。"""
    # endregion

    def __init__(self, parent: QtWidgets.QWidget | None = None) -> None:
        super().__init__(parent)

        self._scene = QtWidgets.QGraphicsScene(self)
        self._grid_item = GridQGraphicsItem()
        self._scene.addItem(self._grid_item)

        self._pixmap_item = self._scene.addPixmap(QtGui.QPixmap())

        self._anchor_item = AnchorQGraphicsItem()
        self._scene.addItem(self._anchor_item)

        self._rect_item = RectQGraphicsItem()
        self._scene.addItem(self._rect_item)

        self.setScene(self._scene)

    # region 回调方法
    def mousePressEvent(self, event: QtGui.QMouseEvent) -> None:
        if event.button() != QtCore.Qt.MouseButton.LeftButton:
            super().mousePressEvent(event)
            return
        scene_position: QtCore.QPoint = self.to_scene(event.position())

        if event.modifiers() & QtCore.Qt.KeyboardModifier.ControlModifier:
            self.setDragMode(QtWidgets.QGraphicsView.DragMode.ScrollHandDrag)
            super().mousePressEvent(event)
            return
        if event.modifiers() & QtCore.Qt.KeyboardModifier.ShiftModifier:
            self.rect_drag_started.emit(scene_position)
            return

        self.anchor_moved.emit(scene_position)

    def mouseMoveEvent(self, event: QtGui.QMouseEvent) -> None:
        scene_position: QtCore.QPoint = self.to_scene(event.position())
        self.cursor_moved.emit(scene_position)
        super().mouseMoveEvent(event)

        if self.dragMode() == QtWidgets.QGraphicsView.DragMode.ScrollHandDrag:
            return

        if not event.buttons() & QtCore.Qt.MouseButton.LeftButton:
            return

        if event.modifiers() & QtCore.Qt.KeyboardModifier.ShiftModifier:
            self.rect_drag_moved.emit(scene_position)
            return

        self.anchor_moved.emit(scene_position)

    def mouseReleaseEvent(self, event: QtGui.QMouseEvent) -> None:
        if self.dragMode() == QtWidgets.QGraphicsView.DragMode.ScrollHandDrag:
            super().mouseReleaseEvent(event)
            self.setDragMode(QtWidgets.QGraphicsView.DragMode.NoDrag)
            return

        scene_position: QtCore.QPoint = self.to_scene(event.position())
        if event.button() != QtCore.Qt.MouseButton.LeftButton:
            return

        if event.modifiers() & QtCore.Qt.KeyboardModifier.ShiftModifier:
            self.rect_drag_finished.emit(scene_position)
            return

        super().mouseReleaseEvent(event)

    def wheelEvent(self, event: QtGui.QWheelEvent) -> None:
        self._zoom_mouse_position = event.position()
        if event.angleDelta().y() > 0:
            self.zoom_requested.emit(True)
            return

        self.zoom_requested.emit(False)

    # endregion

    def refresh(self, model: Model) -> None:
        """刷新视图。"""
        self._anchor_item.setPos(model.anchor)
        self._rect_item.setRect(model.preview_rect)

        self.resetTransform()
        old_scene_position = self.to_scene(self._zoom_mouse_position)
        self.scale(model.scale, model.scale)
        new_scene_position: QtCore.QPoint = self.to_scene(self._zoom_mouse_position)
        delta: QtCore.QPoint = new_scene_position - old_scene_position
        self.centerOn(self.viewport().rect().center() - delta)

        self.viewport().update()

    def set_pixmap(self, model: Model) -> None:
        """设置图像。"""
        pixmap = model.pixmap
        self._pixmap_item.setPixmap(pixmap)
        self.setSceneRect(pixmap.rect())
        self.resetTransform()
        self.centerOn(self._pixmap_item)
        self.update()

    def to_scene(self, pointf: QtCore.QPointF) -> QtCore.QPoint:
        """将视图坐标转换为场景坐标。"""
        point: QtCore.QPoint = self.mapToScene(pointf.toPoint()).toPoint()
        return point
