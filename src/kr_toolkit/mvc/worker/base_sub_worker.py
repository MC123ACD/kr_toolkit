from abc import ABC

from kr_toolkit.mvc import BaseModel

from .exceptions import WorkerStoped
from .sub_worker_signals import SubWorkerSignals


class BaseSubWorker[ModelT: BaseModel](ABC):
    """子工作器基类。"""

    signals: SubWorkerSignals
    """所有信号。"""

    model: ModelT
    """模型。"""

    _has_stop_requested: bool = False
    """是否请求停止工作器。"""

    def __init__(self) -> None:
        self.signals = SubWorkerSignals()

    def run(self) -> None:
        """运行子工作器的逻辑。"""
        ...

    def progress_stage(self) -> None:
        """进展阶段进度，会先自动调用 `try_stop`。"""
        self.try_stop()
        self.signals.stage_progressed.emit()

    def request_stop(self) -> None:
        """请求停止工作器。"""
        self._has_stop_requested = True
        self.signals.stop_requested.emit()

    def try_stop(self) -> None:
        """
        尝试停止工作器。

        Note:
            此方法会抛出 `WorkerStoped` 异常，禁止通过信号调用以避免在主线程抛出异常。
        """
        if not self._has_stop_requested:
            return

        raise WorkerStoped()

    def raise_error(self, exception: Exception, message: str = "") -> None:
        """抛出错误。"""
        self.signals.error_raised.emit(exception, message)

    def raise_warning(self, message: str) -> None:
        """抛出警告。"""
        self.signals.warning_raised.emit(message)
