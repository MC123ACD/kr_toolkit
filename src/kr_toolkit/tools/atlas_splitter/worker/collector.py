import re
from pathlib import Path

from kr_toolkit.constants.path_constants import DATA_SUFFIXES
from kr_toolkit.mvc.worker import BaseSubWorker

from ..dataclasses import SplitTask
from ..model import Model

ATLAS_NAME_STEM_PATTERN = re.compile(r"(.+).\d+$")


class Collector(BaseSubWorker[Model]):
    """收集器。"""

    def run(self, target_files: list[Path]) -> list[SplitTask]:
        """收集并分类目标文件。"""
        data_files: list[Path] = []
        atlas_files: list[Path] = []
        for target_file in target_files:
            if target_file.suffix in DATA_SUFFIXES:
                data_files.append(target_file)
                continue

            atlas_files.append(target_file)

        atlas_name_to_task_map: dict[str, SplitTask] = {}
        for data_file in data_files:
            atlas_name: str = data_file.stem
            atlas_name_to_task_map[atlas_name] = SplitTask(
                name=atlas_name, data_file=data_file
            )

            self.progress_stage()

        for atlas_file in atlas_files:
            stem_match = ATLAS_NAME_STEM_PATTERN.match(atlas_file.stem)
            atlas_name: str = (
                atlas_file.stem if stem_match is None else stem_match.group(1)
            )
            try:
                task: SplitTask = atlas_name_to_task_map[atlas_name]
            except KeyError:
                self.raise_warning(
                    f"图集数据不存在，但是有图集文件: atlas_name={atlas_name} atlas_file={atlas_file}"
                )
                continue

            task.atlas_files[atlas_file.name] = atlas_file

            self.progress_stage()

        for task in atlas_name_to_task_map.values():
            if task.atlas_files:
                continue

            self.raise_warning(f"增加了图集数据，但是没有图集文件: {task.name}")

        return atlas_name_to_task_map.values()
