"""字符串工具函数模块。"""

import fnmatch
import re
from pathlib import Path

import markdown


def is_simple_key(key: str) -> bool:
    """
    检查字符串是否为简单的标识符（符合编程语言变量命名规范）

    简单标识符的规则:
        1. 非空字符。
        2. 第一个字符非数字。
        3. 只包含字母、数字和下划线。
    """
    if not key:
        return False

    if key[0].isdigit():
        return False

    return all(c.isalnum() or c == "_" for c in key)


def to_snake_case(stem: str) -> str:
    """
    将各种命名风格转换为蛇形命名。

    Example:
    ```
        >>> to_snake_case("camelCase")
        'camel_case'
        >>> to_snake_case("PascalCase")
        'pascal_case'
        >>> to_snake_case("kebab-case")
        'kebab_case'
    ```
    """
    # 1. 将空格、连字符、点号（不包括扩展名的点）替换为下划线
    s = re.sub(r"[\s\-\.]+", "_", stem)

    # 2. 在大小写边界插入下划线（处理驼峰）
    s = re.sub(r"(?<=[a-z])(?=[A-Z])", "_", s)
    s = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", "_", s)

    # 3. 下划线去重、去首尾
    s = re.sub(r"_+", "_", s)
    s = s.strip("_")

    return s.lower()


def multi_fnmatch(string: str, filter: str) -> bool:
    """
    检查字符串是否匹配多个通配符模式，任意一个匹配返回 True，每个模式之间用空格分隔。

    Example:
    ```
    >>> multi_fnmatch("file.txt", "*.txt *.png")
    True
    >>> multi_fnmatch("image.jpg", "*.txt *.jpg")
    False
    ```
    """
    for pattern in filter.split(" "):
        if fnmatch.fnmatch(string, pattern):
            return True

    return False


def from_markdown_file_to_html(file: Path) -> str:
    """从 Markdown 文件中读取内容并返回 HTML 字符串。"""

    with open(file, "r", encoding="utf-8") as f:
        content = f.read()

    content: str = markdown.markdown(content)
    return content
