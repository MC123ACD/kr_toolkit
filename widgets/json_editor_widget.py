import tkinter as tk
import tkinter.ttk as ttk
import json
import lib.log as log

log = log.setup_logging(__name__)


class JsonEditorWidget(tk.Frame):
    """
    JSON编辑器类
    """

    master: tk.Misc = None
    text_widget: tk.Text = None
    line_numbers: tk.Text = None

    def __init__(self, master: tk.Misc, init_text: dict):
        """
        创建带行号的JSON编辑器
        """
        super().__init__(master)
        self.pack(fill=tk.BOTH, expand=True)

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
        创建行号显示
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
        line_numbers.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.line_numbers = line_numbers

    def _create_editor(self) -> None:
        """
        创建编辑器区域
        """
        # 编辑器区域
        editor_container: ttk.Frame = ttk.Frame(self)
        editor_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        v_scroll: ttk.Scrollbar = ttk.Scrollbar(editor_container, orient=tk.VERTICAL)
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        h_scroll: ttk.Scrollbar = ttk.Scrollbar(editor_container, orient=tk.HORIZONTAL)
        h_scroll.pack(side=tk.BOTTOM, fill=tk.X)

        text_widget: tk.Text = tk.Text(
            editor_container,
            wrap=tk.NONE,
            font=("Consolas", 11),
            undo=True,
            maxundo=-1,
            yscrollcommand=v_scroll.set,
            xscrollcommand=h_scroll.set,
            padx=10,
            pady=10,
        )
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        v_scroll.config(command=text_widget.yview)
        h_scroll.config(command=text_widget.xview)

        text_widget.bind("<KeyRelease>", self._update_line_numbers)
        text_widget.bind("<MouseWheel>", self._update_line_numbers)
        text_widget.bind("<Button-1>", self._update_line_numbers)
        v_scroll.bind("<MouseWheel>", self._update_line_numbers)
        v_scroll.bind("<Button-1>", self._update_line_numbers)
        v_scroll.bind("<B1-Motion>", self._update_line_numbers)
        h_scroll.bind("<MouseWheel>", self._update_line_numbers)
        h_scroll.bind("<Button-1>", self._update_line_numbers)
        h_scroll.bind("<B1-Motion>", self._update_line_numbers)

        self.text_widget = text_widget
        # 初始更新行号
        self._update_line_numbers()

    def _update_line_numbers(self, event: tk.Event | None = None) -> None:
        """
        更新行号显示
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
