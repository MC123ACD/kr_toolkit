import i18n
from PySide6 import QtWidgets

from kr_toolkit.mvc.worker import BaseWorkerController

from .model import Model
from .view import View
from .worker import LevelConverterWorker


class LevelConverterController(BaseWorkerController[Model, View]):
    """关卡转换器控制器。"""

    def __init__(self, parent: QtWidgets.QWidget = None) -> None:
        super().__init__(
            parent=parent,
            stage_names=("1. 转换关卡数据", "2. 写入Lua文件"),
            model=Model(),
            view=View(),
            window_title=i18n.t("level_converter.WINDOW_TITLE"),
        )

    def on_connect_signals(self, model: Model, view: View) -> None:
        view.target_files_picker.path_changed.connect(model.set_target_files)
        view.output_dir_picker.path_changed.connect(model.set_output_dir)
        view.format_combo.currentIndexChanged.connect(model.set_format)
        view.level_name_prefix_edit.textChanged.connect(model.set_level_name_prefix)
        view.level_name_leading_zero_spin_box.valueChanged.connect(
            model.set_level_name_leading_zero
        )
        view.spawner_delay_spin_box.valueChanged.connect(model.set_spawner_delay)
        view.start_button.clicked.connect(self._start_convert)

    def _start_convert(self) -> None:
        if not self.model.target_files:
            QtWidgets.QMessageBox.critical(self, "错误", "请选择要转换的关卡Plist文件")
            return

        if not self.model.output_dir:
            QtWidgets.QMessageBox.critical(self, "错误", "请选择输出目录")
            return

        self.run_worker(LevelConverterWorker(self.model))
