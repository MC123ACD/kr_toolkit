from pathlib import Path

from kr_toolkit.mvc.worker import BaseWorker
from kr_toolkit.packages.logger import log

from ..model import Model
from .sorter import Sorter
from .writer import Writer


class TableSorterWorker(BaseWorker[Model]):
    """表格排序器工作器。"""

    def on_run(self) -> None:
        target_files: list[Path] = self.model.target_files
        self.start(len(target_files))

        for file in target_files:
            log.debug(f"> 排序表格...: {file}")
            with self.item_processer(file.stem):
                self._process_file(file)
            log.debug(f"排序表格完毕: {file}")

    def _process_file(self, file: Path) -> None:
        """排序并写入单个 Lua 文件。"""
        with self.stage_processer(1):
            sorted_table: dict = self.set_sub_worker(Sorter()).run(file)

        output_file: Path = self.model.output_dir / file.name
        with self.stage_processer(1):
            self.set_sub_worker(Writer()).run(output_file, sorted_table)
