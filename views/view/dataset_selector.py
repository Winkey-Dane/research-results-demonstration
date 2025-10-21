import tkinter as tk
from tkinter import ttk


class DatasetSelector(tk.Frame):
    """数据集切换下拉列表公共组件"""

    def __init__(self, parent, switch_func, current_dataset, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.parent = parent
        self.switch_func = switch_func  # 切换界面的函数
        self.current_dataset = current_dataset  # 当前数据集类型（"SAR"或"Visible"）
        self.init_ui()

    def init_ui(self):
        self.config(bg="#f8f9fa")

        # 标签
        ttk.Label(
            self,
            text="切换数据集：",
            font=("SimHei", 10),
            background="#f8f9fa"
        ).pack(side=tk.LEFT, padx=(0, 10))

        # 下拉列表
        self.dataset_combobox = ttk.Combobox(
            self,
            values=["SAR数据集", "Visible数据集"],
            state="readonly",
            width=15,
            font=("SimHei", 10)
        )
        # 设置当前选中项
        self.dataset_combobox.current(0 if self.current_dataset == "SAR" else 1)
        self.dataset_combobox.pack(side=tk.LEFT)

        # 绑定选择事件
        self.dataset_combobox.bind("<<ComboboxSelected>>", self.on_select)

    def on_select(self, event):
        selected = self.dataset_combobox.get()
        if selected == "SAR数据集" and self.current_dataset != "SAR":
            self.switch_func("SAR")  # 切换到SAR数据集（Dataset01）
        elif selected == "Visible数据集" and self.current_dataset != "Visible":
            self.switch_func("Visible")  # 切换到Visible数据集（Dataset02）