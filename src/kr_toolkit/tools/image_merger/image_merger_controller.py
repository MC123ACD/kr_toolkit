import i18n
from PySide6 import QtWidgets

from kr_toolkit.mvc.worker import BaseWorkerController

from .model import Model
from .view import View
from .worker import ImageMergerWorker


class ImageMergerController(BaseWorkerController[Model, View]):
    """图像合并器控制器。"""

    def __init__(self, parent: QtWidgets.QWidget = None) -> None:
        super().__init__(
            parent=parent,
            stage_names=(
                "1. 收集图像",
                "2. 合并图像",
                "3. 保存图像",
            ),
            model=Model(),
            view=View(),
            window_title=i18n.t("image_merger.WINDOW_TITLE"),
        )

    def on_connect_signals(self, model: Model, view: View) -> None:
        view.target_dirs_picker.path_changed.connect(model.set_target_dirs)
        view.output_dir_picker.path_changed.connect(model.set_output_dir)
        view.start_button.clicked.connect(self._start_merge)

    def _start_merge(self) -> None:
        if not self.model.target_dirs:
            QtWidgets.QMessageBox.critical(self, "错误", "请选择要合并的图像目录")
            return

        if not self.model.output_dir:
            QtWidgets.QMessageBox.critical(self, "错误", "请选择输出目录")
            return

        self.run_worker(ImageMergerWorker)
