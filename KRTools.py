import json, traceback, sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
from lib.utils import center_window
from lib.log import setup_logger
import lib.config as config
from lib.constants import BASIC_FONT
from lib.tool_datas import tool_datas

log = setup_logger(__name__)


class JsonEditorWidget(tk.Frame):
    """
    JSON编辑器类。
    """

    text_widget: tk.Text = None
    line_numbers: tk.Text = None

    def __init__(self, master: tk.Misc, init_text: dict):
        """
        创建带行号的JSON编辑器。
        """
        super().__init__(master)

        # 创建行号显示
        self._create_line_numbers()
        # 创建编辑器区域
        self._create_editor()

        # 插入初始内容
        if isinstance(init_text, dict):
            formatted: str = json.dumps(
                init_text, indent=4, ensure_ascii=False, sort_keys=True
            )
        else:
            formatted: str = str(init_text)
        self.text_widget.insert("1.0", formatted)

    def _create_line_numbers(self) -> None:
        """
        创建行号显示。
        """
        # 行号区域
        line_numbers_frame: ttk.Frame = ttk.Frame(self, width=40)
        line_numbers_frame.pack(side=tk.LEFT, fill=tk.Y)
        line_numbers_frame.pack_propagate(False)

        line_numbers: tk.Text = tk.Text(
            line_numbers_frame,
            width=4,
            height=1,
            font=("Consolas", 11),
            bg="#f0f0f0",
            fg="#666666",
            state=tk.DISABLED,
            wrap=tk.NONE,
            relief=tk.FLAT,
            borderwidth=0,
            padx=10,
            pady=10,
        )
        line_numbers.pack(side=tk.LEFT, fill=tk.Y, expand=True)
        self.line_numbers = line_numbers

    def _create_editor(self) -> None:
        """
        创建编辑器区域。
        """
        # 编辑器区域
        editor_container: ttk.Frame = ttk.Frame(self)
        editor_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        v_scrollbar: ttk.Scrollbar = ttk.Scrollbar(editor_container, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        h_scrollbar: ttk.Scrollbar = ttk.Scrollbar(
            editor_container, orient=tk.HORIZONTAL
        )
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)

        text_widget: tk.Text = tk.Text(
            editor_container,
            wrap=tk.NONE,
            font=("Consolas", 11),
            undo=True,
            maxundo=-1,
            yscrollcommand=v_scrollbar.set,
            xscrollcommand=h_scrollbar.set,
            padx=10,
            pady=10,
        )
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        v_scrollbar.config(command=text_widget.yview)
        h_scrollbar.config(command=text_widget.xview)

        text_widget.bind("<KeyRelease>", self.update_line_numbers)
        text_widget.bind("<MouseWheel>", self.update_line_numbers)
        text_widget.bind("<Button-1>", self.update_line_numbers)
        v_scrollbar.bind("<MouseWheel>", self.update_line_numbers)
        v_scrollbar.bind("<Button-1>", self.update_line_numbers)
        v_scrollbar.bind("<B1-Motion>", self.update_line_numbers)
        h_scrollbar.bind("<MouseWheel>", self.update_line_numbers)
        h_scrollbar.bind("<Button-1>", self.update_line_numbers)
        h_scrollbar.bind("<B1-Motion>", self.update_line_numbers)

        self.text_widget = text_widget
        # 初始更新行号
        self.update_line_numbers()

    def update_line_numbers(self, event: tk.Event | None = None) -> None:
        """
        更新行号显示。
        """
        line_numbers: tk.Text = self.line_numbers
        # 获取总行数
        line_count: int = self.text_widget.index(tk.END).split(".")[0]

        # 生成行号文本
        line_numbers.config(state=tk.NORMAL)
        line_numbers.delete("1.0", tk.END)

        for i in range(1, int(line_count)):
            line_numbers.insert(tk.END, f"{i}\n")

        line_numbers.config(state=tk.DISABLED)

        # 同步滚动
        top, _ = self.text_widget.yview()
        line_numbers.yview_moveto(top)


class HelpWindow(tk.Toplevel):
    """
    帮助窗口类。
    """

    def __init__(self, master: tk.Misc | None = None):
        super().__init__(master)
        self.title("KRTools 帮助")
        self.geometry("900x500")
        self.transient(master)
        self.grab_set()

        notebook: ttk.Notebook = ttk.Notebook(self)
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
            self._create_help_text(tab, help_text)

        btn_frame: ttk.Frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        close_btn: ttk.Button = ttk.Button(btn_frame, text="关闭", command=self.destroy)
        close_btn.pack(side=tk.RIGHT)

    def _create_help_text(self, parent: ttk.Frame, content: str) -> None:
        """
        创建帮助文本区域
        """
        scroll_text_widget: ttk.LabelFrame = ScrollTextWidget(parent, title="帮助说明")
        scroll_text_widget.insert_text(content)
        scroll_text_widget.set_text_widget_config(state=tk.DISABLED)
        scroll_text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)


