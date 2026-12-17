from pathlib import Path

from kr_toolkit.constants.path_constants import DATA_SUFFIXES, DataSuffix
from kr_toolkit.mvc.worker import BaseWorker
from kr_toolkit.packages.logger import log

from ..dataclasses import SplitTask, Sprite
from ..model import Model
from .collector import Collector
from .saver import Saver
from .splitters.lua_atlas_splitter import LuaAtlasSplitter
from .splitters.plist_atlas_splitter import PlistAtlasSplitter


class AtlasSplitterWorker(BaseWorker[Model]):
    def on_run(self) -> None:
        model: Model = self.model
        tasks: list[SplitTask] = self.set_sub_worker(Collector()).run(
            model.target_files
        )
        self.start(len(tasks))

        for task in tasks:
            with self.item_processer(task.data_file.stem):
                self._process_atlas(task)

    def _process_atlas(self, task: SplitTask):
        """处理图集。"""
        with self.stage_processer(len(task.atlas_files)):
            log.debug(f"> 拆分图集...: {task.data_file}")
            sprites: list[Sprite] = self._split_atlas(task)
            log.debug(f"图集拆分完毕: {task.data_file}")

        with self.stage_processer(len(sprites)):
            self.set_sub_worker(Saver()).run(sprites)

    def _split_atlas(self, task: SplitTask) -> list[Sprite]:
        """拆分图集。"""
        match DataSuffix(task.data_file.suffix):
            case DataSuffix.LUA:
                splitter_class = LuaAtlasSplitter
            case DataSuffix.PLIST:
                splitter_class = PlistAtlasSplitter

        return self.set_sub_worker(splitter_class()).run(task)
