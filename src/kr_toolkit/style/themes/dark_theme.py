from dataclasses import field

from pydantic.dataclasses import dataclass

from .theme import *


@dataclass
class DarkTheme(Theme):
    """深色主题。"""

    colors: Colors = field(
        default_factory=lambda: Colors(
            canvas="#202020",
            layer="#2C2C2C",
            layer_alt="#323232",
            solid="#383838",
            text_primary="rgba(255, 255, 255, 0.90)",
            text_secondary="rgba(255, 255, 255, 0.60)",
            border="rgba(255, 255, 255, 0.06)",
            border_strong="rgba(255, 255, 255, 0.14)",
            divider="rgba(255, 255, 255, 0.10)",
        ),
    )


"""深色主题。"""
