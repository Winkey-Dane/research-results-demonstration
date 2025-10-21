import tkinter as tk
from PIL import Image, ImageTk
import os

class Right02(tk.Frame):
    def __init__(self, parent, switch_func, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.parent = parent
        self.switch_func = switch_func  # 保存跳转函数
        self.init_ui()

    def init_ui(self):
        self.config(bg="#f8f9fa", padx=20, pady=20)

        # 标题
        title_label = tk.Label(
            self,
            text="数据集列表",
            font=("SimHei", 16, "bold"),
            bg="#f8f9fa",
            fg="#333333"
        )
        title_label.pack(pady=(0, 20), anchor=tk.W)

        self.card_container = tk.Frame(self, bg="#f8f9fa")
        self.card_container.pack(fill=tk.BOTH, expand=True)

        self.card_container.grid_columnconfigure(0, weight=1)
        self.card_container.grid_columnconfigure(1, weight=1)

        # 数据集数据
        datasets = [
            {
                "name": "ImageNet-1K",
                "type": "图像分类",
                "desc": "包含120万张图像，覆盖1000个类别，是计算机视觉领域的基准数据集。",
                "icon_path": "icons/right01/01.png"
            },
            {
                "name": "COCO 2017",
                "type": "目标检测",
                "desc": "包含12万张图像，标注了目标检测、分割、关键点等信息。",
                "icon_path": "icons/right01/01.png"
            },
            {
                "name": "MNIST",
                "type": "手写数字",
                "desc": "包含6万张训练图像和1万张测试图像，用于手写数字识别任务。",
                "icon_path": "icons/right01/01.png"
            },
            {
                "name": "CIFAR-10",
                "type": "图像分类",
                "desc": "包含5万张训练图像和1万张测试图像，分为10个类别。",
                "icon_path": "icons/right01/01.png"
            },
            {
                "name": "IMDb",
                "type": "文本情感",
                "desc": "包含5万条电影评论，用于情感分析任务（正面/负面分类）。",
                "icon_path": "icons/right01/01.png"
            },
            {
                "name": "Kinetics-400",
                "type": "视频动作",
                "desc": "包含400个人类动作类别的视频数据集，每个类别至少有400个视频片段。",
                "icon_path": "icons/right01/01.png"
            }
        ]

        # 生成数据集卡片
        row = 0
        col = 0
        for dataset in datasets:
            self.create_card(row, col, dataset)
            col += 1
            if col > 1:
                col = 0
                row += 1

    def create_card(self, row, col, dataset_data):
        # 卡片框架
        card = tk.Frame(
            self.card_container,
            bg="white",
            relief=tk.RAISED,
            bd=1,
            padx=10,
            pady=10,
            cursor="hand2"
        )
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

        # --------------------------
        # 关键：统一处理卡片内所有点击事件
        # --------------------------
        def on_card_click(event):
            """无论点击卡片内哪个位置，都触发跳转"""
            self.on_card_click(dataset_data["name"])

        # 1. 给卡片本身绑定点击事件
        card.bind("<Button-1>", on_card_click)

        # 2. 给所有子组件绑定相同事件（覆盖子组件的默认响应）
        # （先创建所有子组件，再批量绑定）

        # --------------------------
        # 卡片内容（图标、名称、类型、描述）
        # --------------------------
        icon = tk.Label(card, bg="white")
        if os.path.exists(dataset_data["icon_path"]):
            img = Image.open(dataset_data["icon_path"]).resize((40, 40), Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            icon.config(image=photo)
            icon.image = photo
        else:
            icon.config(text="无图标", font=("SimHei", 8), fg="#999")
        icon.grid(row=0, column=0, rowspan=2, padx=5, pady=5)

        name_label = tk.Label(
            card,
            text=dataset_data["name"],
            bg="white",
            font=("SimHei", 10, "bold")
        )
        name_label.grid(row=0, column=1, sticky="w", padx=5)

        type_label = tk.Label(
            card,
            text=dataset_data["type"],
            bg="#d4edda",
            fg="#155724",
            font=("SimHei", 8),
            padx=3,
            pady=1
        )
        type_label.grid(row=0, column=2, sticky="w", padx=5)

        desc_label = tk.Label(
            card,
            text=dataset_data["desc"],
            bg="white",
            font=("SimHei", 9),
            wraplength=300,
            justify=tk.LEFT
        )
        desc_label.grid(row=1, column=1, columnspan=2, sticky="w", padx=5, pady=(0, 5))

        # --------------------------
        # 批量绑定子组件事件：将点击转发给卡片
        # --------------------------
        for widget in card.winfo_children():
            # 子组件被点击时，触发卡片的点击事件
            widget.bind("<Button-1>", lambda e: card.event_generate("<Button-1>"))

    def on_card_click(self, dataset_name):
        """点击卡片跳转至对应数据集界面"""
        if dataset_name == "ImageNet-1K":
            self.switch_func(Dataset01)  # 跳转至SAR数据集界面
        elif dataset_name == "COCO 2017":
            self.switch_func(Dataset02)  # 跳转至Visible数据集界面
        else:
            print(f"数据集 {dataset_name} 待开发")

# 避免循环导入（放在文件末尾）
from dataset01 import Dataset01
from dataset02 import Dataset02