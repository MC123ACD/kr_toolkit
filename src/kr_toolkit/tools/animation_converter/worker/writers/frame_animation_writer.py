from dataclasses import asdict
from pathlib import Path

from kr_toolkit.packages.logger import log
from kr_toolkit.packages.template_manager import get_frame_animation_data_template

from ...dataclasses import AnimationData
from .base_writer import BaseWriter


class FrameAnimationWriter(BaseWriter):
    """帧动画数据写入器基类。"""

    def run(self, animation_data: AnimationData, stem_name: str) -> None:
        """将转换后的帧动画数据写入 Lua 文件。"""
        lua_content: str = get_frame_animation_data_template().render(
            asdict(animation_data)
        )
        self.write(
            lua_content=lua_content,
            stem_name=stem_name,
            output_dir_name="animations",
            data_name="帧动画数据",
        )
