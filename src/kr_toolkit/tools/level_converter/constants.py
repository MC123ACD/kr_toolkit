from enum import IntEnum, StrEnum


class LevelMode(StrEnum):
    """关卡波次模式。"""

    CAMPAIGN = "campaign"
    """关卡波次模式: 战役模式。"""
    HEROIC = "heroic"
    """关卡波次模式: 英雄模式。"""
    IRON = "iron"
    """关卡波次模式: 钢铁模式。"""


class OutputFormat(IntEnum):
    """输出格式。"""

    KR123 = 0
    """输出格式: 123 代模式输出格式。"""
    KR5 = 1
    """输出格式: 5 代模式输出格式，双英雄。"""
    KR6 = 2
    """输出格式: 6 代模式输出格式，双英雄。"""


OUTPUTFORMAT_TO_STR: dict[OutputFormat, str] = {
    OutputFormat.KR123: "kr123",
    OutputFormat.KR5: "kr5",
    OutputFormat.KR6: "kr6",
}
"""输出格式到字符串的映射。"""
