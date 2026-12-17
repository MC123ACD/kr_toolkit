import copy
import subprocess
from bisect import bisect_right
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from pathlib import Path

import luadata
from PySide6 import QtCore, QtWidgets

import kr_toolkit.mvc.worker as worker
from kr_toolkit.packages.logger import log
from kr_toolkit.widgets import MouseTool, TimelineKey, TimelineWidget

from .config import WaveEditorConfig

DECOMPILER_PATH = Path("bin/luajit-decompiler-v2.exe")


# region 数据类定义
@dataclass
class Spawn:
    """单个怪物生成项。"""

    creep: str = ""
    """怪物类型 ID。"""
    creep_aux: str = ""
    """交替怪物类型 ID（空字符串表示无）。"""
    max: int = 1
    """总数量。"""
    max_same: int = 0
    """交替数量。"""
    interval: int = 0
    """生成间隔。"""
    subpath: int = 0
    """子路径（0 表示随机）。"""
    interval_next: int = 0
    """下一批延迟（决定时间轴上的位置）。"""


@dataclass
class SubWave:
    """单个出怪组（子波次）。"""

    delay: int = 0
    """延迟时间（决定时间轴上的位置）。"""
    path_index: int = 1
    """路径索引。"""
    some_flying: bool = False
    """是否包含飞行怪物。"""
    spawns: list[Spawn] = field(default_factory=list)
    """怪物生成项列表。"""


@dataclass
class Wave:
    """单个波次。"""

    interval: int = 0
    """波次间隔（决定时间轴上的位置）。"""
    sub_waves: list[SubWave] = field(default_factory=list)
    """出怪组列表。"""


@dataclass
class WavesData:
    """波次数据。"""

    cash: int = 0
    """初始金币。"""
    groups: list[Wave] = field(default_factory=list)
    """波次列表。"""


# endregion


class FileOperation(StrEnum):
    """
    文件操作类型。
    """

    LOAD = "load"
    SAVE = "save"


# region Lua 读写
def _to_int(value, default: int = 0) -> int:
    """
    将从 Lua 读取的值安全转换为 int。
    """
    if value is None:
        return default

    try:
        return int(round(float(value)))
    except TypeError, ValueError:
        return default


def _table_values(table) -> list:
    """
    将 luadata 解析出的表（dict 或 list）转换为值列表。
    """
    if isinstance(table, dict):
        return [table[key] for key in sorted(table.keys())]

    if isinstance(table, (list, tuple)):
        return list(table)

    return []


def _parse_lua_text(text: str) -> dict:
    """
    解析 Lua 数据文本（自动剥离开头的 return）。
    """
    text = text.lstrip()
    if text.startswith("return"):
        text = text[len("return") :]

    return luadata.unserialize(text)


def read_waves_lua(file_path: Path) -> dict:
    """
    读取波次 Lua 文件，解析失败时先反编译再读取。
    """
    try:
        return _parse_lua_text(file_path.read_text(encoding="utf-8-sig"))
    except Exception:
        log.info(f"直接解析失败，尝试反编译: {file_path}")

    subprocess.run(
        [
            str(DECOMPILER_PATH),
            str(file_path),
            "-s",
            "-f",
            "-o",
            str(file_path.parent),
        ],
        check=True,
        capture_output=True,
    )

    return _parse_lua_text(file_path.read_text(encoding="utf-8-sig"))


def waves_data_from_lua(lua_data: dict) -> WavesData:
    """
    将 Lua 解析结果转换为 WavesData。
    """
    waves_data = WavesData(cash=_to_int(lua_data.get("cash")))

    for wave in _table_values(lua_data.get("groups")):
        new_wave = Wave(interval=_to_int(wave.get("interval")))

        for sub_wave in _table_values(wave.get("waves")):
            new_sub_wave = SubWave(
                delay=_to_int(sub_wave.get("delay")),
                path_index=_to_int(sub_wave.get("path_index"), 1),
                some_flying=bool(sub_wave.get("some_flying") or False),
            )

            for spawn in _table_values(sub_wave.get("spawns")):
                new_sub_wave.spawns.append(
                    Spawn(
                        creep=spawn.get("creep") or "",
                        creep_aux=spawn.get("creep_aux") or "",
                        max=_to_int(spawn.get("max"), 1),
                        max_same=_to_int(spawn.get("max_same")),
                        interval=_to_int(spawn.get("interval")),
                        subpath=(
                            _to_int(spawn.get("path"))
                            if spawn.get("fixed_sub_path")
                            else 0
                        ),
                        interval_next=_to_int(spawn.get("interval_next")),
                    )
                )

            new_wave.sub_waves.append(new_sub_wave)

        waves_data.groups.append(new_wave)

    return waves_data


