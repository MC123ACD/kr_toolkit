from dataclasses import field

from pydantic.dataclasses import dataclass

from .theme import *


@dataclass
class LightTheme(Theme):
    """亮色主题。"""

    ...
