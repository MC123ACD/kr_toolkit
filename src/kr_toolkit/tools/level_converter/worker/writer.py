from dataclasses import asdict
from pathlib import Path
from typing import Any

from jinja2 import Template

from kr_toolkit.mvc.worker import BaseSubWorker
from kr_toolkit.packages.logger import log
from kr_toolkit.packages.template_manager import (
    get_grid_data_template,
    get_level_data_template,
    get_path_data_template,
    get_spawner_data_template,
    get_wave_data_template,
)

from ..dataclasses import LevelDataBundle
from ..model import Model


def _escape_lua_string(value: str) -> str:
    return (
        value.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )


def _key_to_lua(key: Any) -> str:
    key = str(key)
    if key and not key[0].isdigit() and all(c.isalnum() or c == "_" for c in key):
        return key
    return f'["{_escape_lua_string(key)}"]'


def _value_to_lua(value: Any) -> str:
    if value is None or value == "nil":
        return "nil"
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, str) and value not in ("Z_DECALS", "Z_OBJECTS"):
        return f'"{_escape_lua_string(value)}"'
    return str(value)


class Writer(BaseSubWorker[Model]):
    """将单个关卡的全部数据写入 Lua 文件。"""

    def run(self, bundle: LevelDataBundle, base_name: str) -> None:
        output_dir = self.model.output_dir
        levels_dir = output_dir / "levels"
        waves_dir = output_dir / "waves"
        levels_dir.mkdir(exist_ok=True, parents=True)
        waves_dir.mkdir(exist_ok=True, parents=True)

        self._write_file(
            get_level_data_template(),
            bundle.level_data,
            levels_dir / f"{base_name}_data.lua",
        )
        self._write_file(
            get_path_data_template(),
            bundle.path_data,
            levels_dir / f"{base_name}_paths.lua",
        )
        self._write_file(
            get_grid_data_template(),
            bundle.grid_data,
            levels_dir / f"{base_name}_grid.lua",
        )

        for mode, spawner_data in bundle.spawner_data_dict.items():
            self._write_file(
                get_spawner_data_template(),
                spawner_data,
                levels_dir / f"{base_name}_spawner_{mode.value}.lua",
            )
        for mode, wave_data in bundle.wave_data_dict.items():
            self._write_file(
                get_wave_data_template(),
                wave_data,
                waves_dir / f"{base_name}_waves_{mode.value}.lua",
            )

    def _write_file(self, template: Template, data: Any, output_file: Path) -> None:
        lua_content = template.render(
            asdict(data), key_to_lua=_key_to_lua, value_to_lua=_value_to_lua
        )
        output_file.write_text(lua_content, encoding="utf-8")
        log.info(f"写入Lua文件: {output_file}")
        self.progress_stage()
