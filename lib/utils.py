import subprocess
from pathlib import Path
import tkinter as tk
from lib.log import setup_logger

log = setup_logger(__name__)


def run_app(root, app) -> None:
    if root:
        root = tk.Toplevel(root)
        app = app(root)
        return
    else:
        root = tk.Tk()
        app = app(root)
        root.mainloop()


def clamp(
    value: float | int, min_value: float | int, max_value: float | int
) -> float | int:
    """
    将数值限制在指定范围内
    """
    return max(min_value, min(value, max_value))


def run_decompiler(
    file_path: Path | str, output_path: Path | str
) -> subprocess.CompletedProcess:
    """
    使用 luajit-decompiler 工具反编译 Lua 文件
    """
    return subprocess.run(
        [
            "bin/luajit-decompiler-v2.exe",  # Lua反编译器可执行文件
            file_path,  # 要反编译的文件路径
            "-s",  # 禁用错误弹窗（silent模式）
            "-f",  # 始终替换已存在的输出文件
            "-o",  # 输出目录
            output_path,  # 输出目录
        ],
        capture_output=True,  # 捕获标准输出和错误输出
        text=True,  # 以文本模式返回输出
    )


def save_to_dds(
    target_file: Path | str,
    output_path: Path | str,
    format: str,
    delete_temporary_png=False,
) -> subprocess.CompletedProcess:
    """
    使用 texconv 工具将 PNG 图片转换为 DDS 格式
    """
    log.info(f"✅ 保存 {target_file.stem}.dds 中...")

    # 设置输出格式
    output_format = f"{format.upper()}_UNORM"  # 无符号归一化格式

    # 执行texconv转换命令
    result: subprocess.CompletedProcess = subprocess.run(
        [
            "bin/texconv.exe",  # DirectX纹理转换工具
            "-f",  # 替换已存在的文件
            output_format,  # 指定输出格式
            "-y",  # 覆盖已存在的文件
            "-o",  # 输出目录
            output_path,  # 输出目录
            target_file,  # 输入文件
        ],
        capture_output=True,  # 捕获输出
        text=True,  # 以文本模式处理输出
    )

    # 可选：删除临时PNG文件
    if delete_temporary_png:
        if target_file.is_file():
            target_file.unlink()
            log.info(f"🗑️ 已删除临时PNG文件: {target_file.name}")

    return result


def indent(level: int) -> str:
    """
    生成指定层级的缩进字符串
    """
    return "\t" * level


def escape_lua_string(s: str) -> str:
    """
    转义 Lua 字符串中的特殊字符
    """
    if not isinstance(s, str):
        return s

    s = s.replace("\\", "\\\\")
    s = s.replace('"', '\\"')
    s = s.replace("\n", "\\n")
    s = s.replace("\r", "\\r")
    s = s.replace("\t", "\\t")
    return s


def key_to_lua(key: str) -> str:
    """
    将键名转换为 Lua 代码中的键名
    """
    return key if is_simple_key(key) else f'["{key}"]'


def value_to_lua(value) -> str:
    """
    将值转换为 Lua 代码中的值
    """
    if value is None or value == "nil":
        return "nil"
    elif isinstance(value, bool):
        return str(value).lower()
    elif isinstance(value, str) and value not in ["Z_DECALS", "Z_OBJECTS"]:
        return f'"{value}"'
    else:
        return str(value)


def is_simple_key(key: str) -> bool:
    """
    检查字符串是否为简单的标识符（符合编程语言变量命名规范）

    简单标识符的规则：
    1. 不能为空
    2. 第一个字符不能是数字
    3. 只能包含字母、数字和下划线
    """
    if not key:
        return False

    if key[0].isdigit():
        return False

    return all(c.isalnum() or c == "_" for c in key)


def center_window(window: tk.Toplevel | tk.Tk):
    """
    将窗口居中显示
    """
    window.update_idletasks()

    window_width = window.winfo_width()
    window_height = window.winfo_height()
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    # 计算相对于父窗口中央的位置
    x = (screen_width - window_width) // 2
    y = (screen_height - window_height) // 2

    # 设置窗口位置
    window.geometry(f"{window_width}x{window_height}+{x}+{y}")
