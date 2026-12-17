from pathlib import Path

from kr_toolkit.mvc.worker import BaseWorker

from ..dataclasses import ImageData
from ..model import Model
from .collector import Collector
from .merger import Merger
from .saver import Saver


class ImageMergerWorker(BaseWorker[Model]):
    """图像合并器工作器。"""

    def on_run(self) -> None:
        target_dirs = self.model.target_dirs
        self.start(len(target_dirs))

        for target_dir in target_dirs:
            with self.item_processer(target_dir.name):
                self._process_task(target_dir)

    def _process_task(self, target_dir: Path) -> None:
        """合并并保存单张图像。"""
        subdirs = target_dir.iterdir()
        with self.stage_processer(len(subdirs)):
            image_data_groups: list[list[ImageData]] = self.set_sub_worker(
                Collector()
            ).run(subdirs)

        with self.stage_processer(len(image_data_groups)):
            result_image_data_list: list[ImageData] = self.set_sub_worker(Merger()).run(
                image_data_groups
            )

        with self.stage_processer(len(result_image_data_list)):
            self.set_sub_worker(Saver()).run(result_image_data_list, target_dir.name)
