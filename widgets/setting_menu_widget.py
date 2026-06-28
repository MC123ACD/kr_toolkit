import tkinter as tk
import json
from tkinter import ttk, messagebox
from pathlib import Path
from lib.tool_datas import tool_datas
import lib.config as config
import lib.log as log
from widgets.json_editor_widget import JsonEditorWidget

log = log.setup_logging(__name__)


class SettingMenuWidget(tk.Toplevel):
    """
    设置菜单类
    """

    master: tk.Misc = None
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
        for key, tool_info in tool_datas.items():
            tool_name: str = tool_info.name
            tab: ttk.Frame = ttk.Frame(notebook)
            notebook.add(tab, text=tool_name)

            # 创建JSON编辑器框架
            editor_frame: ttk.LabelFrame = ttk.LabelFrame(
                tab, text=f"{tool_name} 配置 (JSON格式)", padding=5
            )
            editor_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

            # 创建带行号的编辑器
            editor_widget: JsonEditorWidget = JsonEditorWidget(
                editor_frame, init_text=config.setting.get(key, {})
            )
            editor_text_widget: tk.Text = editor_widget.text_widget

            # 存储文本控件引用
            self.tab_text_widgets[key] = editor_text_widget

            # 为当前标签页添加重置按钮
            reset_btn: ttk.Button = ttk.Button(
                tab,
                text="重置为默认",
                command=lambda k=key, tw=editor_text_widget: self._reset_setting(k, tw),
            )
            reset_btn.pack(anchor=tk.E, padx=10, pady=(0, 5))

        # 底部按钮栏
        btn_frame: ttk.Frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        save_btn: ttk.Button = ttk.Button(
            btn_frame, text="保存所有", command=self.save_all_settings
        )
        save_btn.pack(side=tk.RIGHT, padx=5)

        cancel_btn = ttk.Button(btn_frame, text="取消", command=self.destroy)
        cancel_btn.pack(side=tk.RIGHT)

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
            log.info(f"已重置 {tool_key} 配置")
        except Exception as e:
            log.error(f"❌ 重置失败: {str(e)}")
            messagebox.showerror("错误", f"重置失败: {str(e)}")

    def save_all_settings(self) -> None:
        """
        保存所有工具的配置到文件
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
            with open(config.setting_file, "w", encoding="utf-8") as f:
                json.dump(config.setting, f, indent=4, ensure_ascii=False)

            messagebox.showinfo("成功", "所有配置已保存")
            self.destroy()
        except json.JSONDecodeError as e:
            messagebox.showerror("JSON错误", f"格式错误: {str(e)}")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {str(e)}")
