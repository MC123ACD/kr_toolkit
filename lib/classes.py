import re
from lib.utils import key_to_lua, value_to_lua
from dataclasses import dataclass
from lib.log import setup_logger

log = setup_logger(__name__)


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


class Vector2:
    """
    二维向量类。

    支持两种表示方式：
    1. 以 x, y 表示的点坐标。
    2. 以 w, h 表示的矩形大小。
    """

    x: int | float
    y: int | float
    w: int | float
    h: int | float

    @property
    def w(self) -> int | float:
        return self.x

    @w.setter
    def w(self, value: int | float):
        self.x = value

    @property
    def h(self) -> int | float:
        return self.y

    @h.setter
    def h(self, value: int | float):
        self.y = value

    @classmethod
    def from_tuple(cls, tuple: tuple[int | float, int | float]) -> Vector2:
        """
        从元组创建向量。
        """
        return cls(tuple[0], tuple[1])

    def __init__(self, x: int | float, y: int | float) -> None:
        """
        初始化向量。
        """
        self.x = x
        self.y = y

    def __str__(self) -> str:
        """
        转换为字符串的元方法。
        """
        return "Vector2(%s, %s)" % (self.x, self.y)

    def __add__(self, other: Vector2) -> Vector2:
        """
        加法元方法。
        """
        return Vector2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vector2) -> Vector2:
        """
        减法元方法。
        """
        return Vector2(self.x - other.x, self.y - other.y)

    def __mul__(self, multiplier: Vector2 | float | int) -> Vector2:
        """
        乘法元方法。
        """
        match multiplier:
            case Vector2():
                return Vector2(self.x * multiplier.x, self.y * multiplier.y)
            case float() | int():
                return Vector2(self.x * multiplier, self.y * multiplier)

    def __truediv__(self, divider: Vector2 | float | int) -> Vector2:
        """
        除法元方法。
        """
        match divider:
            case Vector2():
                return Vector2(self.x / divider.x, self.y / divider.y)
            case float() | int():
                return Vector2(self.x / divider, self.y / divider)

    def __mod__(self, other: Vector2) -> Vector2:
        """
        取余元方法。
        """
        return Vector2(self.x % other.x, self.y % other.y)

    def __lt__(self, other: Vector2) -> bool:
        """
        小于元方法。
        """
        return self.x < other.x and self.y < other.y

    def __gt__(self, other: Vector2) -> bool:
        """
        大于元方法。
        """
        return self.x > other.x and self.y > other.y

    def __eq__(self, other: Vector2) -> bool:
        """
        等于元方法。
        """
        return self.x == other.x and self.y == other.y

    def __le__(self, other: Vector2) -> bool:
        """
        小于等于元方法。
        """
        return self.x <= other.x and self.y <= other.y

    def __ge__(self, other: Vector2) -> bool:
        """
        大于等于元方法。
        """
        return self.x >= other.x and self.y >= other.y

    def __neg__(self) -> Vector2:
        """
        负号元方法。
        """
        return Vector2(-self.x, -self.y)

    def __abs__(self) -> Vector2:
        """
        绝对值元方法。
        """
        return Vector2(abs(self.x), abs(self.y))

    def __hash__(self) -> int:
        """
        哈希元方法。
        """
        return hash((self.x, self.y))

    def __iter__(self) -> iter[int | float]:
        """
        迭代器元方法。
        """
        return iter((self.x, self.y))

    def to_int(self) -> Vector2:
        """
        转换为整数。
        """
        return Vector2(int(self.x), int(self.y))

    def to_float(self) -> Vector2:
        """
        转换为浮点数。
        """
        return Vector2(float(self.x), float(self.y))


class Rect:
    """
    矩形类。

    支持两种表示方式：
    1. 基于位置和大小的表示。
    2. 基于边界框的表示。
    """

    position: Vector2
    size: Vector2

    @classmethod
    def from_tuple(
        cls, tuple: tuple[int | float, int | float, int | float, int | float]
    ) -> Rect:
        """
        从元组创建矩形。
        """
        return cls(Vector2(tuple[0], tuple[1]), Vector2(tuple[2], tuple[3]))

    def __init__(self, position: Vector2, size: Vector2) -> None:
        """
        初始化矩形。
        """
        self.position = position
        self.size = size

    def __str__(self) -> str:
        """
        转换为字符串的元方法。
        """
        position: Vector2 = self.position
        size: Vector2 = self.size

        return "Rect(%s, %s, %s, %s)" % (
            position.x,
            position.y,
            size.w,
            size.h,
        )

    def __hash__(self) -> int:
        """
        哈希元方法。
        """
        position: Vector2 = self.position
        size: Vector2 = self.size
        
        return hash((position.x, position.y, size.w, size.h))

    def __iter__(self) -> iter[int | float]:
        """
        迭代器元方法。
        """
        position: Vector2 = self.position
        size: Vector2 = self.size

        return iter((position.x, position.y, size.w, size.h))

    def get_area(self) -> float:
        """
        获取面积。
        """
        size: Vector2 = self.size

        return size.w * size.h

    def get_perimeter(self) -> float:
        """
        获取周长。
        """
        size: Vector2 = self.size

        return 2 * (size.w + size.h)


class Bounds:
    """
    边界类。
    """

    left: int | float
    top: int | float
    right: int | float
    bottom: int | float

    @classmethod
    def from_tuple(
        cls, tuple: tuple[int | float, int | float, int | float, int | float]
    ) -> Bounds:
        """
        从元组创建边界。
        """
        return cls(tuple[0], tuple[1], tuple[2], tuple[3])

    @classmethod
    def from_rect(cls, rect: Rect) -> Bounds:
        """
        从矩形创建边界。
        """
        position: Vector2 = rect.position
        position_x: int | float = position.x
        position_y: int | float = position.y
        size: Vector2 = rect.size

        return cls(
            position_x,
            position_y,
            position_x + size.w,
            position_y + size.h,
        )

    def __init__(
        self,
        left: int | float,
        top: int | float,
        right: int | float,
        bottom: int | float,
    ) -> None:
        """
        初始化边界。
        """
        self.left = left
        self.top = top
        self.right = right
        self.bottom = bottom

    def __str__(self) -> str:
        """
        转换为字符串的元方法。
        """
        return "Bounds(%s, %s, %s, %s)" % (
            self.left,
            self.top,
            self.right,
            self.bottom,
        )

    def __hash__(self) -> int:
        """
        哈希元方法。
        """
        return hash((self.left, self.top, self.right, self.bottom))

    def __iter__(self) -> iter[int | float]:
        """
        迭代器元方法。
        """
        return iter((self.left, self.top, self.right, self.bottom))
