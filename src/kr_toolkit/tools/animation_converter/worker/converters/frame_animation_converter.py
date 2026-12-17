import re

from ...dataclasses import AnimationData, CommonAnimationEntry, LayerAnimationEntry
from .base_converter import BaseConverter

LAYER_ANIMATION_KEYS: set[str] = {"layerStart", "layerEnd"}
"""分层动画键名。"""


class Pattern:
    """正则表达式模式。"""

    SPLIT_PREFIX_ACTION: re.Pattern[str] = re.compile(r"(.+)_(.+)")
    """拆分前缀和动作的正则表达式。"""
    SUB_STAGE_PREFIX: re.Pattern[str] = re.compile(r"^Stage_\d+_")
    """替换前缀的正则表达式。"""


class FrameAnimationConverter(BaseConverter):
    """帧动画数据转换器。"""

    def run(self, plist_data: dict) -> AnimationData:
        """转换帧动画数据。"""
        animation_data = AnimationData()

        for name, plist_animation_data in plist_data["animations"].items():
            self.try_stop()

            if any(key in plist_animation_data for key in LAYER_ANIMATION_KEYS):
                key, layer_animation_entry = self._convert_layer_animation_entry(
                    name, plist_animation_data
                )
                animation_data.layer_animation_entries[key] = layer_animation_entry
                continue

            key, common_animation_entry = self._convert_common_animation_entry(
                name, plist_animation_data
            )
            animation_data.animation_entries[key] = common_animation_entry

        self.progress_stage()
        return animation_data

    def _convert_layer_animation_entry(
        self, name: str, plist_animation_data: dict
    ) -> tuple[str, LayerAnimationEntry]:
        """转换分层动画条目。"""
        match: re.Match[str] = Pattern.SPLIT_PREFIX_ACTION.match(name)
        prefix, action = match.group(1), match.group(2)
        join_prefix = "X_" if re.search("layer$", prefix) else "_layerX_"
        key: str = f"{prefix}{join_prefix}{action}"
        key = self._sub_stage_prefix(key)

        return key, LayerAnimationEntry(
            layer_prefix=plist_animation_data["prefix"] + "%i",
            layer_to=plist_animation_data["layerEnd"],
            layer_from=plist_animation_data["layerStart"],
            to=plist_animation_data["toIndex"],
            from_=plist_animation_data["fromIndex"],
        )

    def _convert_common_animation_entry(
        self, name: str, plist_animation_data: dict
    ) -> tuple[str, CommonAnimationEntry]:
        """转换普通动画条目。"""
        key: str = self._sub_stage_prefix(name)
        return key, CommonAnimationEntry(
            prefix=plist_animation_data["prefix"],
            to=plist_animation_data["toIndex"],
            from_=plist_animation_data["fromIndex"],
        )

    def _sub_stage_prefix(self, name: str) -> str:
        """替换前缀。"""
        return Pattern.SUB_STAGE_PREFIX.sub("", name)
