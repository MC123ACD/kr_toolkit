import hashlib
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from PIL import Image
from PySide6 import QtCore

from ..dataclasses import SpriteAlias


@dataclass
class LoadTask:
    """加载任务数据类。"""

    index: int
    """精灵索引。"""
    image_file: Path
    """精灵文件路径。"""
    atlas_dir: Path
    """图集目录路径。"""
    hash_key: bytes
    """精灵哈希键值。"""
    sprite_spacing: int
    """精灵间距。"""
    sprite_aliases: list[SpriteAlias]
    """精灵别名列表。"""


from kr_toolkit.mvc.worker import BaseSubWorker
from kr_toolkit.packages.logger import log

from ..dataclasses import Sprite
from ..model import Model


class Collector(BaseSubWorker[Model]):
    """收集器。"""

    def run(
        self, atlas_dir: Path, image_files: list[Path]
    ) -> tuple[list[Sprite], list[Image.Image]]:
        """收集精灵列表。"""
        hash_keys: list[bytes] = self._compute_file_hash_keys(image_files)
        load_tasks: list[LoadTask] = self._get_load_tasks(
            atlas_dir, image_files, hash_keys
        )

        sprites: list[Sprite] = []
        images: list[Image.Image] = []
        with ThreadPoolExecutor() as executor:
            for sprite, trimmed_image in executor.map(
                self._collect_sprite,
                load_tasks,
            ):
                sprites.append(sprite)
                images.append(trimmed_image)
                self.try_stop()

        return sprites, images

    def _compute_file_hash_keys(self, image_files: list[Path]) -> list[bytes]:
        """计算文件哈希键值。"""
        hash_keys: list[bytes] = []
        with ThreadPoolExecutor() as executor:
            for hash_key in executor.map(self._compute_file_hash, image_files):
                hash_keys.append(hash_key)
                self.try_stop()

        return hash_keys

    def _compute_file_hash(self, image_file: Path) -> bytes:
        """计算文件内容的哈希键值。"""
        return hashlib.md5(image_file.read_bytes()).digest()

    def _get_load_tasks(
        self, atlas_dir: Path, image_files: list[Path], hash_keys: list[bytes]
    ) -> list[LoadTask]:
        """获取加载任务列表。"""
        sprite_spacing: int = self.model.sprite_spacing
        hash_to_sprite_aliases_map: dict[bytes, list[SpriteAlias]] = {}
        load_tasks: list[LoadTask] = []
        index: int = 0
        for image_file, hash_key in zip(image_files, hash_keys):
            self.progress_stage()
            if hash_key in hash_to_sprite_aliases_map:
                log.debug(f"跳过相同精灵: {image_file}")
                hash_to_sprite_aliases_map[hash_key].append(
                    SpriteAlias(
                        name=image_file.stem,
                        file=image_file,
                        relative_atlas_dir_path=image_file.relative_to(atlas_dir),
                    )
                )
                continue

            sprite_aliases = hash_to_sprite_aliases_map.setdefault(hash_key, [])
            log.debug(f"加载图像: path={image_file} index={index}")
            load_tasks.append(
                LoadTask(
                    index=index,
                    image_file=image_file,
                    atlas_dir=atlas_dir,
                    hash_key=hash_key,
                    sprite_spacing=sprite_spacing,
                    sprite_aliases=sprite_aliases,
                )
            )
            index += 1
        return load_tasks

    def _collect_sprite(self, task: LoadTask) -> tuple[Sprite, Image.Image]:
        """加载单个精灵图像并裁剪透明边框。"""
        image_file: Path = task.image_file
        with Image.open(image_file) as image:
            trimmed_image, trim_margins = self._trim_image_alpha_border(image)
            image_width: int = image.width
            image_height: int = image.height

        return (
            Sprite(
                index=task.index,
                name=image_file.stem,
                file=image_file,
                relative_atlas_dir_path=image_file.relative_to(task.atlas_dir),
                hash_key=task.hash_key,
                size=QtCore.QSize(trimmed_image.width, trimmed_image.height),
                original_size=QtCore.QSize(image_width, image_height),
                rect=QtCore.QSize(
                    trimmed_image.width + task.sprite_spacing,
                    trimmed_image.height + task.sprite_spacing,
                ),
                trim_margins=trim_margins,
                sprite_aliases=task.sprite_aliases,
            ),
            trimmed_image,
        )

    def _trim_image_alpha_border(
        self, image: Image.Image
    ) -> tuple[Image.Image, QtCore.QMargins]:
        """裁剪图像透明边框。"""
        bbox: tuple[int, int, int, int] = image.getbbox() or (0, 0, 0, 0)
        left, top, right, bottom = bbox
        right = image.width - right
        bottom = image.height - bottom

        new_image: Image.Image = image.crop(bbox)
        trim_margins = QtCore.QMargins(left, top, right, bottom)
        return new_image, trim_margins
