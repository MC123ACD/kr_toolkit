from pathlib import Path

from PySide6 import QtCore


class WorkerSignals(QtCore.QObject):
    """工作器信号类。"""

    started = QtCore.Signal(int)
    """工作开始时发出。

    Args:
        1 (int): 要处理的总项目数。
    """

    item_process_started = QtCore.Signal(str)
    """开始处理一个项目时发出。

    Args:
        1 (str): 当前处理的项目名称。
    """
    item_process_finished = QtCore.Signal()
    """完成处理一个项目时发出。"""
    stage_process_started = QtCore.Signal(int)
    """开始处理一个阶段时发出。

    Args:
        1 (int): 开始处理的阶段的总进度。
    """
    stage_process_finished = QtCore.Signal()
    """完成处理一个阶段时发出。"""
    stage_progressed = QtCore.Signal()
    """阶段取得进展时发出。"""

    stopped = QtCore.Signal()
    """工作停止时发出。"""
    error_raised = QtCore.Signal(Exception, str)
    """工作错误抛出时发出。

    Args:
        1 (Exception): 异常对象。
        2 (str): 错误消息。
    """
    warning_raised = QtCore.Signal(str)
    """工作警告抛出时发出。

    Args:
        1 (str): 警告消息。
    """
    finished = QtCore.Signal()
    """工作完成时发出。"""
