"""通用工具函数模块。"""

import sys


def is_packaged() -> bool:
    """检查当前程序是否为打包后的程序。"""
    return getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS")


def clamp(
    value: int | float, min_value: int | float, max_value: int | float
) -> int | float:
    """
    将数值限制在指定范围内
    """
    return max(min_value, min(value, max_value))


def align_up(value: int | float, multiple_of: int = 4) -> int | float:
    """
    将数值向上对齐到指定的倍数。

    Example:
    ```
        >>> align_up(10)
        12
        >>> align_up(10, 5)
        15
    ```
    """
    return value + (-value % multiple_of)
