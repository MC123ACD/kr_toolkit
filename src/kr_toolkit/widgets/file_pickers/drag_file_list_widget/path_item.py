from pathlib import Path

from PySide6 import QtCore, QtWidgets

import kr_toolkit.packages.icon_manager as icon_manager


class PathItem(QtWidgets.QListWidgetItem):
    """路径列表项。"""

    remove_button: QtWidgets.QPushButton
    """移除按钮。"""

    def __init__(
        self, path: Path, list_widget: QtWidgets.QListWidget | None = None
    ) -> None:
        str_path = str(path)
        super().__init__(str_path, list_widget)
        self.setData(QtCore.Qt.ItemDataRole.UserRole, path)
        self.setToolTip(str_path)

        item_widget = QtWidgets.QWidget()
        h_layout = QtWidgets.QHBoxLayout(item_widget)
        h_layout.addStretch()

        self.remove_button = QtWidgets.QPushButton(flat=True)
        self.remove_button.setIcon(icon_manager.get_x_icon())
        h_layout.addWidget(self.remove_button)

        list_widget.setItemWidget(self, item_widget)
