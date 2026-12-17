import i18n
from PySide6 import QtWidgets

from kr_toolkit.mvc.worker import BaseWorkerController

from .model import Model
from .view import View
from .worker import ImageProcessorWorker


class ImageProcessorController(BaseWorkerController[Model, View]):
    """图像处理器控制器。"""

    def __init__(self, parent: QtWidgets.QWidget = None) -> None:
        super().__init__(
            parent=parent,
            stage_names=(
                "1. 收集图像",
                "2. 处理图像",
                "3. 保存图像",
            ),
            model=Model(),
            view=View(),
            window_title=i18n.t("image_processor.WINDOW_TITLE"),
            window_width=500,
            window_height=750,
        )

    def on_connect_signals(self, model: Model, view: View) -> None:
        view.target_dirs_picker.path_changed.connect(model.set_target_dirs)

        view.preset_combo.currentIndexChanged.connect(model.set_preset_index)

        view.size_unit_combo.currentIndexChanged.connect(model.set_size_unit)
        view.size_spin_box.value_changed.connect(model.set_size)

        view.sharpen_percent_spin_box.valueChanged.connect(model.set_sharpen_percent)
        view.sharpen_radius_spin_box.valueChanged.connect(model.set_sharpen_radius)
        view.sharpen_threshold_spin_box.valueChanged.connect(
            model.set_sharpen_threshold
        )

        view.brightness_spin_box.valueChanged.connect(model.set_brightness)

        view.flip_horizontal_checkbox.stateChanged.connect(model.set_flip_horizontal)
        view.flip_vertical_checkbox.stateChanged.connect(model.set_flip_vertical)

        view.output_dir_picker.path_changed.connect(model.set_output_dir)
        view.start_button.clicked.connect(self._start_process)

    def _start_process(self) -> None:
        if not self.model.target_dirs:
            QtWidgets.QMessageBox.critical(self, "错误", "请选择要处理的图像文件夹")
            return

        if not self.model.output_dir:
            QtWidgets.QMessageBox.critical(self, "错误", "请选择输出目录")
            return

        self.run_worker(ImageProcessorWorker)
