from kr_toolkit.mvc.worker import BaseSubWorker

from ..dataclasses import LevelDataBundle
from ..model import Model


class Converter(BaseSubWorker[Model]):
    """关卡数据转换器基类。"""

    def __init__(self, level_data_bundle: LevelDataBundle) -> None:
        super().__init__()
        self.level_data_bundle = level_data_bundle
