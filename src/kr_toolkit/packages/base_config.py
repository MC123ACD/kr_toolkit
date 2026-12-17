"""配置数据类基类。"""

import json
import os
import tempfile
from pathlib import Path
from typing import Any, ClassVar, Self

from caseutil import to_snake
from pydantic import Field, TypeAdapter
from pydantic.dataclasses import dataclass

from kr_toolkit.constants.path_constants import APP_USER_DIR


@dataclass
class BaseConfig:
    """配置数据类基类。"""

    TYPE_DIR: ClassVar = Path(".")
    """类型目录。"""

    _type_adapter: Any = Field(init=False, exclude=True)
    """类型适配器，用于序列化和反序列化。"""
    _config_name: str = Field(init=False, exclude=True)
    """配置文件名称。"""

    def __post_init__(self) -> None:
        cls = self.__class__
        self._type_adapter = TypeAdapter(cls)
        self._config_name = to_snake(cls.__name__)

    @classmethod
    def load(cls) -> Self:
        """加载配置；配置文件不存在时根据默认值重新生成。"""
        config = cls()

        path: Path = config.get_config_path()
        if not path.exists():
            config.save()
            return config

        return config.get_type_adapter().validate_json(path.read_text())

    def save(self) -> None:
        """保存配置。"""
        json_bytes: bytes = self.get_type_adapter().dump_json(self, indent=4)
        path: Path = self.get_config_path()
        fd, tmp = tempfile.mkstemp(dir=path.parent)

        try:
            with os.fdopen(fd, "wb") as f:
                f.write(json_bytes)
            os.replace(tmp, path)
        except BaseException:
            os.unlink(tmp)
            raise

    def get_config_path(self) -> Path:
        """获取配置文件路径。"""
        path: Path = (
            APP_USER_DIR / "configs" / self.TYPE_DIR / f"{self._config_name}.json"
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def get_type_adapter(self) -> TypeAdapter[Self]:
        """获取类型适配器。"""
        return self._type_adapter

    def dump_python(self) -> dict[str, Any]:
        """将配置转换为 Python 字典。"""
        return self.get_type_adapter().dump_python(self)
