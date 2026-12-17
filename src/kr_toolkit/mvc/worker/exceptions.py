class WorkerStoped(Exception):
    """工作器停止。"""

    def __init__(self) -> None:
        super().__init__("工作器停止")
