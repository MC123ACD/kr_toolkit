from contextlib import contextmanager
from pathlib import Path
from typing import Any

from PySide6 import QtCore

from kr_toolkit.mvc import BaseModel
from kr_toolkit.packages.logger import log

from .base_sub_worker import BaseSubWorker
from .exceptions import WorkerStoped
from .worker_signals import WorkerSignals


class BaseWorker[ModelT: BaseModel](QtCore.QRunnable):
    """工作器基类。"""

    signals: WorkerSignals
    """所有信号。"""

    model: ModelT | None = None
    """模型。"""

    _has_stop_requested: bool = False
    """工作器是否有停止请求。"""
    _sub_worker: BaseSubWorker | None = None
    """子工作器。"""

    def __init__(self, model: ModelT) -> None:
        super().__init__()

        self.signals = WorkerSignals()

        self.model = model

    def __str__(self):
        return f"{self.__class__.__name__}"

    # region 回调方法
    def on_run(self) -> None:
        """工作器运行时调用的回调方法。"""
        ...

    def on_request_stop(self) -> None:
        """工作器请求停止时调用的回调方法。"""
        ...

    # endregion

    # region 公开方法
    def run(self) -> None:
        """运行工作器。"""
        try:
            self.on_run()

            if self._has_stop_requested:
                return

            self.finish()
        except WorkerStoped:
            self.signals.stopped.emit()
        except Exception as exception:
            self.raise_error(exception)

    def set_sub_worker[SubWorkerT: BaseSubWorker](
        self, sub_worker: SubWorkerT
    ) -> SubWorkerT:
        """设置子工作器。"""
        sub_worker_signals = sub_worker.signals
        sub_worker_signals.stage_progressed.connect(self.progress_stage)
        sub_worker_signals.stop_requested.connect(self.request_stop)
        sub_worker_signals.error_raised.connect(self.raise_error)
        sub_worker_signals.warning_raised.connect(self.raise_warning)

        sub_worker.model = self.model
        self._sub_worker = sub_worker

        return sub_worker

    def start(self, total_items: int) -> None:
        """开始工作。"""
        self.signals.started.emit(total_items)

    @contextmanager
    def item_processer(self, item_name: str) -> Any:
        """项目处理上下文管理器。自动发送开始和完成信号。"""
        self.signals.item_process_started.emit(item_name)

        yield

        self.try_stop()
        self.signals.item_process_finished.emit()

    @contextmanager
    def stage_processer(self, total_stage_progress: int) -> Any:
        """阶段处理上下文管理器。自动发送开始和完成信号。"""
        self.signals.stage_process_started.emit(total_stage_progress)

        yield

        self.try_stop()
        self.signals.stage_process_finished.emit()

    def progress_stage(self) -> None:
        """进展阶段进度，会先自动调用 `try_stop`。"""
        self.try_stop()
        self.signals.stage_progressed.emit()

    def finish(self) -> None:
        """完成工作。"""
        log.info(f"======== 完成工作: {self} ========")
        self.signals.finished.emit()

    def request_stop(self) -> None:
        """请求停止工作器。"""
        self._has_stop_requested = True

        if self._sub_worker is not None:
            with QtCore.QSignalBlocker(self._sub_worker.signals):
                self._sub_worker.request_stop()

        self.on_request_stop()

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

    # endregion
