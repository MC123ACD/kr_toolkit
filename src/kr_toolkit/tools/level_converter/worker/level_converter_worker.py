import plistlib
from pathlib import Path

from kr_toolkit.mvc.worker import BaseWorker
from kr_toolkit.packages.logger import log

from ..dataclasses import LevelDataBundle, LevelFileData
from ..model import Model
from .collector import Collector
from .grid_converter import GridConverter
from .level_data_converter import LevelDataConverter
from .path_converter import PathConverter
from .spawner_converter import SpawnerConverter
from .wave_converter import WaveConverter
from .writer import Writer


class LevelConverterWorker(BaseWorker[Model]):
    """关卡数据转换工作器。"""

    def on_run(self) -> None:
        levels = self.set_sub_worker(Collector()).run()
        self.start(len(levels))

        for level in levels:
            base_name = self._get_base_name(level.level_number)
            with self.item_processer(base_name):
                self._process_level(level, base_name)

    def _process_level(self, level: LevelFileData, base_name: str) -> None:
        log.debug(f"> 开始转换关卡数据: {base_name}")
        plist_data = self._load_plist(level.data_file)
        mode_plist_data = {
            mode: self._load_plist(file) for mode, file in level.wave_files.items()
        }
        spawner_modes = [
            mode
            for mode, data in mode_plist_data.items()
            if data.get("custom_spawners", {}).get("events")
        ]
        bundle = LevelDataBundle(level_number=level.level_number)

        with self.stage_processer(3 + len(mode_plist_data) + len(spawner_modes)):
            bundle.level_data = self.set_sub_worker(LevelDataConverter(bundle)).run(
                plist_data
            )
            self.progress_stage()
            bundle.path_data = self.set_sub_worker(PathConverter(bundle)).run(
                plist_data
            )
            self.progress_stage()
            bundle.grid_data = self.set_sub_worker(GridConverter(bundle)).run(
                plist_data
            )
            self.progress_stage()

            for mode, mode_data in mode_plist_data.items():
                bundle.wave_data_dict[mode] = self.set_sub_worker(
                    WaveConverter(bundle)
                ).run(mode_data)
                self.progress_stage()

                if mode in spawner_modes:
                    spawner_data_name = f"{base_name}_spawner_{mode.value}"
                    bundle.spawner_data_dict[mode] = self.set_sub_worker(
                        SpawnerConverter(bundle)
                    ).run(mode_data, mode, spawner_data_name)
                    self.progress_stage()

        bundle.level_data.entities_list.sort(key=lambda entity: entity["template"])
        output_count = 3 + len(mode_plist_data) + len(spawner_modes)
        with self.stage_processer(output_count):
            self.set_sub_worker(Writer()).run(bundle, base_name)

        log.info(f"关卡数据转换完毕: {base_name}")

    def _get_base_name(self, level_number: str) -> str:
        return f"level{self.model.level_name_prefix}{level_number}"

    def _load_plist(self, file: Path) -> dict:
        with file.open("rb") as stream:
            data = plistlib.load(stream)
        self.try_stop()
        return data
