import subprocess
from pathlib import Path

from PIL import Image, ImageDraw
from PySide6 import QtCore

from kr_toolkit.constants.path_constants import BIN_DIR, ImageSuffix
from kr_toolkit.mvc.worker import BaseSubWorker
from kr_toolkit.packages.logger import log
from kr_toolkit.utils.common_utils import align_up

from ..constants import (
    ASTC_BLOCK_SIZE_TO_ARG_MAP,
    ASTC_QUALITY_TO_ARG_MAP,
    BC_OUTPUT_FORMAT_TO_ARG_MAP,
    OutputFormat,
)
from ..dataclasses import AtlasDataBundle
from ..model import Model


class Saver(BaseSubWorker[Model]):
    """保存器。"""

    def run(
        self, atlas_data_bundle: AtlasDataBundle, images: list[Image.Image]
    ) -> None:
        """保存图集。"""
        model: Model = self.model
        for atlas_data in atlas_data_bundle.atlas_data_list:
            output_png_file: Path = model.output_dir / f"{atlas_data.name}.png"

            with Image.new(
                "RGBA", model.atlas_max_size.toTuple(), (0, 0, 0, 0)
            ) as atlas:
                for sprite in atlas_data.sprites:
                    atlas.paste(images[sprite.index], sprite.position.toTuple())

                trimmed_atlas, new_size, trim_margins = self._trim_atlas_alpha_border(
                    atlas
                )

            if model.atlas_add_white_rect:
                draw = ImageDraw.Draw(trimmed_atlas)
                draw.rectangle(
                    (0, 0, 2, 2),
                    (255, 255, 255, 255),
                    None,
                )
            trimmed_atlas.save(output_png_file)
            self.try_stop()

            if model.output_format != OutputFormat.PNG:
                log.info(f"保存临时 PNG 图集: path={output_png_file} size={new_size}")
                self._compress_atlas(output_png_file, atlas_data.output_suffix)
                self.try_stop()
            else:
                log.info(f"保存 PNG 图集: path={output_png_file} size={new_size}")

            atlas_data.size = new_size
            atlas_data.trim_margins = trim_margins
            self.progress_stage()

    def _trim_atlas_alpha_border(
        self, atlas: Image.Image
    ) -> tuple[Image.Image, QtCore.QSize, QtCore.QMargins]:
        """裁剪图集透明边框。"""
        left, top, right, bottom = atlas.getbbox()
        # 避免裁剪掉边框
        atlas_border: int = self.model.atlas_border
        left -= atlas_border
        top -= atlas_border
        # 对齐到 4 的倍数，避免无法块压缩
        right = self._pad_right_aligned(right, atlas_border)
        bottom = self._pad_right_aligned(bottom, atlas_border)

        trimmed_atlas = atlas.crop((left, top, right, bottom))
        trim_margins = QtCore.QMargins(
            left, top, atlas.width - right, atlas.height - bottom
        )
        new_size = QtCore.QSize(trimmed_atlas.width, trimmed_atlas.height)
        return trimmed_atlas, new_size, trim_margins

    def _pad_right_aligned(self, edge: int, margin: int) -> int:
        """先对齐 `edge` 然后在右侧补 `margin`，并把补后的部分也对齐。"""
        aligned_edge: int = align_up(edge)
        extra: int = margin + aligned_edge - edge
        return aligned_edge + align_up(extra)

    def _compress_atlas(self, png_file: Path, output_suffix: ImageSuffix):
        """压缩图集。"""
        model: Model = self.model
        output_format: OutputFormat = model.output_format
        if output_suffix == ImageSuffix.DDS:
            subprocess.run(
                [
                    BIN_DIR / "texconv.exe",
                    "-f",  # 替换已存在的文件
                    BC_OUTPUT_FORMAT_TO_ARG_MAP[output_format],  # 输出格式
                    "-y",  # 覆盖已存在的文件
                    "-o",  # 输出目录
                    model.output_dir,  # 输出目录
                    png_file,  # 输入文件
                ],
                capture_output=True,
                text=True,
            )
        elif output_suffix == ImageSuffix.ASTC:
            subprocess.run(
                [
                    BIN_DIR / "astcenc-avx2.exe",
                    "-cl",  # 线性 LDR 色彩
                    png_file,  # 输入文件
                    png_file.with_suffix(ImageSuffix.ASTC),  # 输出文件
                    ASTC_BLOCK_SIZE_TO_ARG_MAP[model.astc_block_size],  # 块大小
                    f"-{ASTC_QUALITY_TO_ARG_MAP[model.astc_quality]}",  # 质量
                ],
                capture_output=True,
                text=True,
            )

        log.info(
            f"保存压缩后的图集: path={png_file.with_suffix(output_suffix)} format={output_format.name}"
        )
        if model.delete_temporary_png:
            log.info(f"删除临时 PNG 文件: {png_file}")
            png_file.unlink()
