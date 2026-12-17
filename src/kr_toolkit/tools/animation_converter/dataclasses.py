from dataclasses import dataclass, field


# region 骨骼动画
@dataclass
class TransformParams:
    """仿射变换参数。"""

    x: float
    """平移 x 轴。"""
    y: float
    """平移 y 轴。"""
    sx: float
    """缩放 x 轴。"""
    sy: float
    """缩放 y 轴。"""
    r: float
    """旋转角度。"""
    kx: float
    """水平倾斜。"""
    ky: float
    """垂直倾斜。"""


@dataclass
class ExoskeletonPartEntry:
    """骨骼动画中单个部件的数据。"""

    name: str
    """部件名称。"""
    alpha: float
    """部件透明度。"""
    xform: TransformParams
    """部件仿射变换参数。"""


@dataclass
class ExoskeletonFrame:
    """骨骼动画中的一帧。"""

    parts: list[ExoskeletonPartEntry] = field(default_factory=list)
    """骨骼部件数据列表。"""


@dataclass
class ExoskeletonAnimation:
    """单个骨骼动画。"""

    name: str
    """动画名称。"""
    frames: list[ExoskeletonFrame] = field(default_factory=list)
    """帧列表。"""


@dataclass
class ExoskeletonPart:
    """全局部件定义。"""

    name: str
    """部件名称。"""
    offset_x: float
    """部件偏移 x 轴。"""
    offset_y: float
    """部件偏移 y 轴。"""


@dataclass
class ExoskeletonData:
    """整个骨骼动画 plist 转换后的根结构。"""

    fps: int = 30
    """帧率。"""
    partScaleCompensation: float = 0.0
    """部件缩放补偿。"""
    animations: list[ExoskeletonAnimation] = field(default_factory=list)
    """动画列表。"""
    parts: dict[str, ExoskeletonPart] = field(default_factory=dict)
    """部件定义字典。"""


# endregion


# region 帧动画
@dataclass
class AnimationData:
    """帧动画数据。"""

    animation_entries: dict[str, CommonAnimationEntry] = field(default_factory=dict)
    """普通帧动画条目字典。"""
    layer_animation_entries: dict[str, LayerAnimationEntry] = field(
        default_factory=dict
    )
    """分层帧动画条目字典。"""


@dataclass
class CommonAnimationEntry:
    """帧动画条目。"""

    prefix: str
    """动画前缀。"""
    to: int
    """动画结束帧。"""
    from_: int
    """动画开始帧。"""


@dataclass
class LayerAnimationEntry:
    """分层帧动画条目。"""

    layer_prefix: str
    """分层前缀。"""
    layer_to: int
    """分层开始范围。"""
    layer_from: int
    """分层结束范围。"""
    to: int
    """动画结束帧。"""
    from_: int
    """动画开始帧。"""


# endregion
