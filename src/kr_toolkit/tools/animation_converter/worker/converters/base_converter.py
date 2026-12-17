from abc import abstractmethod

from kr_toolkit.mvc.worker import BaseSubWorker

from ...dataclasses import AnimationData, ExoskeletonData
from ...model import Model


class BaseConverter(BaseSubWorker[Model]):
    """动画数据转换器基类。"""

    @abstractmethod
    def run(self, plist_data: dict) -> AnimationData | ExoskeletonData:
        """转换动画数据。"""
        ...