class SettingWindow(tk.Toplevel):
    """
    设置菜单类。
    """

    tab_text_widgets: dict[str, tk.Text] = {}

    def __init__(self, master: tk.Misc | None = None):
        super().__init__(master)
        self.title("KRTools 全局设置")
        self.geometry("900x700")
        self.transient(master)
        self.grab_set()

        # 创建Notebook
        notebook: ttk.Notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 为每个工具创建一个标签页
        for key, tool_data in tool_datas.items():
            tool_name: str = tool_data.name
            tab: ttk.Frame = ttk.Frame(notebook)
            notebook.add(tab, text=tool_name)

            # 创建JSON编辑器框架
            editor_frame: ttk.LabelFrame = ttk.LabelFrame(
                tab, text=f"{tool_name} 配置 (JSON)", padding=5
            )
            editor_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

            # 创建带行号的编辑器
            json_editor_widget: JsonEditorWidget = JsonEditorWidget(
                editor_frame, init_text=config.setting.get(key, {})
            )
            json_editor_widget.pack(fill=tk.BOTH, expand=True)
            editor_text_widget: tk.Text = json_editor_widget.text_widget

            # 存储文本控件引用
            self.tab_text_widgets[key] = editor_text_widget

            # 为当前标签页添加重置按钮
            reset_btn: ttk.Button = ttk.Button(
                tab,
                text="重置为默认",
                command=lambda k=key, tw=json_editor_widget.text_widget: self._reset_setting(
                    k, tw
                ),
            )
            reset_btn.pack(anchor=tk.E, padx=10, pady=(0, 5))

        # 底部按钮栏
        btn_frame: ttk.Frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        save_btn: ttk.Button = ttk.Button(
            btn_frame, text="保存所有", command=self._save_all_settings
        )
        save_btn.pack(side=tk.RIGHT, padx=5)

        cancel_btn = ttk.Button(btn_frame, text="取消", command=self.destroy)
        cancel_btn.pack(side=tk.RIGHT)

    def _on_tab_changed(self, event):
        """
        当标签页被切换时执行
        """
        pass

    def _reset_setting(self, tool_key: str, text_widget: tk.Text) -> None:
        """
        将指定工具的设置重置为默认值
        """
        if not messagebox.askyesno(
            "确认", f"确定重置 {tool_datas[tool_key].name} 为默认配置吗？"
        ):
            return

        try:
            with open(config.default_setting_file, "r", encoding="utf-8") as f:
                default_all = json.load(f)
            default: dict = default_all.get(tool_key, {})
            formatted = json.dumps(
                default, indent=4, ensure_ascii=False, sort_keys=True
            )
            text_widget.delete("1.0", tk.END)
            text_widget.insert("1.0", formatted)
            config.setting[tool_key] = default
            self._save_config_setting_file()
            log.info(f"已重置 {tool_key} 配置")
        except Exception as e:
            log.error(f"❌ 重置失败: {str(e)}")
            messagebox.showerror("错误", f"重置失败: {str(e)}")

    def _save_all_settings(self) -> None:
        """
        保存所有工具的配置到文件。
        """
        try:
            # 收集每个工具的配置
            for key, text_widget in self.tab_text_widgets.items():
                content: str = text_widget.get("1.0", tk.END).strip()
                if not content:
                    continue

                # 验证JSON格式
                new_setting: dict = json.loads(content)
                if not isinstance(new_setting, dict):
                    messagebox.showerror(
                        "错误", f"{tool_datas[key].name} 的配置必须是JSON对象"
                    )
                    return
                config.setting[key] = new_setting

            # 写入文件
            self._save_config_setting_file()

            messagebox.showinfo("成功", "所有配置已保存")
        except json.JSONDecodeError as e:
            messagebox.showerror("JSON错误", f"格式错误: {str(e)}")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {str(e)}")

    def _save_config_setting_file(self) -> None:
        """
        保存指定工具的配置到文件。
        """
        with open(config.setting_file, "w", encoding="utf-8") as f:
            json.dump(config.setting, f, indent=4, ensure_ascii=False)


class ToolButtonsWidget(tk.Frame):
    """
    工具按钮区域类。
    """

    def __init__(self, master: tk.Misc, on_settings: callable) -> None:
        super().__init__(master)
        self.on_settings = on_settings
        self.columnconfigure(0, weight=1)
        self._create_buttons()

    def _create_buttons(self) -> None:
        """
        创建运行各工具模块的按钮
        """
        column: int = 0
        row: int = 0
        for data in tool_datas.values():
            name: str = data.name

            btn: ttk.Button = ttk.Button(
                self,
                text=name,
                command=lambda m=data.module, g=data.has_gui: self._run_module(m, g),
                width=15,
            )
            btn.grid(row=row, column=column, padx=5, pady=5)

            column += 1

            if column == 8:
                row += 1
                column = 0

    def _run_module(self, module, has_gui):
        """
        运行指定的工具模块。

        Args:
            module: 工具模块对象
            has_gui (bool): 该模块是否有独立的GUI界面

        Process:
            1. 更新界面
            2. 检查输入目录
            3. 根据模块类型调用不同的运行方式
        """
        self.master.update_idletasks()

        if not any(config.input_path.iterdir()):
            log.warning("⚠️ 输入目录为空，可能不会有输出内容")

        try:
            if has_gui:
                log.info(f"🔧 启动带GUI的工具: {module.__name__}")
                module.main(self.master)
            else:
                log.info(f"🔧 启动命令行工具: {module.__name__}")
                module.main()

        except Exception as e:
            log.error(f"❌ 工具执行失败: {module.__name__} - {str(e)}")
            traceback.print_exc()
            messagebox.showerror("错误", f"工具执行失败: {str(e)}")


