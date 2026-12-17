from abc import abstractmethod
from pathlib import Path

from PIL import Image
from PySide6 import QtCore

from kr_toolkit.mvc.worker import BaseSubWorker
from kr_toolkit.packages.logger import log

from ...dataclasses import SplitTask, Sprite
from ...model import Model


class BaseSplitter(BaseSubWorker[Model]):
    """图集拆分器基类。"""

    @abstractmethod
    def run(self, task: SplitTask) -> list[Sprite]:
        """拆分图集。"""
        ...

    def _restore_sprite_image_from_trimmed(
        self, atlas_image: Image.Image, trim_rect: QtCore.QRect, rotated: bool
    ) -> Image.Image:
        """从裁剪后的图像中恢复原始精灵图像。"""
        width: int = trim_rect.width()
        height: int = trim_rect.height()
        crop_rect = QtCore.QRect(trim_rect.x(), trim_rect.y(), width, height)
        if rotated:
            crop_rect.setWidth(height)
            crop_rect.setHeight(width)

        # QRect 右下角为闭区间，需要特殊处理
        original_sprite_image: Image.Image = atlas_image.crop(
            (
                crop_rect.x(),
                crop_rect.y(),
                crop_rect.x() + crop_rect.width(),
                crop_rect.y() + crop_rect.height(),
            )
        )
        if rotated:
            original_sprite_image = original_sprite_image.transpose(
                Image.Transpose.ROTATE_90
            )

        return original_sprite_image
