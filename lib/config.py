import json
from pathlib import Path
from lupa.luajit20 import LuaRuntime

input_path: Path = Path("input")
output_path: Path = Path("output")

input_path.mkdir(exist_ok=True)
output_path.mkdir(exist_ok=True)

default_setting_file: Path = Path("default_setting.json")
setting_file: Path = Path("setting.json")
readme_file: Path = Path("README.md")
license_file: Path = Path("LICENSE.md")
lupa = LuaRuntime(unpack_returned_tuples=True)
setting: dict = {}

with open(setting_file, "r", encoding="utf-8") as f:
    data = json.load(f)

    setting = data
