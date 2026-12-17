import traceback

from PySide6 import QtCore, QtWidgets

from kr_toolkit.mvc import BaseController, BaseModel, BaseView
from kr_toolkit.packages.logger import log
from kr_toolkit.widgets import ProgressDialog

from .base_worker import BaseWorker, WorkerSignals


class BaseWorkerController[ModelT: BaseModel, ViewT: BaseView](
    BaseController[ModelT, ViewT]
):
    """工作器控制器基类。"""

    _stage_names: list[str]
    """阶段名称列表。"""
    _progress_dialog: ProgressDialog
    """进度条对话框。"""
    _worker: BaseWorker | None = None
    """当前运行的工作器。"""

    def __init__(
        self,
        parent: QtWidgets.QWidget,
        stage_names: tuple[str],
        model: ModelT,
        view: ViewT,
        window_title: str,
        window_width: int = 500,
        window_height: int = 400,
    ):
        self._stage_names = list(stage_names)
        super().__init__(parent, model, view, window_title, window_width, window_height)

    def get_stage_names(self) -> list[str]:
        """获取阶段名称列表。"""
        return self._stage_names

    def add_stage_name(self, stage_name: str) -> None:
        """添加阶段名称。"""
        self._stage_names.append(stage_name)

    def run_worker(self, worker_class: type[BaseWorker]) -> None:
        """启动工作器。"""
        worker = worker_class(self.model)
        self._worker = worker
        progress_dialog = ProgressDialog(stage_names=self._stage_names, parent=self)
        self._progress_dialog = progress_dialog
        progress_dialog.canceled.connect(worker.request_stop)
        progress_dialog.finished.connect(self._on_progress_dialog_finished)

        worker_signals: WorkerSignals = worker.signals
        worker_signals.started.connect(progress_dialog.start)
        worker_signals.item_process_started.connect(progress_dialog.item_process_start)
        worker_signals.item_process_finished.connect(
            progress_dialog.item_process_finish
        )
        worker_signals.stage_process_started.connect(
            progress_dialog.stage_process_start
        )
        worker_signals.stage_process_finished.connect(
            progress_dialog.stage_process_finish
        )
        worker_signals.stage_progressed.connect(progress_dialog.progress_stage)
        worker_signals.finished.connect(progress_dialog.finish)
        worker_signals.stopped.connect(progress_dialog.close)
        worker_signals.error_raised.connect(self._on_worker_error_raised)
        worker_signals.warning_raised.connect(self._on_worker_warning_raised)

        QtCore.QThreadPool.globalInstance().start(self._worker)
        progress_dialog.show()

    def _on_progress_dialog_finished(self, _: QtWidgets.QDialog.DialogCode) -> None:
        self._cleanup()

    def _cleanup(self) -> None:
        """清理工作器和进度条对话框。"""
        self._worker = None
        self._progress_dialog = None

    def _on_worker_error_raised(self, exception: Exception, message: str = "") -> None:
        exception_str: str = "".join(
            traceback.format_exception(
                type(exception), exception, exception.__traceback__
            )
        )
        message = message and f"\n{message}"

        log.error(f"发生错误: {message}\n{exception_str}")
        QtWidgets.QMessageBox.critical(
            self, "错误", f"发生错误:\n{message}\n\n{exception_str}"
        )
        self._progress_dialog.close()

    def _on_worker_warning_raised(self, message: str) -> None:
        log.warning(f"警告: {message}")
        QtWidgets.QMessageBox.warning(self, "警告", f"警告:\n{message}")
