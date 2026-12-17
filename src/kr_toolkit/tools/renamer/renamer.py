import re
import traceback
import uuid
from dataclasses import dataclass
from enum import StrEnum
from math import hypot
from pathlib import Path
from typing import Final

from PySide6 import QtCore, QtGui, QtWidgets

import kr_toolkit.mvc.worker as worker
from kr_toolkit.constants import PathConstants
from kr_toolkit.packages.logger import log
from kr_toolkit.utils import StringUtils
from kr_toolkit.widgets import FilePicker

from .config import RenamerConfig
from .renamer_params import RenameParams
from .renamer_worker import RenamerWorker


class SortOption(StrEnum):
    NAME = "名称"
    MODIFICATION_TIME = "修改时间"
    SIZE = "大小"


class SortOrderText(StrEnum):
    ASCENDING = "升序"
    DESCENDING = "降序"


class ViewMode(StrEnum):
    LIST = "list"
    GRID = "grid"


UNDO_LIMIT: Final[int] = 20


# ---------------------------------------------------------------------------
# 视图控件（拖拽交换的通用逻辑 + 列表/网格视图 + 网格 delegate）
# 这些类不涉及磁盘 I/O，只负责发 swap_requested 信号
# ---------------------------------------------------------------------------
class SwapDragMixin:
    """
    为 QAbstractItemView 子类提供拖拽交换行的通用逻辑。

    子类需要同时继承一个 QAbstractItemView 实现类（QTableView / QListView 等）。
    """

    swap_requested = QtCore.Signal(int, int)

    def __init__(self, drag_threshold: int) -> None:
        self._drag_threshold = drag_threshold
        self._source_row: int | None = None
        self._press_position: QtCore.QPoint | None = None

    def mousePressEvent(self, event: QtGui.QMouseEvent) -> None:
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            index: QtCore.QModelIndex = self.indexAt(event.position().toPoint())
            self._source_row = index.row() if index.isValid() else None
            self._press_position = event.position().toPoint()
            self.setCursor(QtCore.Qt.CursorShape.ClosedHandCursor)

        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event: QtGui.QMouseEvent) -> None:
        self.unsetCursor()

        if self._source_row is not None and self._press_position is not None:
            position: QtCore.QPoint = event.position().toPoint()
            distance: float = hypot(
                position.x() - self._press_position.x(),
                position.y() - self._press_position.y(),
            )

            target_index: QtCore.QModelIndex = self.indexAt(position)
            if target_index.isValid():
                target_row: int = target_index.row()
                if distance >= self._drag_threshold and target_row != self._source_row:
                    self.swap_requested.emit(self._source_row, target_row)

            self.selectionModel().clearSelection()

        self._source_row = None
        self._press_position = None

        super().mouseReleaseEvent(event)


class FileTableView(SwapDragMixin, QtWidgets.QTableView):
    """支持拖拽交换行的文件表格控件（列表视图）。"""

    def __init__(
        self, drag_threshold: int, parent: QtWidgets.QWidget | None = None
    ) -> None:
        QtWidgets.QTableView.__init__(self, parent)
        SwapDragMixin.__init__(self, drag_threshold)

        self.setSelectionBehavior(
            QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.SingleSelection)
        self.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setShowGrid(False)
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
        self.verticalHeader().setVisible(False)
        self.horizontalHeader().setStretchLastSection(True)


class FileGridView(SwapDragMixin, QtWidgets.QListView):
    """支持拖拽交换行的文件网格控件（图标/网格视图）。"""

    def __init__(
        self, drag_threshold: int, parent: QtWidgets.QWidget | None = None
    ) -> None:
        QtWidgets.QListView.__init__(self, parent)
        SwapDragMixin.__init__(self, drag_threshold)

        self.setViewMode(QtWidgets.QListView.ViewMode.IconMode)
        self.setResizeMode(QtWidgets.QListView.ResizeMode.Adjust)
        self.setMovement(QtWidgets.QListView.Movement.Static)
        self.setSpacing(8)
        self.setWordWrap(True)
        self.setTextElideMode(QtCore.Qt.TextElideMode.ElideNone)
        self.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.SingleSelection)
        self.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)

        self.setDragEnabled(False)
        self.setAcceptDrops(False)
        self.setDragDropMode(QtWidgets.QAbstractItemView.DragDropMode.NoDragDrop)

        self.setMouseTracking(True)
        self.setStyleSheet(
            "QListView::item:hover { background-color: rgba(70, 130, 180, 40); border: 1px solid rgba(70, 130, 180, 120); }"
            "QListView::item:selected { background-color: rgba(70, 130, 180, 70); }"
        )


