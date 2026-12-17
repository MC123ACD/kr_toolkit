import re

from ..constants import LevelMode
from ..dataclasses import Point, SpawnerData, SpawnerPoint, SpawnerPosition
from .converter import Converter
from .level_data_converter import LevelDataConverter


class SpawnerConverter(Converter):
    """自定义刷怪器及相关实体转换器。"""

    def run(
        self, plist_data: dict, level_mode: LevelMode, spawner_data_name: str
    ) -> SpawnerData:
        game_mode = list(LevelMode).index(level_mode) + 1
        spawner_entities = self._create_entities(
            plist_data, game_mode, spawner_data_name
        )
        self.level_data_bundle.level_data.entities_list.extend(spawner_entities)

        positions = self._get_spawner_positions(plist_data)
        points = self._get_spawner_points(positions)
        custom_spawners = [
            entity for entity in spawner_entities if "spawner.name" in entity
        ]
        return SpawnerData(
            points=points,
            groups=self._get_spawner_groups(points, custom_spawners),
            waves=self._get_spawner_waves(plist_data, points),
        )

    @staticmethod
    def _create_entities(
        plist_data: dict, game_mode: int, spawner_data_name: str
    ) -> list[dict]:
        entities = []
        objects = plist_data["custom_spawners"].get("objects", [])
        for index, obj in enumerate(objects, 1):
            entities.append(
                {
                    "template": obj["type"],
                    "pos": LevelDataConverter._as_point(obj["position"]),
                    "spawner.name": f"object{index}",
                    "editor.game_mode": game_mode,
                }
            )

        entities.append(
            {
                "template": "mega_spawner",
                "load_file": spawner_data_name,
                "editor.game_mode": game_mode,
            }
        )

        for obj in plist_data.get("objects", []):
            object_type = obj.get("key") or obj.get("type")
            if object_type == "fx_repeat_forever":
                entities.append(LevelDataConverter.create_repeat_forever_entity(obj))
            elif object_type:
                entities.extend(
                    LevelDataConverter.create_common_obj_entities(obj, object_type)
                )

        return entities

    @staticmethod
    def _get_spawner_positions(plist_data: dict) -> list[SpawnerPosition]:
        positions = []
        events = plist_data["custom_spawners"]["events"]
        for wave in events.values():
            for event in wave:
                config = event["config"]
                path = config["path"] + 1
                for spawn in config["spawns"]:
                    position = spawn["position"]
                    x, y = position["x"], position["y"]
                    if x and y and path:
                        positions.append(SpawnerPosition(path=path, x=x, y=y))
        return positions

    @staticmethod
    def _get_spawner_points(positions: list[SpawnerPosition]) -> list[SpawnerPoint]:
        seen = set()
        points = []
        for position in positions:
            key = (position.x, position.y, position.path)
            if key in seen:
                continue
            seen.add(key)
            points.append(
                SpawnerPoint(
                    path=position.path,
                    from_=Point(position.x, position.y),
                    to=Point(position.x, position.y),
                )
            )
        return points

    @staticmethod
    def _get_spawner_groups(
        points: list[SpawnerPoint], spawner_entities: list[dict]
    ) -> list[list]:
        groups = [[str(index), [index]] for index in range(1, len(points) + 1)]
        groups.extend(
            [f"som{index}", [entity["spawner.name"]]]
            for index, entity in enumerate(spawner_entities, 1)
        )
        return groups

    def _get_spawner_waves(
        self, plist_data: dict, points: list[SpawnerPoint]
    ) -> dict[str, list[list]]:
        waves = {}
        point_indices = {
            (point.path, point.from_.x, point.from_.y): index
            for index, point in enumerate(points, 1)
        }
        extra_delay = self.model.spawner_delay

        for wave_name, wave_events in plist_data["custom_spawners"]["events"].items():
            wave_entries = []
            for event in wave_events:
                delay = event["delay"]
                object_index = event.get("object")
                config = event["config"]
                path = config["path"] + 1
                interval_spawns = config["interval_spawns"]

                if object_index is not None:
                    wave_entries.append(
                        [
                            delay,
                            0,
                            f"som{object_index + 1}",
                            None,
                            None,
                            None,
                            None,
                            None,
                            None,
                            "CUSTOM",
                            True,
                        ]
                    )
                    spawn_delay = delay + extra_delay
                else:
                    spawn_delay = delay

                for spawn in config["spawns"]:
                    position = spawn["position"]
                    point_index = point_indices.get(
                        (path, position["x"], position["y"])
                    )
                    count = spawn["cant"]
                    interval = spawn["interval"]
                    wave_entries.append(
                        [
                            spawn_delay,
                            0,
                            point_index,
                            spawn["subpath"] + 1,
                            count,
                            False,
                            True,
                            interval,
                            interval,
                            f"enemy_{spawn['type']}",
                        ]
                    )
                    spawn_delay += max((count - 1) * interval, 0) + interval_spawns

            wave_number = re.search(r"\d+$", wave_name).group()
            waves[wave_number] = wave_entries

        return waves
