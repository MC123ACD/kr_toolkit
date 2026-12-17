from pathlib import Path

from kr_toolkit.constants.path_constants import IMAGE_SUFFIXES
from kr_toolkit.mvc.worker import BaseWorker
from kr_toolkit.packages.logger import log

from ..dataclasses import AtlasDataBundle
from ..model import Model
from .colletcor import Collector
from .packer import Packer
from .saver import Saver
from .writer import Writer


class AtlasPackerWorker(BaseWorker[Model]):
    def on_run(self) -> None:
        target_atlas_dirs: list[Path] = self.model.target_dirs
        self.start(len(target_atlas_dirs))

        for atlas_dir in target_atlas_dirs:
            with self.item_processer(atlas_dir.stem):
                self._process_dir(atlas_dir)

    def _process_dir(self, atlas_dir: Path) -> None:
        """处理目录。"""
        image_files: list[Path] = [
            item for item in atlas_dir.rglob("*") if item.suffix in IMAGE_SUFFIXES
        ]
        if not image_files:
            log.warning(f"没有有效图像文件: dir={atlas_dir}")
            return

        with self.stage_processer(len(image_files)):
            sprites, images = self.set_sub_worker(Collector()).run(
                atlas_dir, image_files
            )

        with self.stage_processer(len(sprites)):
            atlas_data_bundle = self.set_sub_worker(Packer()).run(
                atlas_dir.stem, sprites, images
            )

        with self.stage_processer(len(atlas_data_bundle.atlas_data_list)):
            self.set_sub_worker(Saver()).run(atlas_data_bundle, images)

        with self.stage_processer(1):
            self.set_sub_worker(Writer()).run(atlas_data_bundle)
