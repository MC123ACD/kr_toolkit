from dataclasses import field
from pathlib import Path
from typing import Any, ClassVar, Self

from pydantic import Field, TypeAdapter
from pydantic.dataclasses import dataclass

from kr_toolkit.packages.base_config import BaseConfig
from kr_toolkit.utils.class_utils import check_undefined_class_attr


@dataclass
class Colors:
    """颜色。"""

    # ── 基础表面 ──────────────────────────────────────────
    canvas: str = "#F3F3F3"  # 窗口背景（Win11 标准）
    layer: str = "#FFFFFF"  # 卡片/面板
    layer_alt: str = "#FAFAFA"  # 交替行/次级面板
    solid: str = "#EEEEEE"  # 中性填充（按钮底、输入框底）
    solid_hover: str = "#E8E8E8"  # 中性填充悬停
    solid_pressed: str = "#DEDEDE"  # 中性填充按下
    overlay: str = "rgba(0, 0, 0, 0.30)"  # 模态遮罩
    smoke: str = "rgba(0, 0, 0, 0.06)"  # 半透明烟雾层（亚克力底）

    # ── 主题色（Win11 默认 Accent #005FB8）────────────────
    accent: str = "#005FB8"
    accent_hover: str = "#1A6FC4"
    accent_pressed: str = "#004C99"
    accent_disabled: str = "rgba(0, 95, 184, 0.40)"
    accent_subtle: str = "rgba(0, 95, 184, 0.10)"  # 选中行/轻量高亮底
    accent_subtle_hover: str = "rgba(0, 95, 184, 0.16)"

    # ── 前景文字 ──────────────────────────────────────────
    text_primary: str = "rgba(0, 0, 0, 0.90)"
    text_secondary: str = "rgba(0, 0, 0, 0.60)"
    text_tertiary: str = "rgba(0, 0, 0, 0.40)"  # 占位符/禁用文字
    text_on_accent: str = "#FFFFFF"
    text_on_accent_secondary: str = "rgba(255, 255, 255, 0.70)"

    # ── 边框与分隔 ────────────────────────────────────────
    border: str = "rgba(0, 0, 0, 0.05)"
    border_strong: str = "rgba(0, 0, 0, 0.12)"
    border_focus: str = "rgba(0, 95, 184, 0.60)"  # 键盘焦点环
    divider: str = "rgba(0, 0, 0, 0.08)"

    # ── 语义状态色 ────────────────────────────────────────
    critical: str = "#C42B1C"
    critical_hover: str = "#B02619"
    critical_subtle: str = "rgba(196, 43, 28, 0.10)"

    success: str = "#0F7B0F"
    success_hover: str = "#0C6A0C"
    success_subtle: str = "rgba(15, 123, 15, 0.10)"

    warning: str = "#9D5D00"
    warning_hover: str = "#8A5100"
    warning_subtle: str = "rgba(157, 93, 0, 0.10)"

    info: str = "#005FB8"  # 与主题色一致，Win11 中 info 即 accent
    info_subtle: str = "rgba(0, 95, 184, 0.10)"

    # ── 阴影（用于卡片/浮层，建议配合 blur）───────────────
    shadow_ambient: str = "rgba(0, 0, 0, 0.06)"
    shadow_key: str = "rgba(0, 0, 0, 0.14)"


@dataclass
class Radius:
    """圆角。"""

    control: str = "4px"  # 按钮、输入框等页面内控件
    overlay: str = "8px"  # 窗口、浮层、对话框、卡片
    pill: str = "999px"  # 胶囊形


@dataclass
class Spacing:
    """间距。"""

    xxs: str = "2px"
    xs: str = "4px"
    sm: str = "6px"
    md: str = "8px"
    lg: str = "12px"
    xl: str = "16px"


@dataclass
class Fonts:
    """字体。"""

    family: str = '"Segoe UI", "Microsoft YaHei UI", "Microsoft YaHei", sans-serif'
    small: str = "9pt"
    body: str = "10.5pt"
    large: str = "12pt"
    subtitle: str = "13.5pt"
    title: str = "15pt"


@dataclass
class Theme(BaseConfig):
    """主题。"""

    TYPE_DIR: ClassVar = Path("themes")

    colors: Colors = field(default_factory=Colors)
    radius: Radius = field(default_factory=Radius)
    spacing: Spacing = field(default_factory=Spacing)
    fonts: Fonts = field(default_factory=Fonts)
