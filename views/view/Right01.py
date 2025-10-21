import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import os

# 确保中文显示正常
import matplotlib

matplotlib.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]


class Right01(tk.Frame):
    def __init__(self, parent, switch_func, *args, **kwargs):  # 新增 switch_func 参数
        super().__init__(parent, *args, **kwargs)
        self.parent = parent
        self.switch_func = switch_func  # 保存跳转函数（便于后续扩展）
        self.init_ui()

    def init_ui(self):
        self.config(bg="#f8f9fa", padx=20, pady=20)

        self.card_container = tk.Frame(self, bg="#f8f9fa")
        self.card_container.pack(fill=tk.BOTH, expand=True)

        self.card_container.grid_columnconfigure(0, weight=1)
        self.card_container.grid_columnconfigure(1, weight=1)

        # 模型数据列表（保留名称用于跳转）
        models = [
            {
                "name": "convnextv2-pico-1k-224",
                "type": "视觉分类",
                "desc": "ConvNeXt V2模型使用FCMAE框架进行预训练，并在分辨率为224x224的ImageNet-1K数据集上进行了微调。",
                "icon_path": "icons/right01/01.png"
            },
            {
                "name": "DeepSeek-R1-Distill-Qwen-1.5B",
                "type": "基础模型应用",
                "desc": "DeepSeek-R1-Distill-Qwen-1.5B",
                "icon_path": "icons/right01/01.png"
            },
            {
                "name": "videomae-base",
                "type": "视觉分类",
                "desc": "VideoMAE 模型在 Kinetics-400 数据集上以自监督方式进行了 1600 轮预训练。",
                "icon_path": "icons/model_icon.png"
            },
            {
                "name": "efficientnet-b0",
                "type": "视觉分类",
                "desc": "在 ImageNet-1k 上以 224x224 的分辨率训练的 EfficientNet 模型。",
                "icon_path": "icons/model_icon.png"
            },
            {
                "name": "MiniCPM4",
                "type": "文本生成",
                "desc": "MiniCPM4系列是专为终端设备设计的高效大语言模型（LLMs）。",
                "icon_path": "icons/model_icon.png"
            },
            {
                "name": "resnet-tiny-mnist",
                "type": "视觉分类",
                "desc": "一个小型的Resnet模型用于MNIST数据集。在验证集上达到了0.985的准确率。",
                "icon_path": "icons/model_icon.png"
            }
        ]

        # 生成卡片并绑定点击事件
        row = 0
        col = 0
        for model in models:
            self.create_card(row, col, model)
            col += 1
            if col > 1:
                col = 0
                row += 1

    def create_card(self, row, col, model_data):
        # 创建卡片框架
        card = tk.Frame(
            self.card_container,
            bg="white",
            relief=tk.RAISED,
            bd=1,
            padx=10,
            pady=10
            # 增加光标样式，提示可点击
        )
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        card.config(cursor="hand2")  # 鼠标悬停时显示手型光标，提示可点击

        # 绑定点击事件：点击卡片时触发跳转，传入模型名称
        card.bind("<Button-1>", lambda e, name=model_data["name"]: self.on_card_click(name))

        # 卡片内容（图标、名称、类型、描述）
        icon = tk.Label(card, bg="white")
        if os.path.exists(model_data["icon_path"]):
            img = Image.open(model_data["icon_path"]).resize((40, 40), Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            icon.config(image=photo)
            icon.image = photo
        icon.grid(row=0, column=0, rowspan=2, padx=5, pady=5)

        name_label = tk.Label(
            card,
            text=model_data["name"],
            bg="white",
            font=("SimHei", 10, "bold")
        )
        name_label.grid(row=0, column=1, sticky="w", padx=5)

        type_label = tk.Label(
            card,
            text=model_data["type"],
            bg="#e6f7ff",
            fg="#007bff",
            font=("SimHei", 8),
            padx=3,
            pady=1
        )
        type_label.grid(row=0, column=2, sticky="w", padx=5)

        desc_label = tk.Label(
            card,
            text=model_data["desc"],
            bg="white",
            font=("SimHei", 9),
            wraplength=300,
            justify=tk.LEFT
        )
        desc_label.grid(row=1, column=1, columnspan=2, sticky="w", padx=5, pady=(0, 5))

        # 让卡片内的组件忽略鼠标事件，确保点击卡片任意位置都能触发事件
        for widget in card.winfo_children():
            widget.bind("<Button-1>", lambda e: "break")  # 阻止事件冒泡

    def on_card_click(self, model_name):
        """卡片点击事件：通知主程序跳转到模型详情页"""
        # 通过事件通知主程序，传递模型名称
        self.event_generate(f"<<ModelClick:{model_name}>>")