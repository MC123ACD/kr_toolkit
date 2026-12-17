import uuid
from pathlib import Path

from kr_toolkit.mvc.worker import BaseWorker
from kr_toolkit.packages.logger import log

from .renamer_params import RenameParams


class RenamerWorker(BaseWorker):
    """
    重命名器。

    核心策略：两阶段重命名，避免循环依赖（A→B.name, B→A.name）和目标名冲突：
      阶段一：所有源文件 → 唯一临时名（__tmp_uuid_idx）
      阶段二：临时名 → 最终目标名（如果目标名有重复，自动追加 _counter）
    """

    params: RenameParams

    def on_run(self) -> None:
        folder: Path = self.params.folder
        plan: list[tuple[Path, str]] = self.params.rename_plan

        if not plan:
            self.signals.finished.emit()
            return

        effective: list[tuple[Path, str]] = [
            (old, new_name) for old, new_name in plan if old.name != new_name
        ]
        if not effective:
            return

        temp_paths: list[Path] = []
        try:
            self.next_process(len(effective))
            for idx, (old_path, _) in enumerate(effective):
                temp_path = folder / f"__tmp_{uuid.uuid4().hex}_{idx}"
                old_path.rename(temp_path)
                temp_paths.append(temp_path)
                self.next_progress()
                # 不检查 try_stop()：两阶段重命名必须完整跑完

            # —— 阶段二：临时名 → 目标名 ——
            self.next_process(len(effective))
            # Worker 防御性地再做一次冲突解决（理想情况 preview 里已去重）
            target_names = [new for _, new in effective]
            resolved_names, _ = self._resolve_name_conflicts(target_names)
            for idx, (temp_path, final_name) in enumerate(
                zip(temp_paths, resolved_names)
            ):
                target_path = folder / final_name
                temp_path.rename(target_path)
                self.next_progress()

        except Exception as e:
            for tp in temp_paths:
                if not tp.exists():
                    continue

            log.warning(f"残留临时文件: {tp}")
            self.raise_error(e, f"重命名失败")
            return

    @staticmethod
    def _resolve_name_conflicts(names: list[str]) -> tuple[list[str], int]:
        """
        对目标名列表做"稳定首次优先"冲突解决：重复的名追加 _1/_2/... 后缀。

        Returns:
            (resolved_names, conflict_count) — 去重后的列表，以及发生冲突的次数
        """
        used: set[str] = set()
        resolved: list[str] = []
        conflicts = 0
        for name in names:
            if name not in used:
                resolved.append(name)
                used.add(name)
                continue
            # 冲突：追加后缀直到唯一
            stem = Path(name).stem
            suffix = Path(name).suffix
            counter = 1
            while True:
                candidate = f"{stem}_{counter}{suffix}"
                if candidate not in used:
                    resolved.append(candidate)
                    used.add(candidate)
                    conflicts += 1
                    break
                counter += 1
        return resolved, conflicts
