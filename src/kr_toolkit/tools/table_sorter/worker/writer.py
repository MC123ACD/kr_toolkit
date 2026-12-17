from pathlib import Path

import luadata

from kr_toolkit.mvc.worker import BaseSubWorker
from kr_toolkit.packages.logger import log

from ..model import Model


class Writer(BaseSubWorker[Model]):
    """表格写入器。"""

    def run(self, output_file: Path, sorted_table: dict) -> None:
        """写入排序后的 Lua 表格。"""
        luadata.write(output_file, sorted_table, indent="\t")
        log.debug(f"保存排序后的 Lua 文件: {output_file.name}")
        self.progress_stage()
