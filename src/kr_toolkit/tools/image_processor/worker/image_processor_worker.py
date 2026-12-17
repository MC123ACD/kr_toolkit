from pathlib import Path

from PIL import Image

from kr_toolkit.mvc.worker import BaseWorker
from kr_toolkit.packages.logger import log

from ..dataclasses import ProcessTask
from ..model import Model
from .collector import Collector
from .processor import Processor
from .saver import Saver


class ImageProcessorWorker(BaseWorker[Model]):
    """图像处理器工作器。"""

    def on_run(self) -> None:
        target_dirs = self.model.target_dirs
        self.start(len(target_dirs))

        for dir in target_dirs:
            with self.item_processer(dir.stem):
                self._process_dir(dir)

    def _process_dir(self, dir: str) -> None:
        """处理并保存单个图像目录。"""
        with self.stage_processer(1):
            tasks: list[ProcessTask] = self.set_sub_worker(Collector()).run(dir)

        with self.stage_processer(1):
            self.set_sub_worker(Processor()).run(tasks)

        with self.stage_processer(1):
            self.set_sub_worker(Saver()).run(tasks, dir.name)
