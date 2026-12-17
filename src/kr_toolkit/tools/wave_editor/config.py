"""波次编辑器配置数据类。"""

from dataclasses import field

from pydantic.dataclasses import dataclass

from kr_toolkit.packages.base_config import BaseConfig


@dataclass
class WaveDataConfig:
    """波次数据。"""

    cash: int = 1000
    """初始金币。"""


@dataclass
class WaveGroupConfig:
    """波次组。"""

    interval: float = 1000.0
    """波次组间隔。"""


@dataclass
class WaveConfig:
    """波次。"""

    delay: float = 0.0
    """延迟时间。"""
    path_index: int = 1
    """路径索引。"""
    some_flying: bool = False
    """是否包含飞行怪物。"""


@dataclass
class SpawnConfig:
    """生成。"""

    creep: str = False
    creep_aux: str = False
    max: int = 5
    """总数量。"""
    max_same: int = 1
    """交替数量。"""
    interval: float = 50.00
    """生成间隔。"""
    interval_next: float = 50.0
    """下一个生成延迟。"""
    fixed_sub_path: int = 0
    path: int = 0
    """子路径。"""


@dataclass
class EntityDataConfig:
    """实体数据。"""

    I18N_KEY: str = ""
    """实体名称的 I18N 键。"""


@dataclass
class WaveEditorConfig(BaseConfig):
    """波次编辑器配置。"""

    wave_data: WaveDataConfig = field(default_factory=WaveDataConfig)
    """波次数据。"""
    wave_group: WaveGroupConfig = field(default_factory=WaveGroupConfig)
    """波次组。"""
    wave: WaveConfig = field(default_factory=WaveConfig)
    """波次。"""
    spawn: SpawnConfig = field(default_factory=SpawnConfig)
    """怪物生成。"""
    entities: dict[str, EntityDataConfig] = field(default_factory=EntityDataConfig)
    """实体名称到实体数据的映射。"""
