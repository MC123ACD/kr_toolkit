from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

from kr_toolkit.constants.path_constants import IMAGE_SUFFIXES
from kr_toolkit.mvc.worker import BaseSubWorker

from ..dataclasses import ImageData
from ..model import Model


class Collector(BaseSubWorker[Model]):
    """图像合并任务收集器。"""

    def run(self, dirs: list[Path]) -> list[list[ImageData]]:
        """按底图文件收集对应的叠加图像。"""
        image_data_groups: list[list[ImageData]] = []
        for subdir in dirs:
            image_files = sorted(
                (
                    file
                    for file in subdir.iterdir()
                    if file.is_file() and file.suffix.lower() in IMAGE_SUFFIXES
                ),
                key=lambda file: file.name,
            )
            self.try_stop()
            if not image_files:
                self.raise_warning(f"目录中没有可合并的图像: {subdir}")
                continue

            images: list[ImageData] = []
            with ThreadPoolExecutor() as executor:
                for image_data in executor.map(
                    lambda file: self._open_image(file), image_files
                ):
                    self.progress_stage()
                    images.append(image_data)

            image_data_groups.append(images)

        if len(image_data_groups) < 2:
            self.raise_error("至少需要两个目录来合并图像")
            return None

        return image_data_groups

    def _open_image(self, file: Path) -> ImageData:
        """打开图像文件。"""
        with Image.open(file) as image:
            return ImageData(file=file, image=image.convert("RGBA"))
