from dataclasses import dataclass
from pathlib import Path

import kr_toolkit.mvc.worker as worker


@dataclass
class RenameParams(worker.WorkerParams):
    """批量重命名参数。"""

    folder: Path
    rename_plan: list[tuple[Path, str]]  # [(old_path_on_disk, new_name), ...]
