from pathlib import Path
from typing import Any

from jinja2 import Template
from pydantic import TypeAdapter

from kr_toolkit.mvc.worker import BaseSubWorker
from kr_toolkit.packages.logger import log

from ..config import TemplateConfig
from ..dataclasses import AtlasDataBundle
from ..model import Model


class Writer(BaseSubWorker[Model]):
    """写入器。"""

    def run(self, atlas_data_bundle: AtlasDataBundle) -> None:
        """保存图集数据文件。"""
        model: Model = self.model
        template_config: TemplateConfig = model.template_configs[model.template_index]
        template: Template = Template(template_config.file.read_text())

        type_adapter = TypeAdapter(AtlasDataBundle)
        python_dict: dict[str, Any] = type_adapter.dump_python(atlas_data_bundle)
        content: str = template.render(atlas_data_bundle=python_dict)

        file: Path = (
            model.output_dir
            / f"{atlas_data_bundle.name}{template_config.output_suffix}"
        )

        with open(file, "w", encoding="utf-8") as f:
            f.write(content)
        log.info(f"保存图集数据: {file}")
        self.progress_stage()
