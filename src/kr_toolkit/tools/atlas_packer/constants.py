from enum import IntEnum, StrEnum

from kr_toolkit.constants.path_constants import ImageSuffix


class OutputFormat(IntEnum):
    """输出格式枚举。"""

    PNG = 0
    """输出格式: png 格式。"""
    BC3 = 1
    """输出格式: bc3 格式。"""
    BC7 = 2
    """输出格式: bc7 格式。"""
    ASTC = 3
    """输出格式: astc 格式。"""


class ASTCQuality(IntEnum):
    """ASTC 格式质量枚举。"""

    LOWEST = 0
    """输出质量: 最低质量。"""
    LOW = 1
    """输出质量: 低质量。"""
    MEDIUM = 2
    """输出质量: 中质量。"""
    HIGH = 3
    """输出质量: 高质量。"""
    VERY_HIGH = 4
    """输出质量: 非常高质量。"""
    HIGHEST = 5
    """输出质量: 最高质量。"""


class ASTCBlockSize(IntEnum):
    """ASTC 格式块大小枚举。"""

    _4X4 = 0
    """块大小: 4x4 块大小。"""
    _5X5 = 1
    """块大小: 5x5 块大小。"""
    _6X6 = 2
    """块大小: 6x6 块大小。"""
    _8X8 = 3
    """块大小: 8x8 块大小。"""
    _10X10 = 4
    """块大小: 10x10 块大小。"""
    _12X12 = 5
    """块大小: 12x12 块大小。"""


class OutputNameFormat(StrEnum):
    """输出名称格式。"""

    HYPHEN = "{name}-{index}"
    """默认输出名称格式。"""
    UNDERSCORE = "{name}_{index:02d}"
    """输出名称格式。"""


BC_OUTPUT_FORMAT_TO_ARG_MAP: dict[OutputFormat, str] = {
    OutputFormat.BC3: "BC3_UNORM",
    OutputFormat.BC7: "BC7_UNORM",
}
"""BC 格式输出格式枚举命令行参数映射。"""


ASTC_QUALITY_TO_ARG_MAP: dict[ASTCQuality, str] = {
    ASTCQuality.LOWEST: "fastest",
    ASTCQuality.LOW: "fast",
    ASTCQuality.MEDIUM: "medium",
    ASTCQuality.HIGH: "thorough",
    ASTCQuality.VERY_HIGH: "verythorough",
    ASTCQuality.HIGHEST: "exhaustive",
}
"""ASTC 格式质量枚举命令行参数映射。"""
ASTC_BLOCK_SIZE_TO_ARG_MAP: dict[ASTCBlockSize, str] = {
    ASTCBlockSize._4X4: "4x4",
    ASTCBlockSize._5X5: "5x5",
    ASTCBlockSize._6X6: "6x6",
    ASTCBlockSize._8X8: "8x8",
    ASTCBlockSize._10X10: "10x10",
    ASTCBlockSize._12X12: "12x12",
}
"""ASTC 格式块大小枚举命令行参数映射。"""

OUTPUT_SUFFIXES: dict[OutputFormat, ImageSuffix] = {
    OutputFormat.PNG: ImageSuffix.PNG,
    OutputFormat.BC3: ImageSuffix.DDS,
    OutputFormat.BC7: ImageSuffix.DDS,
    OutputFormat.ASTC: ImageSuffix.ASTC,
}
"""输出格式对应的文件后缀。"""