def save_waves_data(waves_data: WavesData, file_path: Path) -> None:
    """
    将 WavesData 通过模板渲染写入 Lua 文件。
    """
    from kr_toolkit.packages.template_manager import get_wave_data_template

    content: str = get_wave_data_template().render(asdict(waves_data))
    file_path.write_text(content, encoding="utf-8")


# endregion


@dataclass
class WorkerParams(worker.WorkerParams):
    """波次编辑工作参数类。"""

    operation: FileOperation
    """文件操作类型。"""
    file_path: Path
    """波次 Lua 文件路径。"""
    waves_data: WavesData | None = None
    """保存时的波次数据。"""


class WaveEditorWorkerSignals(worker.WorkerSignals):
    """波次编辑工作信号类。"""

    loaded = QtCore.Signal(object)
    """加载完成信号，参数为 WavesData。"""


class Worker(worker.Worker):
    worker_params: WorkerParams
    signals: WaveEditorWorkerSignals

    def __init__(self, params: WorkerParams) -> None:
        super().__init__(params)
        self.signals = WaveEditorWorkerSignals()

    def on_run(self) -> None:
        worker_params: WorkerParams = self.worker_params
        self.signals.started.emit(1)
        self.signals.progress_started.emit(str(worker_params.file_path))

        if worker_params.operation is FileOperation.LOAD:
            lua_data: dict = read_waves_lua(worker_params.file_path)
            self.signals.loaded.emit(waves_data_from_lua(lua_data))
        else:
            save_waves_data(worker_params.waves_data, worker_params.file_path)

        if self.try_stop():
            return

        self.signals.done_progress.emit(1)
        self.signals.finished.emit()


