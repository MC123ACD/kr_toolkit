"""图标模块，提供图标和渲染函数。"""

from PySide6 import QtCore, QtGui, QtSvg

from kr_toolkit.constants.path_constants import ICONS_DIR

_icon_caches: dict[str, QtGui.QPixmap] = {}
"""图标缓存字典，用于存储已渲染的图标。"""


def render_svg_pixmap(svg_stem: str, size=QtCore.QSize(16, 16)) -> QtGui.QPixmap:
    """
    从图标目录渲染 SVG 图标为 QtGui.QPixmap。

    Args:
        svg_stem (str): SVG 图标文件名，不包含扩展名。
    """
    if svg_stem in _icon_caches:
        return _icon_caches[svg_stem]

    pixmap = QtGui.QPixmap(size)
    pixmap.fill(QtCore.Qt.GlobalColor.transparent)
    with QtGui.QPainter(pixmap) as painter:
        renderer = QtSvg.QSvgRenderer(str(ICONS_DIR / "svgs" / f"{svg_stem}.svg"))
        renderer.render(painter)
    _icon_caches[svg_stem] = pixmap
    return pixmap


def get_anchor_icon() -> QtGui.QPixmap:
    """获取锚点图标。"""
    return render_svg_pixmap("anchor")


def get_arrow_down_narror_wide_icon() -> QtGui.QPixmap:
    """获取向下宽箭头图标。"""
    return render_svg_pixmap("arrow_down_narror_wide")


def get_arrow_up_narror_wide_icon() -> QtGui.QPixmap:
    """获取向上宽箭头图标。"""
    return render_svg_pixmap("arrow_up_narror_wide")


def get_astroid_icon() -> QtGui.QPixmap:
    """获取星形图标。"""
    return render_svg_pixmap("astroid")


def get_book_open_text_icon() -> QtGui.QPixmap:
    """获取打开的书本图标。"""
    return render_svg_pixmap("book_open_text")


def get_check_icon() -> QtGui.QPixmap:
    """获取勾选图标。"""
    return render_svg_pixmap("check")


def get_file_plus_corner_icon() -> QtGui.QPixmap:
    """获取添加文件图标。"""
    return render_svg_pixmap("file_plus_corner")


def get_file_search_corner_icon() -> QtGui.QPixmap:
    """获取搜索文件图标。"""
    return render_svg_pixmap("file_search_corner")


def get_hand_icon() -> QtGui.QPixmap:
    """获取手形图标。"""
    return render_svg_pixmap("hand")


def get_hourglass_icon() -> QtGui.QPixmap:
    """获取沙漏图标。"""
    return render_svg_pixmap("hourglass")


def get_info_icon() -> QtGui.QPixmap:
    """获取信息图标。"""
    return render_svg_pixmap("info")


def get_lightbulb_icon() -> QtGui.QPixmap:
    """获取灯泡图标。"""
    return render_svg_pixmap("lightbulb")


def get_loader_icon() -> QtGui.QPixmap:
    """获取加载图标。"""
    return render_svg_pixmap("loader")


def get_play_icon() -> QtGui.QPixmap:
    """获取播放图标。"""
    return render_svg_pixmap("play")


def get_plus_icon() -> QtGui.QPixmap:
    """获取加号图标。"""
    return render_svg_pixmap("plus")


def get_settings_icon() -> QtGui.QPixmap:
    """获取设置图标。"""
    return render_svg_pixmap("settings")


def get_square_icon() -> QtGui.QPixmap:
    """获取方块图标。"""
    return render_svg_pixmap("square")


def get_sun_icon() -> QtGui.QPixmap:
    """获取太阳图标。"""
    return render_svg_pixmap("sun")


def get_trash_icon() -> QtGui.QPixmap:
    """获取垃圾桶图标。"""
    return render_svg_pixmap("trash")


def get_triangle_icon() -> QtGui.QPixmap:
    """获取三角形图标。"""
    return render_svg_pixmap("triangle")


def get_triangle_centerline_dashed_vertical_icon() -> QtGui.QPixmap:
    """获取带垂直虚线中线的三角形图标。"""
    return render_svg_pixmap("triangle_centerline_dashed_vertical")


def get_x_icon() -> QtGui.QPixmap:
    """获取关闭图标。"""
    return render_svg_pixmap("x")


def get_zoom_in_icon() -> QtGui.QPixmap:
    """获取放大图标。"""
    return render_svg_pixmap("zoom_in")
