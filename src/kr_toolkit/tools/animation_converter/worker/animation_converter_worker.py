import plistlib
from pathlib import Path

from kr_toolkit.mvc.worker import BaseWorker
from kr_toolkit.packages.logger import log

from ..dataclasses import AnimationData, ExoskeletonData
from ..model import Model
from .converters.exoskeleton_animation_converter import ExoskeletonAnimationConverter
from .converters.frame_animation_converter import FrameAnimationConverter
from .writers.exoskeleton_animation_writer import ExoskeletonAnimationWriter
from .writers.frame_animation_writer import FrameAnimationWriter


class AnimationConverterWorker(BaseWorker[Model]):
    """动画转换器工作器。"""

    def on_run(self) -> None:
        target_files: list[Path] = self.model.target_files
        self.start(len(target_files))

        for file in target_files:
            log.debug(f"> 开始转换动画数据...: {file}")
            with self.item_processer(file.stem):
                self._process_file(file)
            log.info(f"动画数据转换完毕: {file}")

    def _process_file(self, file: Path) -> None:
        """转换并写入单个动画文件。"""
        with open(file, "rb") as f:
            plist_data: dict = plistlib.load(f)
        self.try_stop()

        if isinstance(plist_data["animations"], list):
            self._convert_exoskeleton_animation(file, plist_data)
        else:
            self._convert_frames_animation(file, plist_data)

    def _convert_exoskeleton_animation(self, file: Path, plist_data: dict) -> None:
        """转换骨骼动画数据。"""
        with self.stage_processer(1):
            animation_data: ExoskeletonData = self.set_sub_worker(
                ExoskeletonAnimationConverter()
            ).run(plist_data)

        with self.stage_processer(1):
            self.set_sub_worker(ExoskeletonAnimationWriter()).run(
                animation_data, file.stem
            )

    def _convert_frames_animation(self, file: Path, plist_data: dict) -> None:
        """转换帧动画数据。"""
        with self.stage_processer(1):
            animation_data: AnimationData = self.set_sub_worker(
                FrameAnimationConverter()
            ).run(plist_data)

        with self.stage_processer(1):
            self.set_sub_worker(FrameAnimationWriter()).run(animation_data, file.stem)
