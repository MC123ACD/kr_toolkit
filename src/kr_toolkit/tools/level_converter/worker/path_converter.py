from ..dataclasses import InvalidPathRange, PathCurve, PathData, Point
from .converter import Converter


class PathConverter(Converter):
    """路径与路径修改器转换器。"""

    def run(self, plist_data: dict) -> PathData:
        level_data = self.level_data_bundle.level_data
        path_data = PathData()

        for path_index, path_group in enumerate(plist_data["paths_pc"]):
            path_nodes = self._get_original_paths(path_group)
            if path_nodes:
                path_data.paths.append(path_nodes)
                path_data.active_paths.append(True)

            path_data.curves.append(self._get_path_curve(path_group["subpaths"][0]))

            for segment in path_group["metadata"].get("segments", []):
                for modifier in segment.get("modifier", []):
                    if modifier.get("key") != "change_node":
                        continue
                    level_data.entities_list.append(
                        self._get_change_node_entity(path_index + 1, modifier)
                    )
                    level_data.invalid_path_ranges.append(
                        InvalidPathRange(
                            from_=int(modifier["from"]) + 1,
                            to=int(modifier["to"]) + 1,
                            path_id=path_index + 1,
                        )
                    )

        return path_data

    @staticmethod
    def _get_original_paths(path_group: dict) -> list[list[Point]]:
        return [
            [PathConverter._as_point(point) for point in subpath]
            for subpath in path_group["subpaths"]
        ]

    @staticmethod
    def _get_path_curve(first_subpath: list) -> PathCurve:
        sample_interval = 8
        sampled_nodes = [PathConverter._as_point(first_subpath[0])]
        sampled_nodes.extend(
            PathConverter._as_point(first_subpath[index])
            for index in range(sample_interval, len(first_subpath), sample_interval)
        )

        end_node = PathConverter._as_point(first_subpath[-1])
        if sampled_nodes[-1] != end_node:
            sampled_nodes.append(end_node)

        widths_length = (len(sampled_nodes) - 1) // 3 + 1
        return PathCurve(nodes=sampled_nodes, widths=[40] * widths_length)

    @staticmethod
    def _get_change_node_entity(path_index: int, modifier: dict) -> dict:
        return {
            "template": "controller_teleport_enemies",
            "path": path_index,
            "start_ni": int(modifier["from"]) + 1,
            "end_ni": int(modifier["to"]) + 1,
            "duration": float(modifier["duration"]),
        }

    @staticmethod
    def _as_point(data: dict) -> Point:
        return Point(float(data["x"]), float(data["y"]))
