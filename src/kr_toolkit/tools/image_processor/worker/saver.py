from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from kr_toolkit.mvc.worker import BaseSubWorker
from kr_toolkit.packages.logger import log

from ..dataclasses import ProcessTask
from ..model import Model


class Saver(BaseSubWorker[Model]):
    """图像保存器。"""

    def run(self, tasks: list[ProcessTask], output_dir_name: str) -> None:
        """保存处理后的图像。"""
        output_dir = self.model.output_dir / output_dir_name
        output_dir.mkdir(exist_ok=True)

        with ThreadPoolExecutor() as executor:
            for _ in executor.map(
                lambda task: self._save_image(task, output_dir), tasks
            ):
                self.progress_stage()

    def _save_image(self, task: ProcessTask, output_dir: Path) -> None:
        """保存单个处理后的图像。"""
        output_file = output_dir / task.file.name
        task.image.save(output_file)
        log.debug(f"保存图像: {output_file}")
