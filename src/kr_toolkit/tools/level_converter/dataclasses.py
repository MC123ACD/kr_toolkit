from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .constants import LevelMode


@dataclass
class Point:
    """二维坐标。"""

    x: float
    y: float


@dataclass
class InvalidPathRange:
    """无效路径范围。"""

    from_: int
    to: int
    path_id: int


@dataclass
class LevelData:
    """关卡基础数据。"""

    terrain_type: int = 0
    hero_positions: list[Point] = field(default_factory=list)
    required_textures: list[str] = field(default_factory=list)
    entities_list: list[dict[str, Any]] = field(default_factory=list)
    nav_mesh: list[list[int | str]] = field(default_factory=list)
    invalid_path_ranges: list[InvalidPathRange] = field(default_factory=list)


@dataclass
class PathCurve:
    """采样后的路径曲线。"""

    nodes: list[Point] = field(default_factory=list)
    widths: list[int] = field(default_factory=list)


@dataclass
class PathData:
    """路径数据。"""

    connections: list = field(default_factory=list)
    paths: list[list[list[Point]]] = field(default_factory=list)
    curves: list[PathCurve] = field(default_factory=list)
    active_paths: list[bool] = field(default_factory=list)


@dataclass
class GridData:
    """地形网格数据，网格按列组织。"""

    ox: float = -170.5
    oy: float = -48
    cell_size: float = 17.0625
    grid: list[list[int]] = field(default_factory=list)


@dataclass
class Spawn:
    """单个普通波次生成项。"""

    creep: str
    max: int
    max_same: int
    interval: float
    subpath: int
    interval_next: float
    creep_aux: str = ""


@dataclass
class SubWave:
    """单个出怪组。"""

    delay: float
    path_index: int
    spawns: list[Spawn] = field(default_factory=list)
    some_flying: bool = False


@dataclass
class Wave:
    """单个普通波次。"""

    interval: float
    sub_waves: list[SubWave] = field(default_factory=list)


@dataclass
class WaveData:
    """普通波次数据。"""

    cash: int = 0
    groups: list[Wave] = field(default_factory=list)


@dataclass
class SpawnerPosition:
    """自定义刷怪位置。"""

    path: int
    x: float
    y: float


@dataclass
class SpawnerPoint:
    """自定义刷怪点。"""

    path: int
    from_: Point
    to: Point


@dataclass
class SpawnerData:
    """自定义刷怪器数据。"""

    points: list[SpawnerPoint] = field(default_factory=list)
    groups: list[list] = field(default_factory=list)
    waves: dict[str, list[list]] = field(default_factory=dict)


@dataclass
class LevelDataBundle:
    """单个关卡的全部转换结果。"""

    level_number: str
    level_data: LevelData = field(default_factory=LevelData)
    path_data: PathData = field(default_factory=PathData)
    grid_data: GridData = field(default_factory=GridData)
    wave_data_dict: dict[LevelMode, WaveData] = field(default_factory=dict)
    spawner_data_dict: dict[LevelMode, SpawnerData] = field(default_factory=dict)


@dataclass
class LevelFileData:
    """单个关卡的输入文件集合。"""

    level_number: str
    data_file: Path | None = None
    wave_files: dict[LevelMode, Path] = field(default_factory=dict)
