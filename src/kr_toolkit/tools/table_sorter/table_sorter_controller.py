import i18n
from PySide6 import QtWidgets

from kr_toolkit.mvc.worker import BaseWorkerController

from .model import Model
from .view import View
from .worker import TableSorterWorker


class TableSorterController(BaseWorkerController[Model, View]):
    """表格排序器控制器。"""

    def __init__(self, parent: QtWidgets.QWidget = None) -> None:
        super().__init__(
            parent=parent,
            stage_names=(
                "1. 排序表格",
                "2. 写入表格",
            ),
            model=Model(),
            view=View(),
            window_title=i18n.t("table_sorter.WINDOW_TITLE"),
        )

    def on_connect_signals(self, model: Model, view: View) -> None:
        view.target_files_picker.path_changed.connect(model.set_target_files)
        view.output_dir_picker.path_changed.connect(model.set_output_dir)
        view.start_button.clicked.connect(self._start_sort)

    def _start_sort(self) -> None:
        if not self.model.target_files:
            QtWidgets.QMessageBox.critical(self, "错误", "请选择要排序的Lua文件")
            return

        if not self.model.output_dir:
            QtWidgets.QMessageBox.critical(self, "错误", "请选择输出目录")
            return

        self.run_worker(TableSorterWorker)