class WaveEditorGUI(worker.WorkerGUI):
    _waves_timeline: TimelineWidget
    _sub_waves_timeline: TimelineWidget
    _spawns_timeline: TimelineWidget

    _waves_data: WavesData
    _current_file: Path | None
    _wave_index: int | None
    _sub_wave_index: int | None
    _spawn_index: int | None
    _finish_message: str | None

    _monster_ids: dict[str, str]
    _monster_names: dict[str, str]

    def __init__(self, parent: QtWidgets.QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("波次编辑器")
        self.resize(1150, 620)

        self._config = WaveEditorConfig.load()
        self._monster_ids = self._config.monsters
        self._monster_names = {v: k for k, v in self._monster_ids.items()}

        self._current_file = None
        self._pending_load_path: Path | None = None
        self._wave_index = None
        self._sub_wave_index = None
        self._spawn_index = None
        self._finish_message = None

        # 初始数据：一个空波次
        self._waves_data = WavesData(
            cash=self._config.wave_data.cash,
            groups=[Wave(interval=self._config.wave_group.interval)],
        )

        v_layout = QtWidgets.QVBoxLayout(self)
        v_layout.addWidget(self._create_toolbar())

        center_layout = QtWidgets.QHBoxLayout()
        center_layout.addLayout(self._create_timelines_section(), stretch=1)
        center_layout.addWidget(self._create_property_panel())
        v_layout.addLayout(center_layout, stretch=1)

        self._status_label = QtWidgets.QLabel("就绪")
        v_layout.addWidget(self._status_label)

        self._refresh_all()
        self._on_wave_selected(0)
        self._update_tool_hint()

    # region UI 构建

    def _create_toolbar(self) -> QtWidgets.QWidget:
        toolbar = QtWidgets.QWidget()
        h_layout = QtWidgets.QHBoxLayout(toolbar)
        h_layout.setContentsMargins(0, 0, 0, 0)

        # 鼠标工具
        self._tool_buttons: dict[MouseTool, QtWidgets.QToolButton] = {}
        tool_group = QtWidgets.QButtonGroup(toolbar)
        tool_group.setExclusive(True)

        for tool, text in (
            (MouseTool.SELECT, "选择"),
            (MouseTool.ADD, "添加"),
            (MouseTool.DELETE, "删除"),
        ):
            button = QtWidgets.QToolButton()
            button.setText(text)
            button.setCheckable(True)
            button.clicked.connect(lambda _, t=tool: self._on_tool_changed(tool))
            tool_group.addButton(button)
            h_layout.addWidget(button)
            self._tool_buttons[tool] = button

        self._tool_buttons[MouseTool.SELECT].setChecked(True)

        h_layout.addWidget(self._create_separator())

        load_button = QtWidgets.QPushButton("加载Lua文件")
        load_button.clicked.connect(self._on_load)
        h_layout.addWidget(load_button)

        save_button = QtWidgets.QPushButton("保存Lua文件")
        save_button.clicked.connect(self._on_save)
        h_layout.addWidget(save_button)

        h_layout.addWidget(self._create_separator())

        h_layout.addWidget(QtWidgets.QLabel("初始金币:"))
        self._cash_spin = QtWidgets.QSpinBox()
        self._cash_spin.setRange(0, 9999999)
        self._cash_spin.setValue(self._waves_data.cash)
        self._cash_spin.valueChanged.connect(self._on_cash_changed)
        h_layout.addWidget(self._cash_spin)

        h_layout.addStretch(1)

        return toolbar

    def _create_separator(self) -> QtWidgets.QFrame:
        separator = QtWidgets.QFrame()
        separator.setFrameShape(QtWidgets.QFrame.Shape.VLine)
        separator.setFrameShadow(QtWidgets.QFrame.Shadow.Sunken)
        return separator

    def _create_timelines_section(self) -> QtWidgets.QVBoxLayout:
        v_layout = QtWidgets.QVBoxLayout()

        self._waves_timeline = self._create_timeline(v_layout, "waves（波次）")
        self._sub_waves_timeline = self._create_timeline(
            v_layout, "sub_waves（出怪组）"
        )
        self._spawns_timeline = self._create_timeline(v_layout, "spawns（怪物）")
        # 第一个怪物固定在时间 0，不可拖动
        self._spawns_timeline.set_locked_indices({0})

        self._connect_timeline(
            self._waves_timeline,
            self._on_wave_selected,
            self._on_wave_cleared,
            self._on_wave_add,
            self._on_wave_delete,
            self._on_wave_moved,
        )
        self._connect_timeline(
            self._sub_waves_timeline,
            self._on_sub_wave_selected,
            self._on_sub_wave_cleared,
            self._on_sub_wave_add,
            self._on_sub_wave_delete,
            self._on_sub_wave_moved,
        )
        self._connect_timeline(
            self._spawns_timeline,
            self._on_spawn_selected,
            self._on_spawn_cleared,
            self._on_spawn_add,
            self._on_spawn_delete,
            self._on_spawn_moved,
        )

        return v_layout

    def _create_timeline(
        self, layout: QtWidgets.QVBoxLayout, title: str
    ) -> TimelineWidget:
        label = QtWidgets.QLabel(title)
        layout.addWidget(label)

        timeline = TimelineWidget()
        timeline.setFixedHeight(120)
        layout.addWidget(timeline)

        return timeline

    def _create_property_panel(self) -> QtWidgets.QWidget:
        self._panel_stack = QtWidgets.QStackedWidget()

        self._panel_stack.addWidget(self._create_empty_page())
        self._panel_stack.addWidget(self._create_wave_page())
        self._panel_stack.addWidget(self._create_sub_wave_page())
        self._panel_stack.addWidget(self._create_spawn_page())

        container = QtWidgets.QWidget()
        container.setFixedWidth(280)
        v_layout = QtWidgets.QVBoxLayout(container)
        v_layout.setContentsMargins(0, 0, 0, 0)
        v_layout.addWidget(self._panel_stack)

        return container

    def _create_page(
        self, title: str
    ) -> tuple[QtWidgets.QWidget, QtWidgets.QFormLayout]:
        page = QtWidgets.QWidget()
        v_layout = QtWidgets.QVBoxLayout(page)

        title_label = QtWidgets.QLabel(title)
        font = title_label.font()
        font.setBold(True)
        title_label.setFont(font)
        v_layout.addWidget(title_label)

        form_layout = QtWidgets.QFormLayout()
        v_layout.addLayout(form_layout)
        v_layout.addStretch(1)

        return page, form_layout

    def _create_empty_page(self) -> QtWidgets.QWidget:
        page = QtWidgets.QWidget()
        v_layout = QtWidgets.QVBoxLayout(page)
        hint = QtWidgets.QLabel("点击时间轴上的 key 查看和编辑属性")
        hint.setWordWrap(True)
        v_layout.addWidget(hint)
        v_layout.addStretch(1)
        return page

    def _create_wave_page(self) -> QtWidgets.QWidget:
        page, form_layout = self._create_page("波次")

        hint = QtWidgets.QLabel(
            "波次间隔由时间轴上的位置决定，\n使用选择工具拖动 key 调整。"
        )
        hint.setWordWrap(True)
        form_layout.addRow(hint)

        return page

    def _create_sub_wave_page(self) -> QtWidgets.QWidget:
        page, form_layout = self._create_page("出怪组")

        self._path_index_spin = QtWidgets.QSpinBox()
        self._path_index_spin.setRange(1, 99)
        self._path_index_spin.valueChanged.connect(self._on_path_index_changed)
        form_layout.addRow("路径索引:", self._path_index_spin)

        self._some_flying_check = QtWidgets.QCheckBox("含飞行怪物")
        self._some_flying_check.toggled.connect(self._on_some_flying_changed)
        form_layout.addRow(self._some_flying_check)

        hint = QtWidgets.QLabel("延迟由时间轴上的位置决定，\n拖动 key 调整。")
        hint.setWordWrap(True)
        form_layout.addRow(hint)

        return page

    def _create_spawn_page(self) -> QtWidgets.QWidget:
        page, form_layout = self._create_page("怪物")

        monster_names = ["", *self._monster_ids.keys()]

        self._creep_combo = QtWidgets.QComboBox()
        self._creep_combo.addItems(monster_names)
        self._creep_combo.currentTextChanged.connect(self._on_creep_changed)
        form_layout.addRow("怪物:", self._creep_combo)

        self._creep_aux_combo = QtWidgets.QComboBox()
        self._creep_aux_combo.addItems(monster_names)
        self._creep_aux_combo.currentTextChanged.connect(self._on_creep_aux_changed)
        form_layout.addRow("交替怪物:", self._creep_aux_combo)

        self._max_same_spin = QtWidgets.QSpinBox()
        self._max_same_spin.setRange(0, 9999)
        self._max_same_spin.valueChanged.connect(self._on_max_same_changed)
        form_layout.addRow("交替数量:", self._max_same_spin)

        self._max_spin = QtWidgets.QSpinBox()
        self._max_spin.setRange(1, 999999)
        self._max_spin.valueChanged.connect(self._on_max_changed)
        form_layout.addRow("总数量:", self._max_spin)

        self._interval_spin = QtWidgets.QSpinBox()
        self._interval_spin.setRange(0, 9999999)
        self._interval_spin.valueChanged.connect(self._on_interval_changed)
        form_layout.addRow("生成间隔:", self._interval_spin)

        self._subpath_spin = QtWidgets.QSpinBox()
        self._subpath_spin.setRange(0, 99)
        self._subpath_spin.setSpecialValueText("随机")
        self._subpath_spin.valueChanged.connect(self._on_subpath_changed)
        form_layout.addRow("子路径:", self._subpath_spin)

        hint = QtWidgets.QLabel("下一批延迟由时间轴上的位置决定，\n拖动 key 调整。")
        hint.setWordWrap(True)
        form_layout.addRow(hint)

        return page

    # endregion

    # region 数据访问

    def _current_wave(self) -> Wave | None:
        if self._wave_index is None or self._wave_index >= len(self._waves_data.groups):
            return None

        return self._waves_data.groups[self._wave_index]

    def _current_sub_wave(self) -> SubWave | None:
        wave = self._current_wave()
        if wave is None or self._sub_wave_index is None:
            return None

        if self._sub_wave_index >= len(wave.sub_waves):
            return None

        return wave.sub_waves[self._sub_wave_index]

    def _current_spawn(self) -> Spawn | None:
        sub_wave = self._current_sub_wave()
        if sub_wave is None or self._spawn_index is None:
            return None

        if self._spawn_index >= len(sub_wave.spawns):
            return None

        return sub_wave.spawns[self._spawn_index]

    def _spawn_times(self, spawns: list[Spawn]) -> list[int]:
        """
        计算每个怪物在时间轴上的位置（由 interval_next 累加决定）。
        """
        times: list[int] = []
        time: int = 0
        for spawn in spawns:
            times.append(time)
            time += spawn.interval_next

        return times

    def _spawn_label(self, index: int, spawn: Spawn) -> str:
        if not spawn.creep:
            return "新怪物"

        return self._monster_names.get(spawn.creep, spawn.creep)

    # endregion

    # region 时间轴刷新

    def _refresh_all(self) -> None:
        self._refresh_waves()
        self._refresh_sub_waves()
        self._refresh_spawns()

    def _refresh_waves(self) -> None:
        keys = [
            TimelineKey(time=int(wave.interval), label=f"第{i + 1}波")
            for i, wave in enumerate(self._waves_data.groups)
        ]
        self._waves_timeline.set_keys(keys)
        self._waves_timeline.set_selected_index(
            self._wave_index if self._wave_index is not None and keys else None
        )

    def _refresh_sub_waves(self) -> None:
        wave = self._current_wave()
        keys = (
            [
                TimelineKey(time=int(sub_wave.delay), label=f"{i + 1}")
                for i, sub_wave in enumerate(wave.sub_waves)
            ]
            if wave
            else []
        )
        self._sub_waves_timeline.set_keys(keys)
        self._sub_waves_timeline.set_selected_index(
            self._sub_wave_index if self._sub_wave_index is not None and keys else None
        )

    def _refresh_spawns(self) -> None:
        sub_wave = self._current_sub_wave()
        if sub_wave:
            times = self._spawn_times(sub_wave.spawns)
            keys = [
                TimelineKey(time=time, label=self._spawn_label(i, spawn))
                for i, (time, spawn) in enumerate(zip(times, sub_wave.spawns))
            ]
        else:
            keys = []

        self._spawns_timeline.set_keys(keys)
        self._spawns_timeline.set_selected_index(
            self._spawn_index if self._spawn_index is not None and keys else None
        )

    # endregion

    # region 时间轴事件（waves）

    def _on_wave_selected(self, index: int) -> None:
        self._wave_index = index

        wave = self._current_wave()
        self._sub_wave_index = 0 if wave and wave.sub_waves else None
        sub_wave = self._current_sub_wave()
        self._spawn_index = 0 if sub_wave and sub_wave.spawns else None

        self._refresh_waves()
        self._refresh_sub_waves()
        self._refresh_spawns()
        self._panel_stack.setCurrentIndex(1)

    def _on_wave_add(self, time: int) -> None:
        groups = self._waves_data.groups
        index: int = bisect_right([wave.interval for wave in groups], time)
        groups.insert(index, Wave(interval=time))

        self._sub_wave_index = None
        self._spawn_index = None
        self._on_wave_selected(index)
        self._status_label.setText(f"已添加第{index + 1}波")
        log.info(f"添加波次 {index + 1}，间隔 {time}")

    def _on_wave_delete(self, index: int) -> None:
        wave = self._waves_data.groups[index]
        if wave.sub_waves and not self._confirm(
            f"第{index + 1}波包含 {len(wave.sub_waves)} 个出怪组，确定删除？"
        ):
            return

        del self._waves_data.groups[index]
        self._wave_index = None
        self._sub_wave_index = None
        self._spawn_index = None

        if self._waves_data.groups:
            self._on_wave_selected(min(index, len(self._waves_data.groups) - 1))
        else:
            self._refresh_all()
            self._panel_stack.setCurrentIndex(0)

        self._status_label.setText(f"已删除第{index + 1}波")
        log.info(f"删除波次 {index + 1}")

    def _on_wave_moved(self, index: int, time: int) -> None:
        groups = self._waves_data.groups
        wave = groups.pop(index)
        wave.interval = time

        new_index: int = bisect_right([w.interval for w in groups], time)
        groups.insert(new_index, wave)

        self._wave_index = new_index
        self._refresh_waves()
        self._status_label.setText(f"第{new_index + 1}波间隔调整为 {time}")

    def _on_wave_cleared(self) -> None:
        self._wave_index = None
        self._sub_wave_index = None
        self._spawn_index = None
        self._refresh_sub_waves()
        self._refresh_spawns()
        self._panel_stack.setCurrentIndex(0)

    # endregion

    # region 时间轴事件（sub_waves）

    def _on_sub_wave_selected(self, index: int) -> None:
        self._sub_wave_index = index

        sub_wave = self._current_sub_wave()
        self._spawn_index = 0 if sub_wave and sub_wave.spawns else None

        self._refresh_sub_waves()
        self._refresh_spawns()
        self._fill_sub_wave_panel()
        self._panel_stack.setCurrentIndex(2)

    def _on_sub_wave_add(self, time: int) -> None:
        wave = self._current_wave()
        if wave is None:
            self._status_label.setText("请先在 waves 时间轴选择一个波次")
            return

        default = self._config.wave
        sub_wave = SubWave(
            delay=time,
            path_index=default.path_index,
            some_flying=default.some_flying,
        )

        index: int = bisect_right([sw.delay for sw in wave.sub_waves], time)
        wave.sub_waves.insert(index, sub_wave)

        self._on_sub_wave_selected(index)
        self._status_label.setText(f"已添加出怪组 {index + 1}")
        log.info(f"添加出怪组 {index + 1}，延迟 {time}")

    def _on_sub_wave_delete(self, index: int) -> None:
        wave = self._current_wave()
        if wave is None:
            return

        sub_wave = wave.sub_waves[index]
        if sub_wave.spawns and not self._confirm(
            f"出怪组 {index + 1} 包含 {len(sub_wave.spawns)} 个怪物，确定删除？"
        ):
            return

        del wave.sub_waves[index]
        self._sub_wave_index = None
        self._spawn_index = None

        if wave.sub_waves:
            self._on_sub_wave_selected(min(index, len(wave.sub_waves) - 1))
        else:
            self._refresh_sub_waves()
            self._refresh_spawns()
            self._panel_stack.setCurrentIndex(1)

        self._status_label.setText(f"已删除出怪组 {index + 1}")
        log.info(f"删除出怪组 {index + 1}")

    def _on_sub_wave_moved(self, index: int, time: int) -> None:
        wave = self._current_wave()
        if wave is None:
            return

        sub_wave = wave.sub_waves.pop(index)
        sub_wave.delay = time

        new_index: int = bisect_right([sw.delay for sw in wave.sub_waves], time)
        wave.sub_waves.insert(new_index, sub_wave)

        self._sub_wave_index = new_index
        self._refresh_sub_waves()
        self._status_label.setText(f"出怪组 {new_index + 1} 延迟调整为 {time}")

    def _on_sub_wave_cleared(self) -> None:
        self._sub_wave_index = None
        self._spawn_index = None
        self._refresh_spawns()
        self._panel_stack.setCurrentIndex(1)

    # endregion

    # region 时间轴事件（spawns）

    def _on_spawn_selected(self, index: int) -> None:
        self._spawn_index = index
        self._refresh_spawns()
        self._fill_spawn_panel()
        self._panel_stack.setCurrentIndex(3)

    def _on_spawn_add(self, time: int) -> None:
        sub_wave = self._current_sub_wave()
        if sub_wave is None:
            self._status_label.setText("请先在 sub_waves 时间轴选择一个出怪组")
            return

        default = self._config.spawn
        spawn = Spawn(
            max=default.max,
            max_same=default.max_same,
            interval=default.interval,
            subpath=default.path,
            interval_next=default.interval_next,
        )

        times = self._spawn_times(sub_wave.spawns)
        index: int = bisect_right(times, time)
        sub_wave.spawns.insert(index, spawn)

        self._on_spawn_selected(index)
        self._status_label.setText("已添加怪物，请在右侧选择怪物类型")
        log.info(f"添加怪物 {index + 1}")

    def _on_spawn_delete(self, index: int) -> None:
        sub_wave = self._current_sub_wave()
        if sub_wave is None:
            return

        del sub_wave.spawns[index]
        self._spawn_index = None

        if sub_wave.spawns:
            self._on_spawn_selected(min(index, len(sub_wave.spawns) - 1))
        else:
            self._refresh_spawns()
            self._panel_stack.setCurrentIndex(2)

        self._status_label.setText(f"已删除怪物 {index + 1}")
        log.info(f"删除怪物 {index + 1}")

    def _on_spawn_moved(self, index: int, time: int) -> None:
        sub_wave = self._current_sub_wave()
        if sub_wave is None or index <= 0:
            return

        times = self._spawn_times(sub_wave.spawns)
        sub_wave.spawns[index - 1].interval_next = max(0, time - times[index - 1])

        self._refresh_spawns()
        self._status_label.setText(
            f"怪物 {index} 的下一批延迟调整为 {sub_wave.spawns[index - 1].interval_next}"
        )

    def _on_spawn_cleared(self) -> None:
        self._spawn_index = None
        self._panel_stack.setCurrentIndex(2)

    # endregion

    # region 属性面板

    def _fill_sub_wave_panel(self) -> None:
        sub_wave = self._current_sub_wave()
        if sub_wave is None:
            return

        self._path_index_spin.blockSignals(True)
        self._path_index_spin.setValue(sub_wave.path_index)
        self._path_index_spin.blockSignals(False)

        self._some_flying_check.blockSignals(True)
        self._some_flying_check.setChecked(sub_wave.some_flying)
        self._some_flying_check.blockSignals(False)

    def _fill_spawn_panel(self) -> None:
        spawn = self._current_spawn()
        if spawn is None:
            return

        widgets = (
            self._creep_combo,
            self._creep_aux_combo,
            self._max_same_spin,
            self._max_spin,
            self._interval_spin,
            self._subpath_spin,
        )
        for widget in widgets:
            widget.blockSignals(True)

        self._creep_combo.setCurrentText(
            self._monster_names.get(spawn.creep, spawn.creep)
        )
        self._creep_aux_combo.setCurrentText(
            self._monster_names.get(spawn.creep_aux, spawn.creep_aux)
        )
        self._max_same_spin.setValue(spawn.max_same)
        self._max_spin.setValue(spawn.max)
        self._interval_spin.setValue(spawn.interval)
        self._subpath_spin.setValue(spawn.subpath)

        for widget in widgets:
            widget.blockSignals(False)

    def _on_path_index_changed(self, value: int) -> None:
        sub_wave = self._current_sub_wave()
        if sub_wave:
            sub_wave.path_index = value

    def _on_some_flying_changed(self, checked: bool) -> None:
        sub_wave = self._current_sub_wave()
        if sub_wave:
            sub_wave.some_flying = checked

    def _on_creep_changed(self, text: str) -> None:
        spawn = self._current_spawn()
        if spawn is None:
            return

        if text in self._monster_ids or not text:
            spawn.creep = self._monster_ids.get(text, "")
            self._refresh_spawns()

    def _on_creep_aux_changed(self, text: str) -> None:
        spawn = self._current_spawn()
        if spawn is None:
            return

        if text in self._monster_ids or not text:
            spawn.creep_aux = self._monster_ids.get(text, "")

    def _on_max_same_changed(self, value: int) -> None:
        spawn = self._current_spawn()
        if spawn:
            spawn.max_same = value

    def _on_max_changed(self, value: int) -> None:
        spawn = self._current_spawn()
        if spawn:
            spawn.max = value

    def _on_interval_changed(self, value: int) -> None:
        spawn = self._current_spawn()
        if spawn:
            spawn.interval = value

    def _on_subpath_changed(self, value: int) -> None:
        spawn = self._current_spawn()
        if spawn:
            spawn.subpath = value

    def _on_cash_changed(self, value: int) -> None:
        self._waves_data.cash = value

    # endregion

    # region 工具栏

    def _on_tool_changed(self, tool: MouseTool) -> None:
        self._waves_timeline.set_tool(tool)
        self._sub_waves_timeline.set_tool(tool)
        self._spawns_timeline.set_tool(tool)
        self._update_tool_hint()

    def _update_tool_hint(self) -> None:
        hints = {
            MouseTool.SELECT: "选择：单击 key 选中并编辑属性，拖动 key 调整时间",
            MouseTool.ADD: "添加：点击时间轴空白处，在该时间插入 key",
            MouseTool.DELETE: "删除：点击 key 将其删除",
        }
        for tool, button in self._tool_buttons.items():
            if button.isChecked():
                self._status_label.setText(hints[tool])
                return

    def _connect_timeline(
        self,
        timeline: TimelineWidget,
        selected,
        cleared,
        added,
        deleted,
        moved,
    ) -> None:
        timeline.key_selected.connect(selected)
        timeline.selection_cleared.connect(cleared)
        timeline.add_requested.connect(added)
        timeline.delete_requested.connect(deleted)
        timeline.key_moved.connect(moved)

    # endregion

    # region 加载与保存

    def _on_load(self) -> None:
        file_path, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "选择要加载的波次文件", "", "Lua 文件 (*.lua)"
        )
        if not file_path:
            return

        self._pending_load_path = Path(file_path)

        worker = Worker(
            WorkerParams(
                operation=FileOperation.LOAD,
                file_path=Path(file_path),
            )
        )
        worker.signals.loaded.connect(self._on_waves_loaded)
        self.run_worker(worker)

    def _on_waves_loaded(self, waves_data: WavesData) -> None:
        self._waves_data = waves_data
        self._current_file = self._pending_load_path
        self._pending_load_path = None

        self._cash_spin.blockSignals(True)
        self._cash_spin.setValue(waves_data.cash)
        self._cash_spin.blockSignals(False)

        self.setWindowTitle(f"波次编辑器 - {self._current_file.name}")

        self._wave_index = None
        self._sub_wave_index = None
        self._spawn_index = None

        if waves_data.groups:
            self._on_wave_selected(0)
        else:
            self._refresh_all()
            self._panel_stack.setCurrentIndex(0)

        self._finish_message = f"已加载: {self._current_file.name}"

    def _on_save(self) -> None:
        # 校验：所有怪物必须已选择类型
        for wave_index, wave in enumerate(self._waves_data.groups):
            for sub_index, sub_wave in enumerate(wave.sub_waves):
                for spawn_index, spawn in enumerate(sub_wave.spawns):
                    if not spawn.creep:
                        QtWidgets.QMessageBox.warning(
                            self,
                            "警告",
                            f"第{wave_index + 1}波 出怪组{sub_index + 1} 的第{spawn_index + 1}个怪物未选择类型",
                        )
                        return

        if self._current_file is None:
            file_path, _ = QtWidgets.QFileDialog.getSaveFileName(
                self, "保存波次文件", "waves.lua", "Lua 文件 (*.lua)"
            )
            if not file_path:
                return

            self._current_file = Path(file_path)
            if self._current_file.suffix != ".lua":
                self._current_file = self._current_file.with_suffix(".lua")

        self._waves_data.cash = self._cash_spin.value()
        self._finish_message = f"已保存: {self._current_file.name}"

        worker = Worker(
            WorkerParams(
                operation=FileOperation.SAVE,
                file_path=self._current_file,
                waves_data=copy.deepcopy(self._waves_data),
            )
        )
        self.run_worker(worker)

    def _worker_finished(self) -> None:
        self._progress_overlay.hide_overlay()
        self._worker = None

        if self._finish_message:
            self._status_label.setText(self._finish_message)
            self._finish_message = None

    def _confirm(self, message: str) -> bool:
        return (
            QtWidgets.QMessageBox.question(self, "确认", message)
            == QtWidgets.QMessageBox.StandardButton.Yes
        )

    # endregion
