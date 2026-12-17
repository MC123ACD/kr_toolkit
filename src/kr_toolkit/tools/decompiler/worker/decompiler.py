import subprocess
from pathlib import Path

from kr_toolkit.constants.path_constants import BIN_DIR
from kr_toolkit.mvc.worker import BaseSubWorker
from kr_toolkit.packages.logger import log

from ..model import Model


class Decompiler(BaseSubWorker[Model]):
    """反编译器。"""

    _process: subprocess.Popen[str] | None = None

    def run(self, target_dir: Path) -> None:
        """反编译单个目录。"""
        self.try_stop()
        output_dir: Path = self.model.output_dir / target_dir.name
        output_dir.mkdir(exist_ok=True)

        self._process = subprocess.Popen(
            [
                BIN_DIR / "luajit-decompiler-v2.exe",
                target_dir,
                "-s",
                "-f",
                "-o",
                output_dir,
            ],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        stdout, stderr = self._process.communicate()
        log.info(f"标准输出: {stdout}")
        log.info(f"错误输出: {stderr}")
        self.try_stop()

        if self._process.returncode != 0:
            raise subprocess.CalledProcessError(
                self._process.returncode,
                self._process.args,
                output=stdout,
                stderr=stderr,
            )

        self.progress_stage()

    def request_stop(self) -> None:
        """停止反编译进程。"""
        super().request_stop()
        if self._process is not None and self._process.poll() is None:
            self._process.terminate()
