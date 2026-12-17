import i18n
from PySide6 import QtWidgets

from kr_toolkit.mvc.worker import BaseWorkerController
from kr_toolkit.packages.logger import log

from .model import Model
from .view import View
from .worker import AtlasPackerWorker


class AtlasPackerController(BaseWorkerController[Model, View]):
    """图集打包器控制器。"""

    def __init__(self, parent: QtWidgets.QWidget = None) -> None:
        super().__init__(
            parent=parent,
            stage_names=(
                "1. 收集精灵",
                "2. 打包图集",
                "3. 保存图集",
                "4. 写入数据",
            ),
            model=Model(),
            view=View(),
            window_title=i18n.t("atlas_packer.WINDOW_TITLE"),
        )

    def on_connect_signals(self, model: Model, view: View) -> None:
        view.target_dirs_picker.path_changed.connect(model.set_target_dirs)
        view.output_dir_picker.path_changed.connect(model.set_output_dir)

        view.sprite_spacing_spinbox.valueChanged.connect(model.set_sprite_spacing)
        view.sprite_can_rotate_checkbox.stateChanged.connect(
            model.set_sprite_can_rotate
        )

        view.atlas_border_spinbox.valueChanged.connect(model.set_atlas_border)
        view.atlas_max_size_spin_box.value_changed.connect(model.set_atlas_max_size)
        view.atlas_add_white_rect_checkbox.stateChanged.connect(
            model.set_atlas_add_white_rect
        )

        view.output_format_combo.currentIndexChanged.connect(model.set_output_format)
        view.output_name_format_combo.currentTextChanged.connect(
            model.set_output_name_format
        )
        view.template_combo.currentIndexChanged.connect(model.set_template_index)
        view.delete_temporary_png_checkbox.stateChanged.connect(
            model.set_delete_temporary_png
        )

        view.astc_quality_combo.currentIndexChanged.connect(model.set_astc_quality)
        view.astc_block_size_combo.currentIndexChanged.connect(
            model.set_astc_block_size
        )

        view.start_button.clicked.connect(self._start_pack)

    def _start_pack(self) -> None:
        if not self.model.target_dirs:
            QtWidgets.QMessageBox.critical(self, "错误", "请选择要打包成图集的目录")
            return

        if not self.model.output_dir:
            QtWidgets.QMessageBox.critical(self, "错误", "请选择输出目录")
            return

        self.run_worker(AtlasPackerWorker)
