from PIL import Image
from PySide6 import QtCore
from rectpack import SkylineBl, newPacker

from kr_toolkit.constants.path_constants import ImageSuffix
from kr_toolkit.mvc.worker import BaseSubWorker
from kr_toolkit.packages.logger import log

from ..constants import OUTPUT_SUFFIXES
from ..dataclasses import AtlasData, AtlasDataBundle, Sprite
from ..model import Model


class Packer(BaseSubWorker[Model]):
    """打包器。"""

    def run(
        self, atlas_name: str, sprites: list[Sprite], images: list[Image.Image]
    ) -> AtlasDataBundle:
        """打包图集。"""
        atlas_data_bundle = AtlasDataBundle(name=atlas_name)
        remaining_sprites: list[Sprite] = sprites
        model: Model = self.model

        index: int = 1
        while True:
            atlas_name: str = model.output_name_format.format(
                name=atlas_name, index=index
            )
            log.debug(f"打包图集: {atlas_name}")

            packed_sprites: list[Sprite] = self._pack_sprites(
                sprites, remaining_sprites, images
            )
            output_suffix: ImageSuffix = OUTPUT_SUFFIXES[model.output_format]
            atlas_data_bundle.atlas_data_list.append(
                AtlasData(
                    name=atlas_name,
                    filename=f"{atlas_name}{output_suffix}",
                    output_suffix=output_suffix,
                    sprites=packed_sprites,
                )
            )

            packed_indexes: set[int] = {sprite.index for sprite in packed_sprites}
            remaining_sprites = [
                sprite
                for sprite in remaining_sprites
                if sprite.index not in packed_indexes
            ]
            if not remaining_sprites:
                break

            log.info(f"准备下一轮打包: remaining_sprites_len={len(remaining_sprites)}")
            index += 1

            self.try_stop()

        return atlas_data_bundle

    def _pack_sprites(
        self,
        sprites: list[Sprite],
        remaining_sprites: list[Sprite],
        images: list[Image.Image],
    ) -> list[Sprite]:
        """打包精灵。"""
        model: Model = self.model
        atlas_border: int = model.atlas_border

        max_rect_packer = newPacker(
            pack_algo=SkylineBl, rotation=model.sprite_can_rotate
        )
        max_rect_packer.add_bin(
            model.atlas_max_size.width() - atlas_border * 2,
            model.atlas_max_size.height() - atlas_border * 2,
        )
        for sprite in remaining_sprites:
            rect: QtCore.QSize = sprite.rect
            max_rect_packer.add_rect(rect.width(), rect.height(), sprite.index)
        max_rect_packer.pack()

        packed_sprites: list[Sprite] = []
        for _, x, y, width, _, rid in max_rect_packer.rect_list():
            sprite: Sprite = sprites[rid]
            sprite_index: int = sprite.index
            # 由于打包时不考虑边框，精灵位置需要加上边框
            sprite.position = QtCore.QPoint(x + atlas_border, y + atlas_border)
            sprite.rotated = sprite.size.width() != width - model.sprite_spacing
            if sprite.rotated:
                images[sprite_index] = images[sprite_index].transpose(
                    Image.Transpose.ROTATE_270
                )
            packed_sprites.append(sprite)
            self.progress_stage()

        packed_sprites.sort(key=lambda s: s.name)
        return packed_sprites
