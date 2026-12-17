from dataclasses import dataclass
from pathlib import Path

import i18n
from PySide6 import QtGui, QtWidgets

import kr_toolkit.packages.icon_manager as icon_manager
from kr_toolkit.config import AppConfig
from kr_toolkit.constants.common_constants import APP_NAME, ToolName
from kr_toolkit.constants.path_constants import ICONS_DIR
from kr_toolkit.mvc.worker import BaseWorkerController
from kr_toolkit.tools import *
from kr_toolkit.widgets import DocDialog, HelpDocDialog


@dataclass(frozen=True)
class Files:
    """项目文件。"""

    ICON: Path = ICONS_DIR / "icon.png"
    """图标路径。"""
    README = Path("README.md")
    """自述路径。"""
    LICENSE = Path("LICENSE.md")
    """许可证路径。"""
    ABOUT = Path("ABOUT.md")
    """关于路径。"""


TOOL_NAME_TO_CONTROLLER_MAP: dict[ToolName, type[BaseWorkerController]] = {
    ToolName.ATLAS_PACKER: AtlasPackerController,
    ToolName.ATLAS_SPLITTER: AtlasSplitterController,
    ToolName.DECOMPILER: DecompilerController,
    ToolName.IMAGE_MEASURER: ImageMeasurerController,
    ToolName.IMAGE_PROCESSOR: ImageProcessorController,
    ToolName.TABLE_SORTER: TableSorterController,
}


class MainWindow(QtWidgets.QMainWindow):
    """主窗口。"""

    _config: AppConfig
    """配置。"""

    def __init__(self, config: AppConfig) -> None:
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(QtGui.QIcon(str(Files.ICON)))

        self._config = config

        self._init_gui()

    # region 构建 GUI
    def _init_gui(self) -> None:
        """初始化 GUI。"""

        self._create_menu_bar()
        central = QtWidgets.QWidget()

        v_layout = QtWidgets.QVBoxLayout(central)

        v_layout.addLayout(self._create_top_section())

        v_layout.addWidget(self._create_tool_button_section())

        self.setCentralWidget(central)

    def _create_menu_bar(self) -> None:
        """创建菜单栏。"""
        menu_bar = self.menuBar()
        about_menu = menu_bar.addMenu(i18n.t("app.ABOUT_MENU"))
        about_menu.addAction(
            i18n.t("app.ABOUT_MENU_README_ACTION"), self._open_readme_dialog
        )
        about_menu.addAction(
            i18n.t("app.ABOUT_MENU_LICENSE_ACTION"), self._open_license_dialog
        )
        about_menu.addAction(i18n.t("app.ABOUT_MENU_ACTION"), self._open_about_dialog)

    def _create_top_section(self) -> QtWidgets.QHBoxLayout:
        """创建顶部区域。"""
        h_layout = QtWidgets.QHBoxLayout()

        help_button = QtWidgets.QPushButton(flat=True)
        help_button.setToolTip(i18n.t("app.HELP_OPEN_TOOLTIP"))
        help_button.setIcon(icon_manager.get_book_open_text_icon())
        help_button.clicked.connect(self._open_help_dialog)
        h_layout.addWidget(help_button)

        h_layout.addStretch()

        # setting_button = QtWidgets.QPushButton(flat=True)
        # setting_button.setToolTip(i18n.t("app.SETTINGS_OPEN_TOOLTIP"))
        # setting_button.setIcon(icons.get_settings_icon())
        # setting_button.clicked.connect(self._open_setting_dialog)
        # h_layout.addWidget(setting_button)

        return h_layout

    def _create_tool_button_section(self) -> QtWidgets.QWidget:
        """创建工具按钮区域。"""
        tool_button_widget = QtWidgets.QWidget()
        h_layout = QtWidgets.QHBoxLayout(tool_button_widget)

        for tool_name, controller_class in TOOL_NAME_TO_CONTROLLER_MAP.items():
            tool_button = QtWidgets.QPushButton(i18n.t(f"app.{tool_name.name}"))
            tool_button.clicked.connect(
                lambda _, c=controller_class: self._open_tool_controller(c)
            )
            h_layout.addWidget(tool_button)

        return tool_button_widget

    def _open_help_dialog(self) -> None:
        """打开帮助文档对话框。"""
        help_dialog = HelpDocDialog(self)
        help_dialog.exec()

    def _open_readme_dialog(self) -> None:
        """打开自述对话框。"""
        readme_dialog = DocDialog(
            i18n.t("app.README_DIALOG_WINDOW_TITLE"), Files.README, self
        )
        readme_dialog.exec()

    def _open_license_dialog(self) -> None:
        """打开许可证对话框。"""
        license_dialog = DocDialog(
            i18n.t("app.LICENSE_DIALOG_WINDOW_TITLE"), Files.LICENSE, self
        )
        license_dialog.exec()

    def _open_about_dialog(self) -> None:
        """打开关于对话框。"""
        about_dialog = DocDialog(
            i18n.t("app.ABOUT_DIALOG_WINDOW_TITLE"), Files.ABOUT, self
        )
        about_dialog.exec()

    def _open_tool_controller(
        self,
        controller_class: type[BaseWorkerController],
    ) -> None:
        """打开工具控制器。"""
        tool_controller: BaseWorkerController = controller_class(self)
        tool_controller.exec()
