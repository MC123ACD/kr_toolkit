from pathlib import Path
from typing import Callable

from PIL import Image, ImageEnhance, ImageFilter

from kr_toolkit.mvc.worker import BaseSubWorker
from kr_toolkit.packages.logger import log

from ..constants import SizeUnit
from ..dataclasses import ProcessTask
from ..model import Model


class Processor(BaseSubWorker[Model]):
    """图像处理器。"""

    def run(self, tasks: list[ProcessTask]) -> None:
        """处理图像任务。"""
        for task in tasks:
            with Image.open(task.file) as original_image:
                image: Image.Image = original_image.load()
                self.try_stop()
                for process in self._get_processes():
                    image = process(image)
                    self.try_stop()
                task.image = image

            self.progress_stage()

    def _get_processes(self) -> list[Callable[[Image.Image], Image.Image]]:
        return [
            self._set_image_size,
            self._set_image_sharpen,
            self._set_image_brightness,
            self._set_image_flip,
        ]

    def _set_image_size(self, image: Image.Image) -> Image.Image:
        model: Model = self.model
        size = model.size
        match model.size_unit:
            case SizeUnit.PERCENT:
                new_size = (
                    int(image.width * size.width() / 100),
                    int(image.height * size.height() / 100),
                )
            case SizeUnit.PIXELS:
                new_size = size.toTuple()

        log.debug(
            f"缩放: width={image.width} height={image.height} new_width={new_size[0]} new_height={new_size[1]}"
        )
        return image.resize(new_size)

    def _set_image_sharpen(self, image: Image.Image) -> Image.Image:
        model: Model = self.model
        percent: int = model.sharpen_percent
        radius: float = model.sharpen_radius
        threshold: int = model.sharpen_threshold

        if percent == 0 or radius == 0:
            return image

        log.debug(f"锐化: percent={percent}, radius={radius}, threshold={threshold}")
        return image.filter(ImageFilter.UnsharpMask(radius, percent, threshold))

    def _set_image_brightness(self, image: Image.Image) -> Image.Image:
        brightness_factor: float = self.model.brightness
        if brightness_factor == 1:
            return image

        enhancer = ImageEnhance.Brightness(image)
        log.debug(f"亮度: factor={brightness_factor}")
        return enhancer.enhance(brightness_factor)

    def _set_image_flip(self, image: Image.Image) -> Image.Image:
        model: Model = self.model
        flip_horizontal: bool = model.flip_horizontal
        flip_vertical: bool = model.flip_vertical
        flipped_image: Image.Image = image

        if flip_horizontal:
            flipped_image = flipped_image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if flip_vertical:
            flipped_image = flipped_image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)

        log.debug(
            f"镜像: flip_horizontal={flip_horizontal}, flip_vertical={flip_vertical}"
        )
        return flipped_image
