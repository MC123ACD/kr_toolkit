"""Lua 工具函数模块。"""

from typing import Any

from .string_utils import is_simple_key


def key_to_lua(key: str) -> str:
    """
    将键转换为 Lua 中的键。

    转换规则:
        1. 简单键 → "key"
        2. 复杂键 → "['key']"
    """
    return key if is_simple_key(key) else f'["{key}"]'


def value_to_lua(value: Any) -> str:
    """
    将值转换为 Lua 中的值。

    转换规则:
        1. None → "nil"
        2. 布尔值 → "true" 或 "false"
        3. 字符串 → "..."
        4. 其他类型值 → "..."
    """
    match value:
        case None:
            return "nil"
        case bool():
            return str(value).lower()
        case str():
            return value
        case _:
            return str(value)
