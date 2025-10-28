import asyncio

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                            QFrame, QScrollArea, QGridLayout)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QPixmap, QCursor
from core.signal_bus import SignalBus
import os

from phttp.data_hub import DataHub
from ptypes.model_info import ModelInfo
from ptypes.page_type import PageType
from utils.path_util import resource_path
from views.navigation_frame import NavigationFrame


class ModelCard(QFrame):
    """模型卡片组件"""
    clicked = pyqtSignal(int)  # 点击时发送模型名称
    
    def __init__(self, model_data: ModelInfo, parent=None):
        super().__init__(parent)
        self.model_data = model_data
        self.init_ui()
    
    def init_ui(self):
        self.setObjectName("model-card")
        self.setStyleSheet("""
            QFrame#model-card {
                background: white;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                padding: 15px;
            }
            QFrame#model-card:hover {
                border-color: #adb5bd;
                background: #f8f9fa;
            }
        """)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setMinimumHeight(100)
        self.setMaximumHeight(120)
        
        layout = QHBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # 图标
        icon_label = QLabel()
        icon_label.setFixedSize(40, 40)
        icon_path = resource_path("assets/icons/right01/01.png")
        
        if os.path.exists(icon_path):
            pixmap = QPixmap(icon_path).scaled(40, 40, Qt.AspectRatioMode.KeepAspectRatio, 
                                             Qt.TransformationMode.SmoothTransformation)
            icon_label.setPixmap(pixmap)
        else:
            icon_label.setStyleSheet("background: #e9ecef; border-radius: 4px;")
        
        # 右侧信息区域
        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)
        
        # 标题行（名称 + 类型标签）
        title_layout = QHBoxLayout()
        title_layout.setSpacing(10)
        
        name_label = QLabel(self.model_data["name"])
        name_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #212529;
            background: transparent;
        """)
        name_label.setWordWrap(False)
        
        type_label = QLabel(self.model_data["category"].value)
        type_label.setStyleSheet("""
            background: #e6f7ff;
            color: #007bff;
            padding: 2px 8px;
            border-radius: 3px;
            font-size: 11px;
        """)
        type_label.setFixedHeight(20)
        
        title_layout.addWidget(name_label)
        title_layout.addWidget(type_label)
        title_layout.addStretch()
        
        # 描述
        desc_label = QLabel(self.model_data.get("description", ""))
        desc_label.setStyleSheet("""
            font-size: 12px;
            color: #6c757d;
            background: transparent;
        """)
        desc_label.setWordWrap(True)
        desc_label.setMaximumHeight(45)
        
        info_layout.addLayout(title_layout)
        info_layout.addWidget(desc_label)
        info_layout.addStretch()
        
        layout.addWidget(icon_label)
        layout.addLayout(info_layout, 1)
        
        self.setLayout(layout)
    
    def mousePressEvent(self, event):
        """鼠标点击事件"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.model_data["id"])
        super().mousePressEvent(event)


class ModelListView(NavigationFrame):
    """模型列表展示页（对应 Right01）"""
    
    def __init__(self):
        super().__init__(PageType.MODEL_PREVIEW)
        self.init_ui()
    
    def init_ui(self):
        print("ModelListView init")
        self.setStyleSheet("""
            QWidget#page-model-list {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f7fafc, stop:1 #ffffff);
            }
        """)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(25)
        
        # 标题
        title = QLabel("🤖 模型库")
        title.setStyleSheet("""
            font-size: 28px;
            font-weight: 700;
            color: #1a202c;
            background: transparent;
        """)
        
        # 滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background: #f8f9fa;
            }
            QScrollBar:vertical {
                background: #e9ecef;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #adb5bd;
                border-radius: 5px;
            }
        """)
        
        # 卡片容器
        cards_widget = QWidget()
        cards_widget.setStyleSheet("background: transparent;")
        cards_layout = QGridLayout()
        cards_layout.setSpacing(15)
        cards_layout.setContentsMargins(0, 0, 0, 0)
        self.cards_layout = cards_layout
        
        # 模型数据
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
                "icon_path": "icons/right01/01.png"
            },
            {
                "name": "efficientnet-b0",
                "type": "视觉分类",
                "desc": "在 ImageNet-1k 上以 224x224 的分辨率训练的 EfficientNet 模型。",
                "icon_path": "icons/right01/01.png"
            },
            {
                "name": "MiniCPM4",
                "type": "文本生成",
                "desc": "MiniCPM4系列是专为终端设备设计的高效大语言模型（LLMs）。",
                "icon_path": "icons/right01/01.png"
            },
            {
                "name": "resnet-tiny-mnist",
                "type": "视觉分类",
                "desc": "一个小型的Resnet模型用于MNIST数据集。在验证集上达到了0.985的准确率。",
                "icon_path": "icons/right01/01.png"
            }
        ]

        QTimer.singleShot(0, lambda : asyncio.create_task(self.get_model_info_list()))

        # 创建卡片（2列布局）
        # for idx, model in enumerate(models):
        #     card = ModelCard(model)
        #     card.clicked.connect(self.on_model_click)
        #     row = idx // 2
        #     col = idx % 2
        #     cards_layout.addWidget(card, row, col)
        
        # 设置列拉伸
        cards_layout.setColumnStretch(0, 1)
        cards_layout.setColumnStretch(1, 1)
        
        cards_widget.setLayout(cards_layout)
        scroll_area.setWidget(cards_widget)
        
        main_layout.addWidget(title)
        main_layout.addWidget(scroll_area)
        
        self.setLayout(main_layout)

    async def get_model_info_list(self):
        model_info_list = await DataHub().get_model_info_list()
        print(model_info_list)
        for idx, model in enumerate(model_info_list):
            card = ModelCard(model)
            card.clicked.connect(self.on_model_click)
            row = idx // 2
            col = idx % 2
            self.cards_layout.addWidget(card, row, col)
    
    def on_model_click(self, model_id):
        """模型卡片点击事件"""
        print(f"点击了模型: {model_id}")
        # TODO: 实现模型详情页跳转
        SignalBus().navigate.emit("image_process")
        SignalBus().data_signal.emit("image_process", {"model_id": model_id})
