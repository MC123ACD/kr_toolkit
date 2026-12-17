import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from kr_toolkit.mvc.worker import BaseSubWorker
from kr_toolkit.packages.logger import log

from ..dataclasses import Sprite
from ..model import Model


class Saver(BaseSubWorker[Model]):
    """图集保存器基类。"""

    def run(self, sprites: list[Sprite]) -> None:
        """保存图片到指定路径。"""
        with ThreadPoolExecutor() as executor:
            for _ in executor.map(self._save_sprite, sprites):
                self.progress_stage()

    def _save_sprite(self, sprite: Sprite) -> None:
        """保存单个精灵图像。"""
        model: Model = self.model
        category: str = (
            re.sub(r"_\d+$", "", sprite.name)
            if model.output_categorized_sprite
            else "."
        )
        output_dir: Path = model.output_dir / sprite.output_dir_name / category
        output_dir.mkdir(exist_ok=True, parents=True)

        output_file: Path = output_dir / f"{sprite.name}.png"
        sprite.original_image.save(output_file)
        log.debug(f"保存精灵: {output_file}")
