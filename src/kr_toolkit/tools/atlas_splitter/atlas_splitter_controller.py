import i18n
from PySide6 import QtWidgets

from kr_toolkit.mvc.worker import BaseWorkerController

from .model import Model
from .view import View
from .worker import AtlasSplitterWorker


class AtlasSplitterController(BaseWorkerController[Model, View]):
    """图集拆分器控制器。"""

    def __init__(self, parent: QtWidgets.QWidget = None) -> None:
        super().__init__(
            parent=parent,
            stage_names=(
                "1. 拆分图集",
                "2. 保存精灵",
            ),
            model=Model(),
            view=View(),
            window_title=i18n.t("atlas_splitter.WINDOW_TITLE"),
        )

    def on_connect_signals(self, model: Model, view: View) -> None:
        view.target_files_picker.path_changed.connect(model.set_target_files)
        view.output_dir_picker.path_changed.connect(model.set_output_dir)
        view.output_categorized_sprite_checkbox.stateChanged.connect(
            model.set_output_categorized_sprite
        )

        view.start_button.clicked.connect(self._start_split)

    def _start_split(self) -> None:
        """开始拆分图集。"""
        if not self.model.target_files:
            QtWidgets.QMessageBox.critical(self, "错误", "请选择要拆分的图集和图集数据")
            return

        if not self.model.output_dir:
            QtWidgets.QMessageBox.critical(self, "错误", "请选择输出目录")
            return

        self.run_worker(AtlasSplitterWorker)
