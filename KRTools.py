import json, traceback, sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
import lib.log as log
import lib.config as config
from lib.constants import BASIC_FONT
from lib.tool_datas import tool_datas
from widgets.setting_menu_widget import SettingMenuWidget

log = log.setup_logging(__name__)


class MainApplication(tk.Tk):
    """
    主应用程序类

    负责创建和管理主窗口界面，包括：
    1. 工具选择按钮
    2. 配置设置功能
    3. 文档显示区域
    """
    def __init__(self):
        """
        初始化主应用程序
        """
        super().__init__()

        # 设置应用程序图标（如果存在）
        icon_path: Path = Path("icon.ico")
        if icon_path.exists():
            try:
                self.iconbitmap(icon_path)
                log.info("✅ 加载图标")
            except Exception as e:
                log.warning(f"⚠️ 加载图标失败: {str(e)}")

        self.title("KRTools")  # 窗口标题
        self.geometry("1150x500")  # 窗口初始大小
        self.columnconfigure(0, weight=1)
        
        self.create_widgets()
        self.mainloop()

    def create_widgets(self) -> None:
        """
        创建主界面的所有组件
        """
        self.create_buttons()
        self.create_texts()

    def create_buttons(self) -> None:
        """
        创建运行各工具模块的按钮
        """
        buttons_frame: ttk.Frame = ttk.Frame(self)
        buttons_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        buttons_frame.columnconfigure(0, weight=1)

        column: int = 0
        row: int = 0
        # 为每个工具创建按钮
        for data in tool_datas.values():
            name: str = data.name

            btn_frame: ttk.Frame = ttk.Frame(buttons_frame)
            btn_frame.grid(row=row, column=column, sticky="nsew")

            # 创建运行工具的按钮
            btn: ttk.Button = ttk.Button(
                btn_frame,
                text=name,
                command=lambda m=data.module, g=data.has_gui: self.run_module(
                    m, g
                ),
                width=15,
            )
            btn.grid(row=row, column=column, padx=5, pady=5)

            column += 1

            if column == 8:
                row += 1
                column = 0

        bottom_btn_frame: ttk.Frame = ttk.Frame(buttons_frame)
        bottom_btn_frame.grid(row=row + 1, column=0, columnspan=8, pady=(10, 0))

        help_btn: ttk.Button = ttk.Button(
            bottom_btn_frame,
            text="❓ 帮助",
            command=self.open_help,
            width=15,
        )
        help_btn.pack(side=tk.LEFT, padx=5)
        
        settings_btn: ttk.Button = ttk.Button(
            bottom_btn_frame,
            text="⚙️ 全局设置",
            command=lambda: SettingMenuWidget(self),
            width=15,
        )
        settings_btn.pack(side=tk.LEFT, padx=5)

    def open_help(self) -> None:
        """
        打开帮助窗口
        """
        help_win: tk.Toplevel = tk.Toplevel(self)
        help_win.title("KRTools 帮助")
        help_win.geometry("900x700")
        help_win.transient(self)
        help_win.grab_set()
        self.center_window(help_win)

        notebook: ttk.Notebook = ttk.Notebook(help_win)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        for tool_info in tool_datas.values():
            tab: ttk.Frame = ttk.Frame(notebook)
            notebook.add(tab, text=tool_info.name)
            help_text: str = tool_info.help
            if not help_text:
                main_func: callable | None = getattr(tool_info.module, "main", None)
                help_text: str = (getattr(main_func, "__doc__", "") or "").strip()
                if not help_text:
                    help_text = "暂无帮助说明"
            self.create_help_text(tab, help_text)

        btn_frame: ttk.Frame = ttk.Frame(help_win)
        btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        close_btn: ttk.Button = ttk.Button(btn_frame, text="关闭", command=help_win.destroy)
        close_btn.pack(side=tk.RIGHT)

    def create_help_text(self, parent: ttk.Frame, content: str) -> None:
        """
        创建帮助文本区域
        """
        frame: ttk.Frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        text_widget: tk.Text = tk.Text(
            frame,
            wrap=tk.WORD,
            font=(BASIC_FONT, 12),
            spacing1=5,
            spacing3=5,
        )
        text_widget.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=text_widget.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        text_widget.config(yscrollcommand=scrollbar.set)

        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        text_widget.insert("1.0", content)
        text_widget.config(state=tk.DISABLED)

    def create_texts(self) -> None:
        """
        创建文档显示区域（README和LICENSE）
        """
        # 创建文本框容器框架
        self.texts_frame: ttk.Frame = ttk.Frame(self)
        self.texts_frame.grid(row=1, column=0, padx=10, pady=(0, 10))

        self.texts_frame.columnconfigure(0, weight=1)
        self.texts_frame.columnconfigure(1, weight=1)
        self.texts_frame.rowconfigure(0, weight=1)

        # 创建左侧文本框（显示README.md）
        self.create_readme_text()
        # 创建右侧文本框（显示LICENSE.md）
        self.create_license_text()

    def create_readme_text(self):
        """创建README文档显示区域"""
        # 创建带标签的框架
        self.readme_text_frame = ttk.LabelFrame(
            self.texts_frame, text="自述", padding=10
        )
        self.readme_text_frame.grid(row=0, column=0, padx=(0, 5))
        self.readme_text_frame.columnconfigure(0, weight=1)

        # 创建文本控件和滚动条
        self.create_text_widget(self.readme_text_frame, config.readme_file)

    def create_license_text(self):
        """创建LICENSE文档显示区域"""
        # 创建带标签的框架
        self.license_text_frame = ttk.LabelFrame(
            self.texts_frame, text="协议", padding=10
        )
        self.license_text_frame.grid(row=0, column=1, padx=(5, 0))
        self.license_text_frame.columnconfigure(0, weight=1)

        # 创建文本控件和滚动条
        self.create_text_widget(self.license_text_frame, config.license_file)

    def create_text_widget(self, parent_frame, file_name):
        """
        创建带滚动条的文本控件

        Args:
            parent_frame (ttk.Frame): 父框架
            file_name (str): 要加载的文件名
        """
        # 创建文本控件
        text_widget = tk.Text(
            parent_frame,
            wrap=tk.WORD,  # 自动换行
            font=(BASIC_FONT, 12),
            undo=True,  # 启用撤销功能
            maxundo=-1,  # 无限撤销步数
            spacing1=5,  # 行前间距
            spacing3=5,  # 行后间距
        )
        text_widget.grid(row=0, column=0, sticky="nsew")

        # 创建垂直滚动条
        scrollbar = ttk.Scrollbar(
            parent_frame, orient=tk.VERTICAL, command=text_widget.yview
        )
        scrollbar.grid(row=0, column=1, sticky="ns")

        # 配置文本控件的滚动条
        text_widget.config(yscrollcommand=scrollbar.set)

        # 加载并显示文件内容
        try:
            file_path = Path(file_name)
            if file_path.exists():
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    text_widget.insert(tk.END, content)
                    text_widget.edit_modified(False)  # 标记为未修改
                    log.info(f"✅ 加载文件: {file_name}")
            else:
                text_widget.insert(tk.END, f"文件 {file_name} 不存在")
                log.warning(f"⚠️ 文件不存在: {file_name}")
        except Exception as e:
            text_widget.insert(tk.END, f"加载文件时出错: {str(e)}")
            log.error(f"❌ 加载文件失败: {file_name} - {str(e)}")

        # 禁用文本编辑（只读模式）
        text_widget.config(state=tk.DISABLED)

        # 存储文本控件的引用
        if file_name == "README.md":
            self.readme_text = text_widget
        elif file_name == "LICENSE.md":
            self.license_text = text_widget

    def run_module(self, module, has_gui):
        """
        运行指定的工具模块

        Args:
            module: 工具模块对象
            has_gui (bool): 该模块是否有独立的GUI界面

        Process:
            1. 更新界面
            2. 检查输入目录
            3. 根据模块类型调用不同的运行方式
        """
        # 更新界面以确保所有更改已应用
        self.update_idletasks()

        # 检查输入目录是否为空（仅作为警告，不阻止执行）
        if not any(config.input_path.iterdir()):
            log.warning("⚠️ 输入目录为空，可能不会有输出内容")
            # 可选：显示警告对话框
            # messagebox.showwarning("警告", "输入目录为空，可能不会有输出内容")

        try:
            if has_gui:
                # 有GUI的模块：传递主窗口引用
                log.info(f"🔧 启动带GUI的工具: {module.__name__}")
                module.main(self)
            else:
                # 无GUI的模块：直接运行
                log.info(f"🔧 启动命令行工具: {module.__name__}")
                module.main()

        except Exception as e:
            log.error(f"❌ 工具执行失败: {module.__name__} - {str(e)}")
            traceback.print_exc()
            messagebox.showerror("错误", f"工具执行失败: {str(e)}")

    def center_window(self, window):
        """
        将窗口居中显示

        Args:
            window: 要居中的窗口
        """
        window.update_idletasks()

        # 获取屏幕尺寸
        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()

        # 获取窗口尺寸
        window_width = window.winfo_width()
        window_height = window.winfo_height()

        # 计算居中位置
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2

        # 设置窗口位置
        window.geometry(f"+{x}+{y}")


def main():
    try:
        MainApplication()

    except Exception as e:
        log.error(f"❌ 启动失败: {str(e)}")
        traceback.print_exc()
        messagebox.showerror("致命错误", f"启动失败:\n{str(e)}")


if __name__ == "__main__":
    main()
