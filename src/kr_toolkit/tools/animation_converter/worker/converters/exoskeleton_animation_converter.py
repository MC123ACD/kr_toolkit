import math

from ...dataclasses import (
    ExoskeletonAnimation,
    ExoskeletonData,
    ExoskeletonFrame,
    ExoskeletonPart,
    ExoskeletonPartEntry,
    TransformParams,
)
from .base_converter import BaseConverter


class ExoskeletonAnimationConverter(BaseConverter):
    """骨骼动画数据转换器。"""

    def run(self, plist_data: dict) -> ExoskeletonData:
        """转换骨骼动画数据。"""
        exoskeleton_data = ExoskeletonData(
            partScaleCompensation=plist_data["partScaleCompensation"]
        )

        for animation_data in plist_data["animations"]:
            frames: list[ExoskeletonFrame] = []

            for frame in animation_data["frames"]:
                parts: list[ExoskeletonPartEntry] = []
                for part in frame["parts"]:
                    parts.append(
                        ExoskeletonPartEntry(
                            name=part["name"],
                            xform=self._matrix_to_transform_params(part["matrix"]),
                            alpha=part.get("alpha", 1.0),
                        )
                    )
                    self.try_stop()
                frames.append(ExoskeletonFrame(parts=parts))
                self.try_stop()

            exoskeleton_data.animations.append(
                ExoskeletonAnimation(name=animation_data["name"], frames=frames)
            )
            self.try_stop()

        for part in plist_data["parts"]:
            name: str = part["name"]
            exoskeleton_data.parts[name] = ExoskeletonPart(
                name=name,
                offset_x=part["offsetX"],
                offset_y=part["offsetY"],
            )
            self.try_stop()

        self.progress_stage()
        return exoskeleton_data

    def _matrix_to_transform_params(self, matrix: list[float]) -> TransformParams:
        """
        将仿射变换矩阵转换为 `TransformParams`。

        变换顺序：缩放(sx,sy) → 水平倾斜(kx) → 旋转(r) → 平移(tx,ty)
        垂直倾斜 ky 不需要考虑，固定为 0。

        Args:
            matrix: [a, b, c, d, tx, ty]
        """
        a, b, c, d, x, y = matrix

        r: float = math.atan2(b, a)
        sx: float = math.hypot(a, b)
        sy: float = math.hypot(c, d)
        test_r: float = -math.atan2(c, d)

        kx: float = 0.0
        if not test_r - r < 1e-9 and not math.isclose(sx, 0.0):
            kx: float = (a * c + b * d) / sx
            sy: float = (a * d - b * c) / sx

        return TransformParams(x, y, sx, sy, r, kx, 0)
