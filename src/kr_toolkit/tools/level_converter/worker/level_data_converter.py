import math
import re
from typing import Any

from ..constants import OutputFormat
from ..dataclasses import InvalidPathRange, LevelData, Point
from .converter import Converter


class LevelDataConverter(Converter):
    """关卡基础数据与实体转换器。"""

    def run(self, plist_data: dict) -> LevelData:
        model = self.model
        prefix = model.level_name_prefix
        leading_zero = model.level_name_leading_zero
        terrain_type = int(f"{prefix}{str(plist_data['terrain']).zfill(leading_zero)}")
        hero_position = self._as_point(plist_data["hero_position"])
        hero_count = 1 if model.format == OutputFormat.KR123 else 2

        level_data = LevelData(
            terrain_type=terrain_type,
            hero_positions=[hero_position for _ in range(hero_count)],
            required_textures=[
                f"go_stage{prefix}{self.level_data_bundle.level_number}"
            ],
        )
        level_data.entities_list = self._get_level_entities(terrain_type, plist_data)
        level_data.nav_mesh = self._get_nav_mesh(level_data.entities_list)
        return level_data

    def _get_level_entities(
        self, terrain_type: int, plist_data: dict
    ) -> list[dict[str, Any]]:
        entities = [self._get_background_entity()]

        for index, tower in enumerate(plist_data["towers"], 1):
            entities.append(self._get_holder_entity(index, tower, terrain_type))

        for index, flag in enumerate(plist_data.get("waveFlags_pc", []), 1):
            entities.append(self._get_wave_flag_entity(index, flag))

        for obj in plist_data.get("objects", []):
            object_type = obj.get("key") or obj.get("type")
            if object_type == "fx_repeat_forever":
                entities.append(self.create_repeat_forever_entity(obj))
            elif object_type:
                entities.extend(self.create_common_obj_entities(obj, object_type))

        return entities

    def _get_background_entity(self) -> dict[str, Any]:
        prefix = self.model.level_name_prefix
        return {
            "template": "decal_background",
            "render.sprites[1].z": 1000,
            "render.sprites[1].name": (
                f"Stage_{prefix}{self.level_data_bundle.level_number}"
            ),
            "pos": Point(512, 384),
        }

    def _get_holder_entity(
        self, index: int, tower: dict, terrain_type: int
    ) -> dict[str, Any]:
        tower_type = tower["type"]
        position = self._as_point(tower["position"])
        position.y -= 13
        return {
            "template": "tower_holder" if tower_type == "holder" else tower_type,
            "tower.terrain_style": terrain_type,
            "pos": position,
            "tower.default_rally_pos": self._as_point(tower["rally_point"]),
            "ui.nav_mesh_id": index,
            "tower.holder_id": index,
        }

    def _get_wave_flag_entity(self, index: int, flag: dict) -> dict[str, Any]:
        point_position = self._as_point(flag["pointPosition"])
        position = self._as_point(flag["position"])
        return {
            "template": "editor_wave_flag",
            "editor.r": math.atan2(
                point_position.y - position.y, point_position.x - position.x
            ),
            "editor.path_id": index,
            "editor.len": 200,
            "pos": position,
        }

    @staticmethod
    def create_repeat_forever_entity(obj: dict) -> dict[str, Any]:
        entity: dict[str, Any] = {"template": "fx_repeat_forever"}

        if isinstance(obj.get("position"), dict):
            entity["pos"] = LevelDataConverter._as_point(obj["position"])

        if "anchor" in obj:
            anchor = LevelDataConverter._as_point(obj["anchor"])
            entity["render.sprites[1].anchor.x"] = anchor.x
            entity["render.sprites[1].anchor.y"] = anchor.y

        if "scale" in obj:
            scale = obj["scale"]
            scale_x = scale["x"] if isinstance(scale, dict) else scale
            scale_y = scale["y"] if isinstance(scale, dict) else scale
            entity["render.sprites[1].scale.x"] = scale_x
            entity["render.sprites[1].scale.y"] = scale_y

        if "layer" in obj:
            layers = {"decals": "Z_DECALS", "entities": "Z_OBJECTS"}
            if obj["layer"] in layers:
                entity["render.sprites[1].z"] = layers[obj["layer"]]

        if "y_position_adjust" in obj:
            entity["render.sprites[1].sort_y_offset"] = -obj["y_position_adjust"]

        if "single_frame" in obj:
            entity["render.sprites[1].name"] = obj["single_frame"].split(".")[0]
            entity["render.sprites[1].animated"] = False

        animations = obj.get("animations", {})
        if "animations_file" in animations:
            sprite_name = re.sub(r"^Stage_\d+_", "", animations["animations_file"])
            base_name = re.sub(r"_animations\.plist$", "", sprite_name)
            entity["render.sprites[1].name"] = f"{base_name}_run"
            entity["render.sprites[1].animated"] = True

        for key in ("max_delay", "min_delay", "random_shift"):
            if key in animations:
                entity[key] = animations[key]

        return entity

    @staticmethod
    def create_common_obj_entities(obj: dict, obj_type: str) -> list[dict[str, Any]]:
        entities: list[dict[str, Any]] = []
        positions = obj.get("position", [])
        if isinstance(positions, dict):
            positions = [positions]

        layers = obj.get("layer", [])
        if isinstance(layers, str):
            layers = [layers]

        max_count = max(len(positions), len(layers)) if (positions or layers) else 1
        for index in range(max_count):
            if obj_type == "defense_point":
                entity = {
                    "template": "decal_defend_point5",
                    "editor.flip": 0,
                    "editor.exit_id": 1,
                    "editor.alpha": 10,
                    "editor.orientation": 1,
                }
            else:
                entity = {
                    "template": (
                        "decal_defense_flag5"
                        if obj_type == "defense_flag"
                        else obj_type
                    )
                }
                if index < len(layers):
                    entity["render.sprites[1].z"] = (
                        "Z_DECALS" if layers[index] == "decals" else "Z_OBJECTS"
                    )
                if obj_type == "defense_flag":
                    entity["editor.flip"] = 0
                    entity["editor.tag"] = 0

            if index < len(positions):
                entity["pos"] = LevelDataConverter._as_point(positions[index])
            entities.append(entity)

        return entities

    @staticmethod
    def _get_nav_mesh(entities: list[dict[str, Any]]) -> list[list[int | str]]:
        nav_mesh: list[list[int | str]] = []
        tower_entities = [entity for entity in entities if "ui.nav_mesh_id" in entity]
        entities_by_id = {
            int(entity["ui.nav_mesh_id"]): entity for entity in tower_entities
        }

        for entity in tower_entities:
            entity_id = int(entity["ui.nav_mesh_id"])
            position: Point = entity["pos"]
            directions = {
                "right": (float("inf"), None),
                "top": (float("inf"), None),
                "left": (float("inf"), None),
                "bottom": (float("inf"), None),
            }

            for other_id, other_entity in entities_by_id.items():
                if other_id == entity_id:
                    continue
                other_position: Point = other_entity["pos"]
                dx = other_position.x - position.x
                dy = other_position.y - position.y
                distance = math.hypot(dx, dy)

                if dx > 0 and abs(dy) < abs(dx) and distance < directions["right"][0]:
                    directions["right"] = (distance, other_id)
                elif dy > 0 and abs(dy) > abs(dx) and distance < directions["top"][0]:
                    directions["top"] = (distance, other_id)
                elif dx < 0 and abs(dy) < abs(dx) and distance < directions["left"][0]:
                    directions["left"] = (distance, other_id)
                elif (
                    dy < 0 and abs(dy) > abs(dx) and distance < directions["bottom"][0]
                ):
                    directions["bottom"] = (distance, other_id)

            nav_mesh.append(
                [directions[direction][1] or "nil" for direction in directions]
            )

        return nav_mesh

    @staticmethod
    def _as_point(data: dict) -> Point:
        return Point(float(data["x"]), float(data["y"]))