class FileGridDelegate(QtWidgets.QStyledItemDelegate):
    """
    网格视图专用 delegate：
    - icon 居中显示在上半部分
    - 文件名使用整个 item 宽度在下半部分自由换行
    - 不截断（ElideNone）
    """

    def __init__(
        self, grid_size: QtCore.QSize, parent: QtWidgets.QObject | None = None
    ) -> None:
        super().__init__(parent)
        self._grid_size = grid_size

    def paint(
        self,
        painter: QtGui.QPainter,
        option: QtWidgets.QStyleOptionViewItem,
        index: QtCore.QModelIndex,
    ) -> None:
        opt = QtWidgets.QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)

        text: str = opt.text
        opt.text = ""
        parent = self.parent()
        style = (
            parent.style()
            if isinstance(parent, QtWidgets.QWidget)
            else QtWidgets.QApplication.style()
        )
        style.drawControl(
            QtWidgets.QStyle.ControlElement.CE_ItemViewItem, opt, painter, None
        )

        icon_h: int = opt.decorationSize.height()
        rect: QtCore.QRect = opt.rect
        text_top: int = rect.top() + icon_h + 8
        text_rect = QtCore.QRect(
            rect.left(), text_top, rect.width(), rect.bottom() - text_top
        )

        selected = bool(opt.state & QtWidgets.QStyle.StateFlag.State_Selected)
        color_role = (
            QtGui.QPalette.ColorRole.HighlightedText
            if selected
            else QtGui.QPalette.ColorRole.Text
        )

        painter.save()
        painter.setPen(opt.palette.color(color_role))
        painter.drawText(
            text_rect,
            QtCore.Qt.AlignmentFlag.AlignHCenter | QtCore.Qt.TextFlag.TextWordWrap,
            text,
        )
        painter.restore()

    def sizeHint(
        self, option: QtWidgets.QStyleOptionViewItem, index: QtCore.QModelIndex
    ) -> QtCore.QSize:
        return self._grid_size


