from contextlib import ExitStack
from pathlib import Path

import luadata
from PIL import Image
from PySide6 import QtCore

from kr_toolkit.packages.logger import log

from ...dataclasses import SplitTask, Sprite
from .base_splitter import BaseSplitter


class LuaAtlasSplitter(BaseSplitter):
    """Lua 图集拆分器。"""

    def run(self, task: SplitTask) -> list[Sprite]:
        sprites: list[Sprite] = []
        atlas_image_caches: dict[Path, Image.Image] = {}

        try:
            lua_data: dict[str, dict] = luadata.read(task.data_file)
        except UnicodeDecodeError as exception:
            self.raise_error(
                exception,
                f"Lua 图集数据 {task.data_file} 编码错误，请确保文件编码为 UTF-8 且已反编译。",
            )
            self.request_stop()

        self.try_stop()

        with ExitStack() as stack:
            for sprite_name, sprite_data in lua_data.items():
                atlas_file: Path = task.atlas_files[sprite_data["a_name"]]

                if not atlas_image_caches.get(atlas_file):
                    log.info(f"加载图集: {atlas_file}")
                    atlas_image = Image.open(atlas_file).convert("RGBA")
                    stack.enter_context(atlas_image)

                    self.try_stop()
                    atlas_image_caches[atlas_file] = atlas_image

                atlas_image: Image.Image = atlas_image_caches[atlas_file]
                trim_rect = QtCore.QRect(*sprite_data["f_quad"])
                original_sprite_image = self._restore_sprite_image_from_trimmed(
                    atlas_image, trim_rect, sprite_data.get("rotated", False)
                )
                self.try_stop()

                trim_margins = QtCore.QMargins(*sprite_data["trim"])
                paste_position = QtCore.QPoint(trim_margins.left(), trim_margins.top())
                result_image = Image.new("RGBA", sprite_data["size"], (0, 0, 0, 0))
                result_image.paste(original_sprite_image, paste_position.toTuple())
                for name in sprite_data["alias"] + [sprite_name]:
                    sprites.append(
                        Sprite(
                            name=name,
                            output_dir_name=task.name,
                            original_image=result_image,
                        )
                    )
                    self.try_stop()

                self.progress_stage()

        return sprites
