"""通用常量模块。"""

import re
from enum import StrEnum


class ToolName(StrEnum):
    """工具名称枚举。"""

    ANIMATION_CONVERTER = "animation_converter"
    """工具名称: 动画转换器。"""
    ATLAS_PACKER = "atlas_packer"
    """工具名称: 图集打包器。"""
    ATLAS_SPLITTER = "atlas_splitter"
    """工具名称: 图集拆分器。"""
    DECOMPILER = "decompiler"
    """工具名称: 反编译器。"""
    IMAGE_MEASURER = "image_measurer"
    """工具名称: 图像测量器。"""
    IMAGE_MERGER = "image_merger"
    """工具名称: 图像合并器。"""
    IMAGE_PROCESSOR = "image_processor"
    """工具名称: 图像处理器。"""
    LEVEL_CONVERTER = "level_converter"
    """工具名称: 关卡转换器。"""
    RENAMER = "renamer"
    """工具名称: 重命名器。"""
    TABLE_SORTER = "table_sorter"
    """工具名称: 表格排序器。"""
    WAVE_EDITOR = "wave_editor"
    """工具名称: 波次编辑器。"""


from typing import Final

APP_NAME: Final[str] = "kr_toolkit"
"""应用名称。"""

FIND_NUMBER_REGEX: re.Pattern[str] = re.compile(r"[-+]?\d*\.?\d+")
"""正则表达式，用于从字符串中提取数字（包括整数、小数和带符号的数字）"""

INT_MAX: Final[int] = 2**31 - 1
"""整数最大值"""
