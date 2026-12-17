from pathlib import Path

from PySide6 import QtWidgets


class BaseFilePicker(QtWidgets.QGroupBox):
    """文件选择器基类。"""

    _is_dir_mode: bool
    """是否为目录模式。"""
    _filter: str
    """文件筛选通配符。"""

    def __init__(
        self,
        parent: QtWidgets.QWidget | None = None,
        is_dir_mode: bool = False,
        filter: str = "*",
    ) -> None:
        super().__init__(parent)

        self._is_dir_mode = is_dir_mode
        self._filter = filter

    def on_browsed(self, paths: list[Path]) -> None:
        """打开文件选择对话框后调用的回调方法。"""
        ...

    def _browse_file(self) -> None:
        """打开文件选择对话框。"""
        paths: list[Path] = []
        if self._is_dir_mode:
            dir: str = QtWidgets.QFileDialog.getExistingDirectory(self, "选择目录")
            if dir:
                paths.append(Path(dir))
        else:
            files, _ = QtWidgets.QFileDialog.getOpenFileNames(
                self, "选择文件", filter=self._filter
            )
            paths.extend([Path(file) for file in list(files)])

        self.on_browsed(paths)
