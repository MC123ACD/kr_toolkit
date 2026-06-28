import re
from lib.utils import key_to_lua, value_to_lua
from dataclasses import dataclass
import lib.log as log

log = log.setup_logging(__name__)


class LuaWriter:
    """
    Lua 代码编写器。
    """

    content_list: list[str] = []
    indent_char: str = "\t"

    def add_line(self, indent_level=0, content="", comment=None):
        """
        添加一行内容。
        """
        line: str = f"{self.indent_char * indent_level}{content}"
        if comment:
            line += f"\t-- {comment}"
        self.content_list.append(line)

    def add_start(self, indent_level=0, key=None, comment=""):
        """
        添加开始。
        """
        if key:
            self.add_line(indent_level, f"{key_to_lua(key)} = {{", comment)
        else:
            self.add_line(indent_level, "{", comment)

    def add_end(self, indent_level=0, with_comma=True):
        """
        添加结束。
        """
        self.content_list[-1] = re.sub(r",$", "", self.content_list[-1])
        line = f"}}{"," if with_comma else ""}"

        self.add_line(indent_level, line)

    def add_dict_v(self, indent_level=0, key=None, value=None, comment=None):
        """
        添加键值对。
        """
        line = f"{key_to_lua(key)} = {value_to_lua(value)},"
        self.add_line(indent_level, line, comment)

    def add_list_v(self, indent_level=0, value=None, comment=None):
        """
        添加值。
        """
        line = f"{value_to_lua(value)},"
        self.add_line(indent_level, line, comment)

    def get_content(self) -> str:
        """
        获取完整内容。
        """
        return "\n".join(self.content_list)

    def clear(self):
        """
        清空内容。
        """
        self.content_list.clear()


@dataclass(frozen=True, order=True)
class Point:
    """
    二维点类。
    """

    x: int | float
    y: int | float

    def __str__(self) -> str:
        """
        转换为字符串的元方法。
        """
        return "{%s, %s}" % (self.x, self.y)

    def __add__(self, other: Point) -> Point:
        """
        加法元方法。
        """
        return Point(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Point) -> Point:
        """
        减法元方法。
        """
        return Point(self.x - other.x, self.y - other.y)

    def __mul__(self, other: Point) -> Point:
        """
        乘法元方法。
        """
        return Point(self.x * other.x, self.y * other.y)

    def __truediv__(self, other: Point) -> Point:
        """
        除法元方法。
        """
        return Point(self.x / other.x, self.y / other.y)


@dataclass(frozen=True, order=True)
class Size:
    """
    尺寸类。
    """

    w: int | float
    h: int | float

    def __str__(self) -> str:
        """
        转换为字符串的元方法。
        """
        return "{%s, %s}" % (self.w, self.h)

    def __add__(self, other: Size) -> Size:
        """
        加法元方法。
        """
        return Size(self.w + other.w, self.h + other.h)

    def __sub__(self, other: Size) -> Size:
        """
        减法元方法。
        """
        return Size(self.w - other.w, self.h - other.h)

    def __mul__(self, other: Size) -> Size:
        """
        乘法元方法。
        """
        return Size(self.w * other.w, self.h * other.h)

    def __truediv__(self, other: Size) -> Size:
        """
        除法元方法。
        """
        return Size(self.w / other.w, self.h / other.h)

    def get_area(self) -> float:
        """
        获取面积。
        """
        return self.w * self.h

    def get_perimeter(self) -> float:
        """
        获取周长。
        """
        return 2 * (self.w + self.h)


@dataclass(frozen=True, order=True)
class Rectangle:
    """
    矩形类。
    """

    x: int | float
    y: int | float
    w: int | float
    h: int | float

    def __str__(self) -> str:
        """
        转换为字符串的元方法。
        """
        return "{{%s, %s}, {%s, %s}}" % (self.x, self.y, self.w, self.h)

    def __add__(self, other: Rectangle) -> Rectangle:
        """
        加法元方法。
        """
        return Rectangle(
            self.x + other.x, self.y + other.y, self.w + other.w, self.h + other.h
        )

    def __sub__(self, other: Rectangle) -> Rectangle:
        """
        减法元方法。
        """
        return Rectangle(
            self.x - other.x, self.y - other.y, self.w - other.w, self.h - other.h
        )

    def __mul__(self, other: Rectangle) -> Rectangle:
        """
        乘法元方法。
        """
        return Rectangle(
            self.x * other.x, self.y * other.y, self.w * other.w, self.h * other.h
        )

    def __truediv__(self, other: Rectangle) -> Rectangle:
        """
        除法元方法。
        """
        return Rectangle(
            self.x / other.x, self.y / other.y, self.w / other.w, self.h / other.h
        )

    def get_area(self) -> float:
        """
        获取面积。
        """
        return self.w * self.h

    def get_perimeter(self) -> float:
        """
        获取周长。
        """
        return 2 * (self.w + self.h)


@dataclass(frozen=True, order=True)
class Bounds:
    """
    边界类。
    """

    left: int | float
    top: int | float
    right: int | float
    bottom: int | float

    def __str__(self) -> str:
        """
        转换为字符串的元方法。
        """
        return "{{%s, %s}, {%s, %s}}" % (self.left, self.top, self.right, self.bottom)
