from PySide6 import QtCore


class SubWorkerSignals(QtCore.QObject):
    """子工作器信号类。"""

    stage_progressed = QtCore.Signal()
    """子工作器阶段取得进展时发出。"""
    stop_requested = QtCore.Signal()
    """子工作器请求停止时发出。"""
    error_raised = QtCore.Signal(Exception, str)
    """子工作器抛出错误时发出。

    Args:
        1 (Exception): 异常对象。
        2 (str): 错误消息。
    """
    warning_raised = QtCore.Signal(str)
    """子工作器抛出警告时发出。

    Args:
        1 (str): 警告消息。
    """
