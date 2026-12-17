from pathlib import Path

import i18n
from PySide6 import QtWidgets

from kr_toolkit.constants.common_constants import ToolName
from kr_toolkit.constants.path_constants import SRC_DIR
from kr_toolkit.utils.string_utils import from_markdown_file_to_html


class HelpDocDialog(QtWidgets.QDialog):
    """帮助文档对话框窗口。"""

    doc_files: list[Path]
    """文档文件路径列表。"""
    initialized_tab_indexes: set[int]
    """已初始化的选项卡索引。"""

    def __init__(self, parent: QtWidgets.QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("帮助文档")
        self.resize(900, 500)

        self.doc_files = []
        self.initialized_tab_indexes = set()

        v_layout = QtWidgets.QVBoxLayout(self)

        self.tab_widget = QtWidgets.QTabWidget(self)
        for tool_name in ToolName:
            self.doc_files.append(SRC_DIR / "docs" / f"{tool_name}.md")
            tab = QtWidgets.QWidget(self.tab_widget)
            self.tab_widget.addTab(tab, i18n.t(tool_name.name))

        self._show_help_doc(0)
        self.tab_widget.currentChanged.connect(self._show_help_doc)
        v_layout.addWidget(self.tab_widget)

        button_h_layout = QtWidgets.QHBoxLayout()
        button_h_layout.addStretch()

        close_button = QtWidgets.QPushButton("关闭", self)
        close_button.clicked.connect(self.accept)

        button_h_layout.addWidget(close_button)
        v_layout.addLayout(button_h_layout)

    def _show_help_doc(self, index: int) -> None:
        """显示帮助文档。"""
        if index in self.initialized_tab_indexes:
            return

        self.initialized_tab_indexes.add(index)

        tab: QtWidgets.QWidget | None = self.tab_widget.widget(index)
        if tab is None:
            return

        v_layout = QtWidgets.QVBoxLayout(tab)
        text_edit = QtWidgets.QTextEdit(tab, readOnly=True)

        doc_file: Path = self.doc_files[index]
        text_edit.setHtml(from_markdown_file_to_html(doc_file))

        v_layout.addWidget(text_edit)
