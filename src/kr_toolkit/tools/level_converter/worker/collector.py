import re

from kr_toolkit.mvc.worker import BaseSubWorker
from kr_toolkit.packages.logger import log

from ..constants import LevelMode
from ..dataclasses import LevelFileData
from ..model import Model

FILE_PATTERN = re.compile(r"level(\d+)_(campaign|heroic|iron|data)")


class Collector(BaseSubWorker[Model]):
    """按关卡编号收集基础数据与各模式波次文件。"""

    def run(self) -> list[LevelFileData]:
        levels: dict[str, LevelFileData] = {}
        leading_zero = self.model.level_name_leading_zero

        for file in self.model.target_files:
            self.try_stop()
            match = FILE_PATTERN.fullmatch(file.stem)
            if not match:
                log.info(f"跳过无效文件: {file}")
                continue

            level_number = match.group(1).zfill(leading_zero)
            level = levels.setdefault(
                level_number, LevelFileData(level_number=level_number)
            )
            file_type = match.group(2)
            if file_type == "data":
                level.data_file = file
            else:
                level.wave_files[LevelMode(file_type)] = file

        complete_levels = []
        for level in sorted(
            levels.values(),
            key=lambda item: (int(item.level_number), item.level_number),
        ):
            if level.data_file is None:
                self.raise_warning(f"关卡 {level.level_number} 缺少 data 文件，已跳过")
                continue
            complete_levels.append(level)

        return complete_levels
