from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QGridLayout, QFrame
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from core.signal_bus import SignalBus
from widgets.custom_widgets import ImageButton


class FeatureCard(QFrame):
    """功能卡片组件"""
    def __init__(self, title, description, icon, route, parent=None):
        super().__init__(parent)
        self.route = route
        self.init_ui(title, description, icon)
    
    def init_ui(self, title, description, icon):
        """初始化UI"""
        self.setObjectName("feature-card")
        self.setStyleSheet("""
            QFrame#feature-card {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #f8f9fa);
                border: 2px solid #e2e8f0;
                border-radius: 16px;
                padding: 20px;
            }
            QFrame#feature-card:hover {
                border-color: #4299e1;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f7fafc, stop:1 #edf2f7);
            }
        """)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(180)
        
        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 图标
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("""
            font-size: 48px;
            background: transparent;
        """)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 标题
        title_label = QLabel(title)
        title_label.setStyleSheet("""
            font-size: 18px;
            font-weight: 700;
            color: #2d3748;
            background: transparent;
        """)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 描述
        desc_label = QLabel(description)
        desc_label.setStyleSheet("""
            font-size: 13px;
            color: #718096;
            background: transparent;
        """)
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc_label.setWordWrap(True)
        
        layout.addWidget(icon_label)
        layout.addWidget(title_label)
        layout.addWidget(desc_label)
        layout.addStretch()
        
        self.setLayout(layout)
    
    def mousePressEvent(self, event):
        """鼠标点击事件"""
        if event.button() == Qt.MouseButton.LeftButton:
            SignalBus().navigate.emit(self.route)
        super().mousePressEvent(event)


class MainView(QWidget):
    def __init__(self, router):
        super().__init__()
        self.router = router
        self.init_ui()

    def init_ui(self):
        self.setObjectName("page-main")
        self.setStyleSheet("""
            QWidget#page-main {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f7fafc, stop:1 #ffffff);
            }
        """)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(30)

        # 欢迎标题区域
        welcome_widget = self.create_welcome_section()
        main_layout.addWidget(welcome_widget)
        
        # 功能卡片区域
        cards_widget = self.create_features_section()
        main_layout.addWidget(cards_widget)
        
        main_layout.addStretch()

        self.setLayout(main_layout)
    
    def create_welcome_section(self):
        """创建欢迎区域"""
        widget = QFrame()
        widget.setStyleSheet("background: transparent; border: none;")
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # 主标题
        title = QLabel("🎓 欢迎使用研究成果展示平台")
        title.setStyleSheet("""
            font-size: 32px;
            font-weight: 700;
            color: #1a202c;
            background: transparent;
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 副标题
        subtitle = QLabel("探索实验室的最新研究成果与创新技术")
        subtitle.setStyleSheet("""
            font-size: 16px;
            color: #718096;
            background: transparent;
        """)
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(title)
        layout.addWidget(subtitle)
        
        widget.setLayout(layout)
        return widget
    
    def create_features_section(self):
        """创建功能卡片区域"""
        widget = QFrame()
        widget.setStyleSheet("background: transparent; border: none;")
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        
        # 区域标题
        section_title = QLabel("📌 快速访问")
        section_title.setStyleSheet("""
            font-size: 20px;
            font-weight: 600;
            color: #2d3748;
            background: transparent;
            padding-left: 10px;
        """)
        layout.addWidget(section_title)
        
        # 卡片网格
        grid_layout = QGridLayout()
        grid_layout.setSpacing(20)
        
        # 功能卡片配置
        features = [
            {
                "title": "图片处理",
                "description": "上传图片并使用AI模型进行智能处理",
                "icon": "🖼️",
                "route": "image_process"
            },
            {
                "title": "模型库",
                "description": "浏览和探索实验室开发的AI模型",
                "icon": "🤖",
                "route": "model_list"
            },
            {
                "title": "数据集浏览",
                "description": "查看和管理研究使用的数据集",
                "icon": "📊",
                "route": "dataset_list"
            },
            {
                "title": "模型演示",
                "description": "实时体验模型的推理效果",
                "icon": "⚡",
                "route": "model_demo"
            }
        ]
        
        # 创建卡片（2x2 网格）
        for idx, feature in enumerate(features):
            card = FeatureCard(
                title=feature["title"],
                description=feature["description"],
                icon=feature["icon"],
                route=feature["route"]
            )
            row = idx // 2
            col = idx % 2
            grid_layout.addWidget(card, row, col)
        
        # 设置列拉伸
        grid_layout.setColumnStretch(0, 1)
        grid_layout.setColumnStretch(1, 1)
        
        layout.addLayout(grid_layout)
        widget.setLayout(layout)
        return widget