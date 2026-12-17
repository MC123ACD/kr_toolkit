"""路径常量模块。"""

from enum import StrEnum

from .common_constants import APP_NAME


class ImageSuffix(StrEnum):
    """图像文件后缀枚举。"""

    PNG = ".png"
    """图像文件后缀: png。"""
    JPG = ".jpg"
    """图像文件后缀: jpg。"""
    JPEG = ".jpeg"
    """图像文件后缀: jpeg。"""
    BMP = ".bmp"
    """图像文件后缀: bmp。"""
    TIFF = ".tiff"
    """图像文件后缀: tiff。"""
    DDS = ".dds"
    """图像文件后缀: dds。"""
    ASTC = ".astc"
    """图像文件后缀: astc。"""


class DataSuffix(StrEnum):
    """数据文件后缀枚举。"""

    PLIST = ".plist"
    """数据文件后缀: plist。"""
    LUA = ".lua"
    """数据文件后缀: lua。"""
    JSON = ".json"
    """数据文件后缀: json。"""


from pathlib import Path
from typing import Final

IMAGE_SUFFIXES: Final[set[str]] = {suffix for suffix in ImageSuffix}
"""图像文件后缀集合。"""
IMAGE_SUFFIXES_FN_MATCH: Final[str] = "*" + " *".join(IMAGE_SUFFIXES)
"""图像文件后缀匹配模式，使用空格分隔。格式：`*.png *.jpg *.jpeg...`"""

DATA_SUFFIXES: Final[set[str]] = {suffix for suffix in DataSuffix}
"""数据文件后缀集合。"""
DATA_SUFFIXES_FN_MATCH: Final[str] = "*" + " *".join(DATA_SUFFIXES)
"""数据文件后缀匹配模式，使用空格分隔。格式：`*.plist *.lua...`"""


SRC_DIR: Final = Path("src/kr_toolkit")
"""源代码目录。"""
ASSETS_DIR: Final = SRC_DIR / "assets"
"""资产目录。"""
ICONS_DIR: Final[Path] = ASSETS_DIR / "icons"
"""图标目录。"""
BIN_DIR: Final[Path] = ASSETS_DIR / "bin"
"""二进制目录。"""
DOCS_DIR: Final[Path] = ASSETS_DIR / "docs"
"""文档目录。"""
APP_USER_DIR: Final[Path] = Path.home() / "AppData" / "Roaming" / APP_NAME
"""应用用户目录。"""
