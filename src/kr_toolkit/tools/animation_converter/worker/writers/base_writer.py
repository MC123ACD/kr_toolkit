from abc import abstractmethod
from pathlib import Path

from kr_toolkit.mvc.worker import BaseSubWorker
from kr_toolkit.packages.logger import log

from ...model import Model


class BaseWriter(BaseSubWorker[Model]):
    """动画数据写入器基类。"""

    @abstractmethod
    def run(self, animation_data, stem_name: str) -> None:
        """运行写入器。写入动画数据到文件。"""
        ...

    def write(
        self, lua_content: str, stem_name: str, output_dir_name: str, data_name: str
    ) -> None:
        """将转换后的动画数据写入到文件。"""
        output_dir = self.model.output_dir / output_dir_name
        output_dir.mkdir(exist_ok=True)

        output_file: Path = output_dir / f"{stem_name}.lua"
        output_file.write_text(lua_content, encoding="utf-8")
        log.info(f"写入{data_name}动画数据: {output_file}")
        self.progress_stage()
