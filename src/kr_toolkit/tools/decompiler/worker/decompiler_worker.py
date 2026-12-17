from pathlib import Path

from kr_toolkit.mvc.worker import BaseWorker
from kr_toolkit.packages.logger import log

from ..model import Model
from .decompiler import Decompiler


class DecompilerWorker(BaseWorker[Model]):
    """反编译器工作器。"""

    def on_run(self) -> None:
        target_dirs: list[Path] = self.model.target_dirs
        self.start(len(target_dirs))

        for target_dir in target_dirs:
            with self.item_processer(target_dir.name):
                log.info(f"> 反编译: {target_dir}")
                with self.stage_processer(1):
                    self.set_sub_worker(Decompiler()).run(target_dir)
                log.info(f"反编译完毕: {target_dir}")