class ScrollTextWidget(ttk.LabelFrame):
    """
    滚动文本小部件类。
    """

    text_widget: tk.Text

    def __init__(self, master: tk.Misc, title: str) -> None:
        super().__init__(master, text=title)

        # 创建垂直滚动条
        v_scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 创建文本小部件
        text_widget: tk.Text = tk.Text(
            self,
            font=(BASIC_FONT, 12),
            spacing1=5,  # 行前间距
            spacing3=5,  # 行后间距
            yscrollcommand=v_scrollbar.set,
            padx=10,
            pady=10,
        )
        text_widget.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=5, pady=5)

        v_scrollbar.config(command=text_widget.yview)
        self.text_widget = text_widget

    def set_text_widget_config(self, *args, **kwargs) -> None:
        """
        设置文本小部件的编辑状态
        """
        self.text_widget.config(*args, **kwargs)

    def insert_text(self, text: str) -> None:
        """
        插入文本到文本小部件
        """
        self.text_widget.insert(tk.END, text)

    def insert_text_from_json_file(self, json_file: Path) -> None:
        """
        从 JSON 文件插入文本到文本小部件
        """
        text_widget: tk.Text = self.text_widget

        try:
            if json_file.exists():
                with open(json_file, "r", encoding="utf-8") as f:
                    content = f.read()
                    text_widget.insert(tk.END, content)
                    text_widget.edit_modified(False)  # 标记为未修改
                    log.info(f"✅ 加载文件: {json_file}")
            else:
                log.warning(f"⚠️ 文件不存在: {json_file}")
        except Exception as e:
            text_widget.insert(tk.END, f"加载文件时出错: {str(e)}")
            log.error(f"❌ 加载文件失败: {json_file} - {str(e)}")


class MainApplication(tk.Tk):
    """
    主应用程序类。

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

        icon_path: Path = Path("icon.ico")
        if icon_path.exists():
            try:
                self.iconbitmap(icon_path)
                log.info("✅ 加载图标")
            except Exception as e:
                log.warning(f"⚠️ 加载图标失败: {str(e)}")

        self.title("KRTools")
        self.geometry("1150x500")

        self._create_widgets()
        self.mainloop()

    def _create_widgets(self) -> None:
        """
        创建主界面的所有组件。
        """
        tool_buttons_widget: ToolButtonsWidget = ToolButtonsWidget(
            self, on_settings=self._open_settings_window
        )
        tool_buttons_widget.pack()

        self._create_bottom_buttons()
        self._create_texts()

    def _create_bottom_buttons(self):
        bottom_btn_frame: ttk.Frame = ttk.Frame(self)
        bottom_btn_frame.pack(pady=10)

        help_btn: ttk.Button = ttk.Button(
            bottom_btn_frame,
            text="❓ 帮助",
            command=self._open_help_window,
            width=15,
        )
        help_btn.pack(side=tk.LEFT, padx=5)

        settings_btn: ttk.Button = ttk.Button(
            bottom_btn_frame,
            text="⚙️ 全局设置",
            command=self._open_settings_window,
            width=15,
        )
        settings_btn.pack(side=tk.LEFT, padx=5)

    def _open_help_window(self) -> None:
        """
        打开帮助窗口
        """
        help_window = HelpWindow(self)
        center_window(help_window)

    def _open_settings_window(self) -> None:
        """
        打开全局设置窗口
        """
        settings_window = SettingWindow(self)
        center_window(settings_window)

    def _create_texts(self) -> None:
        """
        创建文档显示区域（README和LICENSE）。
        """
        texts_frame: ttk.Frame = ttk.Frame(self)
        texts_frame.pack(padx=10, pady=10)

        texts_frame.columnconfigure(0, weight=1)
        texts_frame.columnconfigure(1, weight=1)
        texts_frame.rowconfigure(0, weight=1)

        readme_text = ScrollTextWidget(texts_frame, title="自述")
        readme_text.insert_text_from_json_file(config.readme_file)
        readme_text.set_text_widget_config(state=tk.DISABLED)
        readme_text.grid(row=0, column=0, padx=5, pady=5)

        license_text = ScrollTextWidget(texts_frame, title="协议")
        license_text.insert_text_from_json_file(config.license_file)
        license_text.set_text_widget_config(state=tk.DISABLED)
        license_text.grid(row=0, column=1, padx=5, pady=5)


def main():
    try:
        MainApplication()

    except Exception as e:
        log.error(f"❌ 启动失败: {str(e)}")
        traceback.print_exc()
        messagebox.showerror("致命错误", f"启动失败:\n{str(e)}")


if __name__ == "__main__":
    main()