class RenamerGUI(worker.WorkerGUI):
    """
    拖拽重命名工具主界面。

    三份核心数据：
        _new_files[i]    — 位置 i 上磁盘实际存在的文件（Path），决定缩略图来源
        _target_names[i] — 位置 i 上最终要改成的文件名（str，含扩展名），决定显示和磁盘目标
        _all_files       — 文件夹扫描得到的完整原始列表（用于排序/过滤）

    工作流程：
        1. 扫描文件夹 → _new_files = _target_names[i] = _new_files[i].name = original name
        2. 拖拽交换 → 只换 _new_files 的位置（目标名留在原位）
        3. 点「转为蛇形」→ 对所有 _target_names[i] 做 snake_case 转换
        4. 撤销 → 恢复上一次 swap 或 bulk-name 操作
        5. 点「应用」→ Renamer Worker 执行两阶段磁盘重命名
        6. 关闭/Esc → 若有未应用修改，弹窗确认
    """

    _config: RenamerConfig
    _folder: Path | None = None

    _new_files: list[Path]
    _target_names: list[str]
    _all_files: list[Path]

    # 撤销栈条目类型：
    #   ("swap", idx1, idx2) — 上一次 swap 操作
    #   ("names", prev_copy)  — 上一次 bulk 改名（蛇形等）
    _undo_stack: list[tuple]
    _is_modified: bool

    _folder_picker: FilePicker

    _thumbnail_size: QtCore.QSize
    _grid_thumbnail_size: QtCore.QSize
    _thumb_cache: dict[Path, QtGui.QPixmap]

    _table_view: FileTableView
    _grid_view: FileGridView
    _view_stack: QtWidgets.QStackedWidget
    _model: QtGui.QStandardItemModel
    _current_view_mode: ViewMode

    _sort_combo: QtWidgets.QComboBox
    _sort_order_button: QtWidgets.QToolButton
    _sort_descending: bool
    _search_edit: QtWidgets.QLineEdit
    _view_toggle_button: QtWidgets.QToolButton

    _apply_button: QtWidgets.QPushButton
    _status_bar: QtWidgets.QStatusBar

    def __init__(self, parent: QtWidgets.QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("重命名器")
        self.resize(1130, 720)

        self._config = RenamerConfig.load()
        self._thumbnail_size = QtCore.QSize(*self._config.thumbnail_size)
        self._grid_thumbnail_size = QtCore.QSize(*self._config.grid_thumbnail_size)
        self._current_view_mode = ViewMode(self._config.default_view_mode)

        # 所有可变状态在实例中初始化
        self._folder: Path | None = None
        self._new_files: list[Path] = []
        self._target_names: list[str] = []
        self._all_files: list[Path] = []
        self._undo_stack: list[tuple] = []
        self._is_modified: bool = False
        self._sort_descending: bool = False
        self._thumb_cache: dict = {}

        self._init_gui()
        # 重命名不可半取消 → 隐藏取消按钮
        cancel_btn = self._progress_overlay.findChild(QtWidgets.QPushButton)
        if cancel_btn:
            cancel_btn.hide()

    # ------------------------------------------------------------------
    # 窗口关闭 / Esc
    # ------------------------------------------------------------------
    def reject(self) -> None:
        if self._worker:
            QtWidgets.QMessageBox.information(
                self, "请稍候", "正在应用重命名，请等待完成后再关闭。"
            )
            return
        if self._is_modified:
            ret = QtWidgets.QMessageBox.question(
                self,
                "未应用的修改",
                "有未应用的重命名修改，确定要关闭吗？\n关闭后这些修改将丢失。",
                QtWidgets.QMessageBox.StandardButton.Yes
                | QtWidgets.QMessageBox.StandardButton.No,
                QtWidgets.QMessageBox.StandardButton.No,
            )
            if ret != QtWidgets.QMessageBox.StandardButton.Yes:
                return
        super().reject()

    def closeEvent(self, event: QtGui.QCloseEvent) -> None:
        if self._worker:
            QtWidgets.QMessageBox.information(
                self, "请稍候", "正在应用重命名，请等待完成后再关闭。"
            )
            event.ignore()
            return

        if self._is_modified:
            ret = QtWidgets.QMessageBox.question(
                self,
                "未应用的修改",
                "有未应用的重命名修改，确定要关闭吗？\n关闭后这些修改将丢失。",
                QtWidgets.QMessageBox.StandardButton.Yes
                | QtWidgets.QMessageBox.StandardButton.No,
                QtWidgets.QMessageBox.StandardButton.No,
            )
            if ret != QtWidgets.QMessageBox.StandardButton.Yes:
                event.ignore()
                return

        self._config.default_view_mode = self._current_view_mode.value
        self._config.save()
        event.accept()

    # ------------------------------------------------------------------
    # UI 构建
    # ------------------------------------------------------------------
    def _init_gui(self) -> None:
        v_layout = QtWidgets.QVBoxLayout(self)

        self._folder_picker = FilePicker(title="工作文件夹", is_dir_mode=True)
        self._folder_picker.path_changed.connect(lambda _: self._load_folder())
        v_layout.addWidget(self._folder_picker)

        v_layout.addWidget(self._create_toolbar_section())

        content_widget = QtWidgets.QWidget()
        h_layout = QtWidgets.QHBoxLayout(content_widget)
        h_layout.setContentsMargins(0, 0, 0, 0)

        self._model = QtGui.QStandardItemModel(self)
        self._model.setHorizontalHeaderLabels(["序号", "文件名"])

        self._table_view = FileTableView(self._config.drag_threshold)
        self._table_view.setIconSize(self._thumbnail_size)
        self._table_view.verticalHeader().setDefaultSectionSize(
            self._thumbnail_size.height() + 10
        )
        self._table_view.setModel(self._model)
        self._table_view.swap_requested.connect(self._swap_display_rows)

        self._grid_view = FileGridView(self._config.drag_threshold)
        self._grid_view.setIconSize(self._grid_thumbnail_size)
        grid_size = QtCore.QSize(
            self._grid_thumbnail_size.width() + 50,
            self._grid_thumbnail_size.height() + 80,
        )
        self._grid_view.setGridSize(grid_size)
        self._grid_view.setModel(self._model)
        self._grid_view.setModelColumn(1)
        self._grid_view.setItemDelegate(FileGridDelegate(grid_size, self._grid_view))
        self._grid_view.swap_requested.connect(self._swap_display_rows)

        self._view_stack = QtWidgets.QStackedWidget()
        self._view_stack.addWidget(self._table_view)
        self._view_stack.addWidget(self._grid_view)
        h_layout.addWidget(self._view_stack, stretch=1)

        v_layout.addWidget(content_widget, stretch=1)

        self._status_bar = QtWidgets.QStatusBar()
        self._status_bar.showMessage("就绪")
        v_layout.addWidget(self._status_bar)

        undo_shortcut = QtGui.QShortcut(QtGui.QKeySequence.StandardKey.Undo, self)
        undo_shortcut.activated.connect(self._undo_last_action)

        self._apply_view_mode(self._current_view_mode)

    def _create_toolbar_section(self) -> QtWidgets.QWidget:
        toolbar_section = QtWidgets.QWidget()
        h_layout = QtWidgets.QHBoxLayout(toolbar_section)

        h_layout.addWidget(QtWidgets.QLabel("排序:"))
        self._sort_combo = QtWidgets.QComboBox()
        self._sort_combo.addItems([o.value for o in SortOption])
        self._sort_combo.currentTextChanged.connect(lambda _: self._apply_sort_filter())
        h_layout.addWidget(self._sort_combo)

        self._sort_order_button = QtWidgets.QToolButton()
        self._sort_order_button.setText(SortOrderText.ASCENDING)
        self._sort_order_button.setToolButtonStyle(
            QtCore.Qt.ToolButtonStyle.ToolButtonTextBesideIcon
        )
        self._sort_order_button.setArrowType(QtCore.Qt.ArrowType.UpArrow)
        self._sort_order_button.clicked.connect(self._toggle_sort_order)
        h_layout.addWidget(self._sort_order_button)

        self._search_edit = QtWidgets.QLineEdit()
        self._search_edit.setPlaceholderText("搜索，支持正则表达式，留空搜索所有文件")
        self._search_edit.setFixedWidth(160)
        self._search_edit.textChanged.connect(lambda _: self._apply_sort_filter())
        h_layout.addWidget(self._search_edit)

        h_layout.addStretch()

        self._view_toggle_button = QtWidgets.QToolButton()
        self._view_toggle_button.setCheckable(True)
        self._view_toggle_button.setToolButtonStyle(
            QtCore.Qt.ToolButtonStyle.ToolButtonTextBesideIcon
        )
        self._view_toggle_button.clicked.connect(self._toggle_view_mode)
        h_layout.addWidget(self._view_toggle_button)

        snake_button = QtWidgets.QPushButton("转为蛇形")
        snake_button.setToolTip("将所有文件名（不含扩展名）转为蛇形命名，可撤销")
        snake_button.clicked.connect(self._apply_snake_case)
        h_layout.addWidget(snake_button)

        undo_button = QtWidgets.QPushButton("撤销")
        undo_button.clicked.connect(self._undo_last_action)
        h_layout.addWidget(undo_button)

        refresh_button = QtWidgets.QPushButton("刷新")
        refresh_button.clicked.connect(self._load_folder)
        h_layout.addWidget(refresh_button)

        self._apply_button = QtWidgets.QPushButton("应用")
        self._apply_button.setDisabled(True)
        self._apply_button.clicked.connect(self._start_apply)
        h_layout.addWidget(self._apply_button)

        return toolbar_section

    # ------------------------------------------------------------------
    # 视图切换 / 缩略图
    # ------------------------------------------------------------------
    def _toggle_view_mode(self, checked: bool) -> None:
        self._apply_view_mode(ViewMode.GRID if checked else ViewMode.LIST)

    def _current_thumbnail_size(self) -> QtCore.QSize:
        return (
            self._grid_thumbnail_size
            if self._current_view_mode == ViewMode.GRID
            else self._thumbnail_size
        )

    def _apply_view_mode(self, mode: ViewMode) -> None:
        prev_size = self._current_thumbnail_size()
        self._current_view_mode = mode
        new_size = self._current_thumbnail_size()

        if mode == ViewMode.GRID:
            self._view_stack.setCurrentWidget(self._grid_view)
            self._view_toggle_button.setChecked(True)
            self._view_toggle_button.setText("网格视图")
            self._view_toggle_button.setArrowType(QtCore.Qt.ArrowType.LeftArrow)
        else:
            self._view_stack.setCurrentWidget(self._table_view)
            self._view_toggle_button.setChecked(False)
            self._view_toggle_button.setText("列表视图")
            self._view_toggle_button.setArrowType(QtCore.Qt.ArrowType.RightArrow)

        if prev_size != new_size and self._model.rowCount() > 0:
            self._thumb_cache.clear()
            self._refresh_icons()

    def _get_thumbnail(
        self, filepath: Path, size: QtCore.QSize | None = None
    ) -> QtGui.QPixmap:
        target_size = size or self._current_thumbnail_size()
        cache_key = (filepath, target_size.width(), target_size.height())

        cached: QtGui.QPixmap | None = self._thumb_cache.get(cache_key)
        if cached is not None:
            return cached

        pixmap = QtGui.QPixmap(target_size)
        pixmap.fill(QtCore.Qt.GlobalColor.transparent)

        if filepath.suffix in PathConstants.IMAGE_SUFFIXES:
            reader = QtGui.QImageReader(str(filepath))
            image = reader.read()

            if image.isNull():
                log.warning(f"无法生成缩略图 {filepath}: {reader.errorString()}")
            else:
                scaled = image.scaled(
                    target_size,
                    QtCore.Qt.AspectRatioMode.KeepAspectRatio,
                    QtCore.Qt.TransformationMode.SmoothTransformation,
                )
                pixmap = QtGui.QPixmap.fromImage(scaled)

        self._thumb_cache[cache_key] = pixmap
        return pixmap

    def _refresh_icons(self) -> None:
        """重新生成所有行的图标（文件名从 _target_names 取，缩略图从 _new_files 取）。"""
        for row in range(self._model.rowCount()):
            file = self._new_files[row]
            icon = QtGui.QIcon(self._get_thumbnail(file))
            self._model.item(row, 1).setIcon(icon)

    # ------------------------------------------------------------------
    # 模型填充 / 刷新（名字显示 _target_names，图标来自 _new_files）
    # ------------------------------------------------------------------
    def _refresh_list(self) -> None:
        """根据 _new_files + _target_names 填充模型。"""
        scroll_position: int = 0
        current_view = self._view_stack.currentWidget()
        if isinstance(current_view, QtWidgets.QAbstractItemView):
            scroll_bar: QtWidgets.QScrollBar = current_view.verticalScrollBar()
            scroll_position = scroll_bar.value()

        self._thumb_cache.clear()

        self._model.removeRows(0, self._model.rowCount())
        for idx, file in enumerate(self._new_files):
            serial_item = QtGui.QStandardItem(str(idx + 1))
            serial_item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            serial_item.setData(str(file), QtCore.Qt.ItemDataRole.UserRole)

            target_name = self._target_names[idx]
            name_item = QtGui.QStandardItem(target_name)
            name_item.setIcon(QtGui.QIcon(self._get_thumbnail(file)))
            # 若目标名与磁盘真实名不同，加粗显示以提示"这是预览"
            if target_name != file.name:
                font = name_item.font()
                font.setBold(True)
                name_item.setFont(font)
            name_item.setData(str(file), QtCore.Qt.ItemDataRole.UserRole)

            self._model.appendRow([serial_item, name_item])

        if isinstance(current_view, QtWidgets.QAbstractItemView):
            current_view.verticalScrollBar().setValue(scroll_position)

    def _refresh_row(self, row: int) -> None:
        """刷新单行的显示：名字取 _target_names[row]，图标来自 _new_files[row]。"""
        file = self._new_files[row]
        target_name = self._target_names[row]

        serial_item = self._model.item(row, 0)
        serial_item.setText(str(row + 1))

        name_item = self._model.item(row, 1)
        name_item.setText(target_name)
        name_item.setIcon(QtGui.QIcon(self._get_thumbnail(file)))
        font = name_item.font()
        font.setBold(target_name != file.name)
        name_item.setFont(font)

    def _refresh_rows(self, rows: list[int]) -> None:
        for r in rows:
            self._refresh_row(r)

    # ------------------------------------------------------------------
    # 文件夹加载 / 排序过滤
    # ------------------------------------------------------------------
    def _load_folder(self) -> None:
        """扫描文件夹，重置所有状态（放弃未应用修改）。"""
        folder_text: str = self._folder_picker.get_path()
        if folder_text == "":
            self._folder = None
            self._all_files = []
            self._new_files = []
            self._target_names = []
            self._undo_stack = []
            self._is_modified = False
            self._refresh_list()
            self._update_status()
            return

        folder = Path(folder_text)
        self._folder = folder
        self._all_files = [file for file in folder.glob("*.*") if file.is_file()]
        self._apply_sort_filter(reset_all=True)

    def _toggle_sort_order(self) -> None:
        self._sort_descending = not self._sort_descending
        if self._sort_descending:
            self._sort_order_button.setText(SortOrderText.DESCENDING)
            self._sort_order_button.setArrowType(QtCore.Qt.ArrowType.DownArrow)
        else:
            self._sort_order_button.setText(SortOrderText.ASCENDING)
            self._sort_order_button.setArrowType(QtCore.Qt.ArrowType.UpArrow)

        if not self._is_modified:
            self._apply_sort_filter()

    def _apply_sort_filter(self, reset_all: bool = False) -> None:
        """
        根据当前排序和过滤条件更新显示列表。

        Args:
            reset_all: True 时同时重置 _new_files = files、_target_names = [f.name for f in files]、
                       清空撤销栈、_is_modified = False（load_folder 主动重置）
        """
        if self._is_modified and not reset_all:
            return

        search_text: str = self._search_edit.text()
        if search_text:
            files = [
                file for file in self._all_files if re.search(search_text, file.name)
            ]
        else:
            files = self._all_files.copy()

        reverse: bool = self._sort_descending
        match self._sort_combo.currentText():
            case SortOption.NAME:
                files.sort(key=lambda file: file.name, reverse=reverse)
            case SortOption.MODIFICATION_TIME:
                files.sort(key=lambda file: file.stat().st_mtime, reverse=reverse)
            case SortOption.SIZE:
                files.sort(key=lambda file: file.stat().st_size, reverse=reverse)

        if reset_all or not self._is_modified:
            self._new_files = files
            self._target_names = [f.name for f in files]
            self._undo_stack = []
            self._is_modified = False

        self._refresh_list()
        self._update_status()

    # ------------------------------------------------------------------
    # 核心：拖拽交换（只换文件本体位置，不动目标名）
    # ------------------------------------------------------------------
    def _swap_display_rows(self, idx1: int, idx2: int) -> None:
        """
        拖拽回调：交换 _new_files 的两个位置 + 压撤销栈 + 更新两行显示。
        不交换 _target_names（目标名留在原位，语义："把文件 B 挪到位置 idx2，
        然后把位置 idx2 的目标名（还是原来位置 idx2 的名字）改成 B"）。
        """
        # 交换文件本体位置（缩略图跟着文件走）
        self._new_files[idx1], self._new_files[idx2] = (
            self._new_files[idx2],
            self._new_files[idx1],
        )

        # 压撤销栈
        self._push_undo(("swap", idx1, idx2))

        # 刷新两行（目标名在原位不变，文件已换 → 名字跟着换显示）
        self._refresh_rows([idx1, idx2])

        self._is_modified = True
        self._update_status()

    def _push_undo(self, entry: tuple) -> None:
        self._undo_stack.append(entry)
        if len(self._undo_stack) > UNDO_LIMIT:
            self._undo_stack.pop(0)

    def _undo_last_action(self) -> None:
        """
        撤销上一次操作（swap 或 bulk-names）。

        撤销栈条目：
          ("swap", idx1, idx2) — 反向交换 _new_files
          ("names", prev_copy) — 恢复 _target_names
        """
        if not self._undo_stack:
            QtWidgets.QMessageBox.information(self, "撤销", "没有可撤销的操作")
            return

        entry = self._undo_stack.pop()
        kind = entry[0]

        if kind == "swap":
            _, idx1, idx2 = entry
            self._new_files[idx1], self._new_files[idx2] = (
                self._new_files[idx2],
                self._new_files[idx1],
            )
            self._refresh_rows([idx1, idx2])
        elif kind == "names":
            _, prev_names = entry
            self._target_names = prev_names
            self._refresh_list()
        else:
            log.error(f"未知撤销条目类型: {kind}")

        self._is_modified = self._compute_modified_count() > 0
        self._update_status()

    # ------------------------------------------------------------------
    # 蛇形命名（bulk 操作：只改 _target_names）
    # ------------------------------------------------------------------
    def _apply_snake_case(self) -> None:
        """把所有目标名（不含扩展名）转为蛇形命名，并解决目标名冲突。"""
        if not self._target_names:
            return

        prev_copy = self._target_names.copy()
        snake_names: list[str] = []
        for name in self._target_names:
            stem = Path(name).stem
            suffix = Path(name).suffix
            new_stem = StringUtils.to_snake_case(stem)
            snake_names.append(new_stem + suffix)

        # 先解决内部冲突（多个文件转蛇形后撞名）
        resolved_names, conflicts = RenamerWorker._resolve_name_conflicts(snake_names)

        if resolved_names == self._target_names:
            QtWidgets.QMessageBox.information(
                self, "转为蛇形", "所有文件名已是蛇形命名，无需转换。"
            )
            return

        self._target_names = resolved_names
        self._push_undo(("names", prev_copy))
        self._refresh_list()

        self._is_modified = True
        self._update_status()

        if conflicts > 0:
            self._status_bar.showMessage(
                f"转为蛇形（其中 {conflicts} 项发生冲突，已自动追加后缀）"
            )

    # ------------------------------------------------------------------
    # 状态计算 / 状态栏 / 应用按钮
    # ------------------------------------------------------------------
    def _compute_modified_count(self) -> int:
        """_new_files[i].name != _target_names[i] 的位置数量。"""
        diff = 0
        for file, target in zip(self._new_files, self._target_names):
            if file.name != target:
                diff += 1
        return diff

    def _update_status(self) -> None:
        n = self._compute_modified_count()
        has_modified = n > 0
        if has_modified:
            self._status_bar.showMessage(f"已修改 {n} 项（未应用）")
            self._apply_button.setEnabled(True)
        else:
            self._status_bar.showMessage("就绪")
            self._apply_button.setDisabled(True)

        # 有未应用修改时禁用排序/搜索，避免子集显示导致索引错位
        self._sort_combo.setEnabled(not has_modified)
        self._sort_order_button.setEnabled(not has_modified)
        self._search_edit.setEnabled(not has_modified)

    # ------------------------------------------------------------------
    # 应用重命名（WorkerGUI.run_worker → Renamer）
    # ------------------------------------------------------------------
    def _start_apply(self) -> None:
        if not self._folder:
            return

        plan: list[tuple[Path, str]] = []
        for file, target in zip(self._new_files, self._target_names):
            if file.name != target:
                plan.append((file, target))

        if not plan:
            self._is_modified = False
            self._update_status()
            return

        self._apply_button.setDisabled(True)

        params = RenameParams(folder=self._folder, rename_plan=plan)
        worker = RenamerWorker(params)
        progress_items: list[str] = ["重命名为临时名", "重命名文件"]
        self.run_worker(worker, progress_items)

    def on_worker_finished(self) -> None:
        self._load_folder()

    def on_worker_raised(self, exception: Exception, message: str) -> None:
        self._update_status()

    def on_cleanup(self) -> None:
        self._update_status()
