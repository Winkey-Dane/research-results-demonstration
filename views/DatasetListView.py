from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                            QFrame, QScrollArea, QGridLayout)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap, QCursor
from core.signal_bus import SignalBus
import os

from ptypes.page_type import PageType
from utils.path_util import resource_path
from views.navigation_frame import NavigationFrame


class DatasetCard(QFrame):
    """数据集卡片组件"""
    clicked = pyqtSignal(str)  # 点击时发送数据集名称
    
    def __init__(self, dataset_data, parent=None):
        super().__init__(parent)
        self.dataset_data = dataset_data
        self.init_ui()
    
    def init_ui(self):
        self.setObjectName("dataset-card")
        self.setStyleSheet("""
            QFrame#dataset-card {
                background: white;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                padding: 15px;
            }
            QFrame#dataset-card:hover {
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
        icon_path = os.path.join(resource_path("assets/web/static/images"), self.dataset_data["icon_path"])
        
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
        
        name_label = QLabel(self.dataset_data["name"])
        name_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #212529;
            background: transparent;
        """)
        name_label.setWordWrap(False)
        
        type_label = QLabel(self.dataset_data["type"])
        type_label.setStyleSheet("""
            background: #d4edda;
            color: #155724;
            padding: 2px 8px;
            border-radius: 3px;
            font-size: 11px;
        """)
        type_label.setFixedHeight(20)
        
        title_layout.addWidget(name_label)
        title_layout.addWidget(type_label)
        title_layout.addStretch()
        
        # 描述
        desc_label = QLabel(self.dataset_data["desc"])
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
            self.clicked.emit(self.dataset_data["name"])
        super().mousePressEvent(event)


class DatasetListView(NavigationFrame):
    """数据集列表展示页（对应 Right02）"""
    
    def __init__(self):
        super().__init__(PageType.DATASET_PREVIEW)
        self.init_ui()
    
    def init_ui(self):
        self.setObjectName("page-dataset-list")
        self.setStyleSheet("""
            QWidget#page-dataset-list {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f7fafc, stop:1 #ffffff);
            }
        """)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(25)
        
        # 标题
        title = QLabel("📊 数据集浏览")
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
        
        # 数据集数据
        datasets = [
            {
                "name": "ImageNet-1K",
                "type": "图像分类",
                "desc": "包含120万张图像，覆盖1000个类别，是计算机视觉领域的基准数据集。",
                "icon_path": "icons/right01/01.png",
                "dataset_type": "SAR"  # 对应SAR数据集
            },
            {
                "name": "COCO 2017",
                "type": "目标检测",
                "desc": "包含12万张图像，标注了目标检测、分割、关键点等信息。",
                "icon_path": "icons/right01/01.png",
                "dataset_type": "Visible"  # 对应Visible数据集
            },
            {
                "name": "MNIST",
                "type": "手写数字",
                "desc": "包含6万张训练图像和1万张测试图像，用于手写数字识别任务。",
                "icon_path": "icons/right01/01.png",
                "dataset_type": None
            },
            {
                "name": "CIFAR-10",
                "type": "图像分类",
                "desc": "包含5万张训练图像和1万张测试图像，分为10个类别。",
                "icon_path": "icons/right01/01.png",
                "dataset_type": None
            },
            {
                "name": "IMDb",
                "type": "文本情感",
                "desc": "包含5万条电影评论，用于情感分析任务（正面/负面分类）。",
                "icon_path": "icons/right01/01.png",
                "dataset_type": None
            },
            {
                "name": "Kinetics-400",
                "type": "视频动作",
                "desc": "包含400个人类动作类别的视频数据集，每个类别至少有400个视频片段。",
                "icon_path": "icons/right01/01.png",
                "dataset_type": None
            }
        ]
        
        # 保存数据集信息供点击事件使用
        self.datasets_info = {ds["name"]: ds for ds in datasets}
        
        # 创建卡片（2列布局）
        for idx, dataset in enumerate(datasets):
            card = DatasetCard(dataset)
            card.clicked.connect(self.on_dataset_click)
            row = idx // 2
            col = idx % 2
            cards_layout.addWidget(card, row, col)
        
        # 设置列拉伸
        cards_layout.setColumnStretch(0, 1)
        cards_layout.setColumnStretch(1, 1)
        
        cards_widget.setLayout(cards_layout)
        scroll_area.setWidget(cards_widget)
        
        main_layout.addWidget(title)
        main_layout.addWidget(scroll_area)
        
        self.setLayout(main_layout)
    
    def on_dataset_click(self, dataset_name):
        """数据集卡片点击事件"""
        print(f"点击了数据集: {dataset_name}")
        
        # 根据数据集名称跳转到对应的数据集浏览页
        dataset_info = self.datasets_info.get(dataset_name)
        if dataset_info and dataset_info.get("dataset_type"):
            # 跳转到数据集浏览页，并传递数据集类型参数
            SignalBus().navigate.emit(f'dataset_gallery:{dataset_info["dataset_type"]}')
        else:
            print(f"数据集 {dataset_name} 待开发")

