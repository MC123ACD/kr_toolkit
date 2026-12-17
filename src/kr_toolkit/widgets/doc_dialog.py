from pathlib import Path

from PySide6 import QtWidgets

from kr_toolkit.utils.string_utils import from_markdown_file_to_html


class DocDialog(QtWidgets.QDialog):
    """文档对话框窗口。"""

    def __init__(
        self, title: str, doc_file: Path, parent: QtWidgets.QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(900, 500)

        v_layout = QtWidgets.QVBoxLayout(self)
        text_edit = QtWidgets.QTextEdit(self, readOnly=True)
        text_edit.setHtml(from_markdown_file_to_html(doc_file))
        v_layout.addWidget(text_edit)

        button_h_layout = QtWidgets.QHBoxLayout()
        button_h_layout.addStretch()

        close_button = QtWidgets.QPushButton("关闭", self)
        close_button.clicked.connect(self.accept)

        button_h_layout.addWidget(close_button)
        v_layout.addLayout(button_h_layout)
