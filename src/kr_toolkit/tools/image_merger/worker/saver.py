from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

from kr_toolkit.mvc.worker import BaseSubWorker
from kr_toolkit.packages.logger import log

from ..dataclasses import ImageData
from ..model import Model


class Saver(BaseSubWorker[Model]):
    """合并图像保存器。"""

    def run(
        self, result_image_data_list: list[ImageData], output_dir_name: str
    ) -> None:
        """保存合并后的图像。"""
        output_dir = self.model.output_dir / output_dir_name
        output_dir.mkdir(exist_ok=True)

        with ThreadPoolExecutor() as executor:
            for _ in executor.map(
                lambda image_data: self._save_image(image_data, output_dir),
                result_image_data_list,
            ):
                self.progress_stage()

    def _save_image(self, image_data: ImageData, output_dir: Path) -> None:
        """保存单个合并后的图像。"""
        output_file = output_dir / image_data.file.name
        image_data.image.save(output_file)
        log.debug(f"保存图像: {output_file}")
