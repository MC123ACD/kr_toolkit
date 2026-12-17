from pathlib import Path

import luadata

from kr_toolkit.mvc.worker import BaseSubWorker

from ..model import Model


class Sorter(BaseSubWorker[Model]):
    """表格排序器。"""

    def run(self, file: Path) -> dict:
        """读取 Lua 文件并按顶层键排序。"""
        try:
            lua_data: dict = luadata.read(file)
        except UnicodeDecodeError as exception:
            self.raise_error(
                exception,
                f"Lua 文件 {file} 编码错误，请确保文件编码为 UTF-8 且已反编译。",
            )
            return
        self.try_stop()

        sorted_table: dict = {key: lua_data[key] for key in sorted(lua_data.keys())}
        self.progress_stage()
        return sorted_table
