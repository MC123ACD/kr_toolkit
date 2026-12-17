from kr_toolkit.constants.path_constants import IMAGE_SUFFIXES
from kr_toolkit.mvc.worker import BaseSubWorker

from ..dataclasses import ProcessTask
from ..model import Model


class Collector(BaseSubWorker[Model]):
    """图像任务收集器。"""

    def run(self) -> list[ProcessTask]:
        """收集目标目录中的图像文件。"""
        model: Model = self.model
        tasks: list[ProcessTask] = []

        for target_dir in model.target_dirs:
            for item in target_dir.iterdir():
                self.progress_stage()
                if item.suffix not in IMAGE_SUFFIXES:
                    continue

                tasks.append(ProcessTask(file=item))

        return tasks
