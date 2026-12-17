import plistlib
import re
from pathlib import Path
from typing import Any

from PIL import Image
from PySide6 import QtCore

from kr_toolkit.constants.common_constants import FIND_NUMBER_REGEX
from kr_toolkit.packages.logger import log

from ...dataclasses import SplitTask, Sprite
from .base_splitter import BaseSplitter


class PlistAtlasSplitter(BaseSplitter):
    """Plist 图集拆分器。"""

    def run(self, task: SplitTask) -> list[Sprite]:
        with open(task.data_file, "rb") as file:
            plist_data: dict = plistlib.load(file)
        self.try_stop()

        sprites: list[Sprite] = []
        metadata: dict[str, Any] = plist_data["metadata"]
        atlas_file: Path = task.atlas_files[metadata["textureFileName"]]
        with Image.open(atlas_file).convert("RGBA") as atlas_image:
            self.try_stop()

            log.info(f"加载图集: {atlas_file}")

            frames: dict[str, dict] = plist_data["frames"]
            for sprite_name, sprite_data in frames.items():
                # Cocos2d-x 的数组格式为字符串 "{x, y}" ，需要解析为列表
                trim_rect = QtCore.QRect(
                    *self._parse_plist_str_array(sprite_data["textureRect"])
                )
                original_sprite_image = self._restore_sprite_image_from_trimmed(
                    atlas_image, trim_rect, sprite_data["textureRotated"]
                )

                offset = QtCore.QPoint(
                    *self._parse_plist_str_array(sprite_data["spriteOffset"])
                )
                source_sprite_size = QtCore.QSize(
                    *self._parse_plist_str_array(sprite_data["spriteSourceSize"])
                )
                paste_position = QtCore.QPoint(
                    int(
                        (source_sprite_size.width() - trim_rect.width()) / 2
                        + offset.x()
                    ),
                    int(
                        (source_sprite_size.height() - trim_rect.height()) / 2
                        - offset.y()
                    ),
                )
                result_image = Image.new(
                    "RGBA", source_sprite_size.toTuple(), (0, 0, 0, 0)
                )
                result_image.paste(original_sprite_image, paste_position.toTuple())

                # Cocos2d-x 图集精灵名中包含扩展名，需要移除
                sprites.append(
                    Sprite(
                        name=sprite_name.replace(".png", ""),
                        original_image=result_image,
                        output_dir_name=task.name,
                    )
                )
                self.progress_stage()

        return sprites

    def _parse_plist_str_array(self, plist_str: str) -> tuple[float, ...]:
        """
        解析 plist 字符串中的数组

        Example:
        ```
            >>> parse_plist_str_array("{1.0, 2.0}")
            [1.0, 2.0]
            >>> parse_plist_str_array("{{1.0, 2.0}, {3.0, 4.0 }}")
            [1.0, 2.0, 3.0, 4.0]
        ```
        """
        return (float(n) for n in re.findall(FIND_NUMBER_REGEX, plist_str))
