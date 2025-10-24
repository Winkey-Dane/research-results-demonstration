import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import os
import matplotlib

# 确保中文显示正常
matplotlib.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]


class MiddlePanel(tk.Frame):
    """中间功能区（修改为白底黑字）"""

    def __init__(self, parent, switch_right_panel, right01_class, right02_class, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.parent = parent
        self.switch_right_panel = switch_right_panel
        self.right01_class = right01_class  # 模型列表类
        self.right02_class = right02_class  # 数据集列表类

        # 核心颜色配置（改为白底黑字）
        self.bg_color = "#ffffff"  # 背景白色
        self.active_bg = "#f0f0f0"  # 选中状态灰色
        self.category_color = "#f5f5f5"  # 分类栏浅灰
        self.special_category_color = "#e0e0e0"  # 特殊分类栏稍深灰
        self.text_color = "#333333"  # 文字黑色
        self.special_text_color = "#333333"  # 特殊分类文字黑色

        self.pad_extra = 5
        # 移除粉色渐变，改用统一白色背景
        self.init_ui()

    def init_ui(self):
        self.config(
            bg=self.bg_color,  # 白色背景
            highlightthickness=0,
            padx=0,
            pady=0,
            width=120
        )
        self.grid_propagate(False)

        self.content_frame = tk.Frame(self, bg=self.bg_color, padx=0, pady=0)
        self.content_frame.pack(fill=tk.BOTH, expand=True)
        self.content_frame.grid_columnconfigure(0, weight=1)

        def get_icon(icon_name, size=(18, 18)):
            path = os.path.join("../../assets/icons", icon_name)
            if os.path.exists(path):
                return ImageTk.PhotoImage(Image.open(path).resize(size))
            return None

        self.buttons = []

        # 1. 模型分类
        self.add_category("模型", is_special=True, top_margin=5)
        plaza_icon = get_icon("gc.png")
        self.add_function_item(
            plaza_icon,
            "模型选择",
            is_active=True,
            bottom_margin=0,
            command=lambda: self.switch_right_panel(self.right01_class)
        )

        tuning_icon = get_icon("gc1.png")
        self.add_function_item(
            tuning_icon,
            "数据集选择",
            bottom_margin=0,
            command=lambda: self.switch_right_panel(self.right02_class)  # 跳转至数据集列表
        )

        inference_icon = get_icon("gc2.png")
        self.add_function_item(
            inference_icon,
            "模型推理",
            bottom_margin=0
        )

        # 2. 体验中心分类
        self.add_category("体验中心", is_special=True, top_margin=0)
        text_icon = get_icon("gc3.png")
        self.add_function_item(
            text_icon,
            "文本对话",
            bottom_margin=0
        )

        image_icon = get_icon("gc4.png")
        self.add_function_item(
            image_icon,
            "图像生成",
            bottom_margin=0
        )

        video_icon = get_icon("gc5.png")
        self.add_function_item(
            video_icon,
            "视频生成",
            bottom_margin=0
        )

        voice_icon = get_icon("gc6.png")
        self.add_function_item(voice_icon, "语音合成", bottom_margin=0)

        # 3. 账户管理分类
        self.add_category("账户管理", top_margin=5)
        verify_icon = get_icon("gc7.png")
        self.add_function_item(verify_icon, "实名认证")

        api_icon = get_icon("gc2.png")
        self.add_function_item(api_icon, "API密钥")

        level_icon = get_icon("gc3.png")
        self.add_function_item(level_icon, "等级包")

        recharge_icon = get_icon("gc4.png")
        self.add_function_item(recharge_icon, "余额充值")

        bill_icon = get_icon("gc5.png")
        self.add_function_item(bill_icon, "费用账单")

        invoice_icon = get_icon("gc6.png")
        self.add_function_item(invoice_icon, "发票开具")

        # 4. 活动中心分类
        self.add_category("活动中心", top_margin=5)
        invite_icon = get_icon("gc4.png")
        self.add_function_item(invite_icon, "我的邀请")

    def add_category(self, text, is_special=False, top_margin=5):
        row = len(self.content_frame.winfo_children())
        # 分类栏背景色（统一灰色系）
        bg_color = self.special_category_color if is_special else self.category_color
        # 分类文字颜色（统一黑色）
        text_color = self.special_text_color

        frame = tk.Frame(
            self.content_frame,
            bg=bg_color,
            height=30,
            padx=0,
            pady=0,
            highlightthickness=0
        )
        frame.grid(row=row, column=0, sticky=tk.EW, pady=(top_margin, 0), padx=0)
        frame.grid_propagate(False)

        label = tk.Label(
            frame,
            text=text,
            bg=bg_color,
            font=("SimHei", 11, "bold"),
            fg=text_color,  # 黑色文字
            anchor=tk.W,
            padx=8,
            pady=0
        )
        label.pack(side=tk.LEFT, fill=tk.X, expand=True)

    def add_function_item(self, icon, text, is_active=False, bottom_margin=0, command=None):
        row = len(self.content_frame.winfo_children())
        # 按钮背景色（白色/选中灰色）
        bg_color = self.active_bg if is_active else self.bg_color

        btn = tk.Button(
            self.content_frame,
            image=icon,
            text=text,
            compound=tk.LEFT,
            bg=bg_color,  # 白色背景
            fg=self.text_color,  # 黑色文字
            font=("SimHei", 10),
            relief=tk.FLAT,
            height=30,
            anchor=tk.W,
            padx=self.pad_extra,
            pady=0,
            borderwidth=0,
            highlightthickness=0,
            wraplength=100,
            command=command
        )
        btn.grid(row=row, column=0, sticky=tk.EW, pady=(0, bottom_margin), padx=0)
        self.buttons.append(btn)

        # 绑定选中状态切换
        btn.bind("<Button-1>", lambda e, b=btn: self.set_active(b))
        if icon:
            btn.image = icon  # 保留图标引用

    def set_active(self, active_btn):
        """更新按钮选中状态（选中为浅灰，未选中为白色）"""
        for btn in self.buttons:
            if btn == active_btn:
                btn.config(bg=self.active_bg)  # 选中状态：浅灰
            else:
                btn.config(bg=self.bg_color)  # 未选中：白色


class LeftPanel(tk.Frame):
    """左侧区域"""

    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.init_ui()

    def init_ui(self):
        self.config(bg="#555555", width=100, highlightthickness=0, padx=0, pady=0)
        self.init_buttons()

    def init_buttons(self):
        btn_container = tk.Frame(self, bg="#555555", padx=0, pady=0)
        btn_container.pack(anchor=tk.W, padx=10, pady=20)

        def get_image(img_name):
            path = os.path.join("../../assets/icons", img_name)
            if os.path.exists(path):
                return ImageTk.PhotoImage(Image.open(path).resize((40, 40)))
            return None

        img1 = get_image("home.png")
        btn1 = tk.Button(btn_container, image=img1, bg="#555555", borderwidth=1, relief=tk.SOLID)
        btn1.grid(row=0, column=0, pady=15)
        if img1: btn1.image = img1

        img2 = get_image("hexagon.png")
        btn2 = tk.Button(btn_container, image=img2, bg="#555555", borderwidth=1, relief=tk.SOLID)
        btn2.grid(row=1, column=0, pady=15)
        if img2: btn2.image = img2

        img3 = get_image("stack.png")
        btn3 = tk.Button(btn_container, image=img3, bg="#555555", borderwidth=1, relief=tk.SOLID)
        btn3.grid(row=2, column=0, pady=15)
        if img3: btn3.image = img3


def main():
    root = tk.Tk()
    root.title("数据集展示系统")
    root.geometry("1000x600")
    root.config(padx=0, pady=0)

    # 区域布局
    style = ttk.Style()
    style.configure("Custom.TPanedwindow", sashthickness=1, sashrelief=tk.FLAT, sashcolor="#555555")
    paned_window = ttk.PanedWindow(root, orient=tk.HORIZONTAL, style="Custom.TPanedwindow")
    paned_window.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

    # 左侧面板
    left_panel = LeftPanel(paned_window)
    paned_window.add(left_panel, weight=0)

    # 禁止拖动分隔条
    def block_drag(event):
        return "break"

    paned_window.bind("<Button-1>", block_drag)
    paned_window.bind("<B1-Motion>", block_drag)

    # 存储当前右侧面板引用
    current_right_panel = None

    # 导入所需模块
    from Right01 import Right01
    from Right02 import Right02
    from dataset01 import Dataset01
    from dataset02 import Dataset02

    # 数据集切换函数（供下拉列表使用）
    def switch_dataset(dataset_type):
        nonlocal current_right_panel
        if current_right_panel:
            paned_window.forget(current_right_panel)
            current_right_panel.destroy()

        if dataset_type == "SAR":
            current_right_panel = Dataset01(paned_window, switch_dataset)
        else:
            current_right_panel = Dataset02(paned_window, switch_dataset)

        paned_window.add(current_right_panel, weight=1)

    # 右侧面板总切换函数
    def switch_right_panel(panel_class, *args):
        nonlocal current_right_panel
        if current_right_panel:
            paned_window.forget(current_right_panel)
            current_right_panel.destroy()

        # 对不同面板类传递不同参数
        if panel_class in [Dataset01, Dataset02]:
            current_right_panel = panel_class(paned_window, switch_dataset, *args)
        else:
            current_right_panel = panel_class(paned_window, switch_right_panel, *args)

        paned_window.add(current_right_panel, weight=1)
        return current_right_panel

    # 中间面板（已改为白底黑字）
    middle_panel = MiddlePanel(
        paned_window,
        switch_right_panel,
        right01_class=Right01,
        right02_class=Right02
    )
    paned_window.add(middle_panel, weight=0)

    # 初始右侧面板（模型列表）
    switch_right_panel(Right01)

    root.mainloop()


if __name__ == "__main__":
    if not os.path.exists("../../assets/icons"):
        os.makedirs("../../assets/icons")
    main()