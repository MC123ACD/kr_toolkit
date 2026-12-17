from jinja2 import Template

from kr_toolkit.constants.path_constants import ASSETS_DIR

TEMPLATE_DIR = ASSETS_DIR / "templates"
"""模板目录。"""

_template_caches: dict[str, Template] = {}
"""模板缓存。"""


def _build_template(template_name: str) -> Template:
    """构建模板。"""
    if template_name in _template_caches:
        return _template_caches[template_name]

    template_path = TEMPLATE_DIR / f"{template_name}.template"
    return Template(template_path.read_text())


def get_atlas_lua_data_template() -> Template:
    """获取图集数据模板。"""
    return _build_template("atlas_lua_data")


def get_atlas_godot_json_data_template() -> Template:
    """获取 Godot 图集 JSON 数据模板。"""
    return _build_template("atlas_godot_json_data")


def get_exoskeleton_animation_data_template() -> Template:
    """获取骨骼动画数据模板。"""
    return _build_template("exoskeleton_animation_data")


def get_frame_animation_data_template() -> Template:
    """获取帧动画数据模板。"""
    return _build_template("frame_animation_data")


def get_grid_data_template() -> Template:
    """获取网格数据模板。"""
    return _build_template("grid_data")


def get_level_data_template() -> Template:
    """获取关卡数据模板。"""
    return _build_template("level_data")


def get_path_data_template() -> Template:
    """获取路径数据模板。"""
    return _build_template("path_data")


def get_spawner_data_template() -> Template:
    """获取生成器数据模板。"""
    return _build_template("spawner_data")


def get_wave_data_template() -> Template:
    """获取波数据数据模板。"""
    return _build_template("wave_data")
