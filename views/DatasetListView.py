from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                            QFrame, QScrollArea, QGridLayout)
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QUrl
from PyQt6.QtGui import QPixmap, QCursor, QFont
from PyQt6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
from qfluentwidgets import (CardWidget, SubtitleLabel, TitleLabel, BodyLabel, CaptionLabel,
                           SmoothScrollArea, FluentIcon, IconWidget, TransparentToolButton)
from core.signal_bus import SignalBus
import os

from ptypes.page_type import PageType
from utils.path_util import resource_path
from views.navigation_frame import NavigationFrame


class DatasetCard(CardWidget):
    """数据集卡片组件 - Fluent Design"""
    datasetClicked = pyqtSignal(str)  # 点击时发送数据集名称（使用不同的信号名避免冲突）
    
    def __init__(self, dataset_data, parent=None):
        super().__init__(parent)
        self.dataset_data = dataset_data
        self.init_ui()
        # 连接 CardWidget 的 clicked 信号到我们的处理函数
        self.clicked.connect(self._on_card_clicked)
    
    def _on_card_clicked(self):
        """卡片被点击时触发"""
        self.datasetClicked.emit(self.dataset_data["name"])
    
    def init_ui(self):
        self.setBorderRadius(8)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setMinimumHeight(120)
        self.setMaximumHeight(140)
        
        layout = QHBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 16, 20, 16)
        
        # 图标 - 使用 IconWidget
        icon_container = QFrame()
        icon_container.setFixedSize(56, 56)
        icon_container.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(0, 120, 212, 0.1),
                    stop:1 rgba(0, 120, 212, 0.05));
                border-radius: 8px;
            }
        """)
        
        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        
        # 使用 Fluent 图标
        icon_widget = IconWidget(FluentIcon.FOLDER, icon_container)
        icon_widget.setFixedSize(32, 32)
        icon_layout.addWidget(icon_widget, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # 右侧信息区域
        info_layout = QVBoxLayout()
        info_layout.setSpacing(8)
        info_layout.setContentsMargins(0, 0, 0, 0)
        
        # 标题行（名称 + 类型标签）
        title_layout = QHBoxLayout()
        title_layout.setSpacing(12)
        
        name_label = SubtitleLabel(self.dataset_data["name"])
        
        # 类型标签
        type_frame = QFrame()
        type_frame.setMinimumHeight(26)  # 使用 minimum 而不是 fixed，避免裁剪
        type_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(0, 200, 83, 0.15),
                    stop:1 rgba(0, 200, 83, 0.1));
                border-radius: 4px;
            }
        """)
        type_layout = QHBoxLayout(type_frame)
        type_layout.setContentsMargins(10, 4, 10, 4)  # 添加垂直边距，避免文字被裁剪
        type_layout.setSpacing(0)
        type_label = CaptionLabel(self.dataset_data["type"])
        type_label.setStyleSheet("color: #107C10; background: transparent;")
        type_layout.addWidget(type_label)
        
        title_layout.addWidget(name_label)
        title_layout.addWidget(type_frame)
        title_layout.addStretch()
        
        # 描述
        desc_label = BodyLabel(self.dataset_data["desc"])
        desc_label.setWordWrap(True)
        desc_label.setMaximumHeight(50)
        
        info_layout.addLayout(title_layout)
        info_layout.addWidget(desc_label)
        info_layout.addStretch()
        
        layout.addWidget(icon_container)
        layout.addLayout(info_layout, 1)


class DatasetListView(NavigationFrame):
    """数据集列表展示页 - Fluent Design"""
    
    def __init__(self):
        super().__init__(PageType.DATASET_PREVIEW)
        self.network_manager = QNetworkAccessManager(self)
        self.banner_pixmap = None
        self.init_ui()
        self.load_banner_image()
    
    def init_ui(self):
        # objectName 已由 NavigationFrame 构造函数设置为 "dataset_preview"
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Banner 容器 - 响应式横向填充
        self.banner_container = QFrame()
        self.banner_container.setFixedHeight(280)
        self.banner_container.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(0, 120, 212, 0.8),
                    stop:1 rgba(0, 90, 158, 0.9));
            }
        """)
        
        banner_layout = QVBoxLayout(self.banner_container)
        banner_layout.setContentsMargins(0, 0, 0, 0)
        
        # Banner 图片标签（作为背景）
        self.banner_label = QLabel(self.banner_container)
        self.banner_label.setScaledContents(False)
        self.banner_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.banner_label.setGeometry(0, 0, self.width(), 280)
        self.banner_label.lower()  # 放到最底层
        
        # Banner 内容叠加层
        overlay_widget = QWidget()
        overlay_widget.setStyleSheet("background: transparent;")
        overlay_layout = QVBoxLayout(overlay_widget)
        overlay_layout.setContentsMargins(48, 32, 48, 32)
        overlay_layout.setSpacing(12)
        
        # 标题
        title_label = TitleLabel("数据集资源中心")
        title_label.setStyleSheet("""
            QLabel {
                color: white;
            background: transparent;
                font-size: 32px;
                font-weight: 600;
            }
        """)
        
        # 副标题
        subtitle_label = BodyLabel("浏览和访问高质量的研究数据集")
        subtitle_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.9);
                background: transparent;
                font-size: 16px;
            }
        """)
        
        overlay_layout.addWidget(title_label)
        overlay_layout.addWidget(subtitle_label)
        overlay_layout.addStretch()
        
        banner_layout.addWidget(overlay_widget)
        
        # 内容区域 - 使用 SmoothScrollArea
        scroll_area = SmoothScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        # 内容容器
        content_widget = QWidget()
        content_widget.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(48, 32, 48, 32)
        content_layout.setSpacing(24)
        
        # 数据集数据
        datasets = [
            {
                "name": "SAR遥感数据集",
                "type": "SAR图像",
                "desc": "合成孔径雷达图像数据集，包含测试集和训练集，用于SAR图像处理和分析。",
                "icon_path": "icons/right01/01.png",
                "dataset_type": "SAR"
            },
            {
                "name": "可见光数据集",
                "type": "可见光图像",
                "desc": "可见光图像数据集，包含测试集和训练集，用于可见光图像处理和分析。",
                "icon_path": "icons/right01/01.png",
                "dataset_type": "Visible"
            }
        ]
        
        # 保存数据集信息供点击事件使用
        self.datasets_info = {ds["name"]: ds for ds in datasets}
        
        # 卡片网格布局
        cards_layout = QGridLayout()
        cards_layout.setSpacing(20)
        cards_layout.setContentsMargins(0, 0, 0, 0)
        
        # 创建卡片（2列布局）
        for idx, dataset in enumerate(datasets):
            card = DatasetCard(dataset)
            card.datasetClicked.connect(self.on_dataset_click)  # 使用 datasetClicked 信号
            row = idx // 2
            col = idx % 2
            cards_layout.addWidget(card, row, col)
        
        # 设置列拉伸
        cards_layout.setColumnStretch(0, 1)
        cards_layout.setColumnStretch(1, 1)
        
        content_layout.addLayout(cards_layout)
        content_layout.addStretch()
        
        scroll_area.setWidget(content_widget)
        
        # 添加到主布局
        main_layout.addWidget(self.banner_container)
        main_layout.addWidget(scroll_area, 1)
        
    def load_banner_image(self):
        """从 URL 加载 Banner 图片"""
        url = QUrl("https://images.unsplash.com/photo-1598194501777-edbff942e501?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&q=80&w=3269")
        request = QNetworkRequest(url)
        reply = self.network_manager.get(request)
        reply.finished.connect(lambda: self.on_banner_loaded(reply))
    
    def on_banner_loaded(self, reply: QNetworkReply):
        """Banner 图片加载完成"""
        if reply.error() == QNetworkReply.NetworkError.NoError:
            data = reply.readAll()
            pixmap = QPixmap()
            if pixmap.loadFromData(data):
                self.banner_pixmap = pixmap
                self.update_banner()
        else:
            print(f"加载 Banner 图片失败: {reply.errorString()}")
        reply.deleteLater()
    
    def update_banner(self):
        """更新 Banner 图片显示"""
        if self.banner_pixmap and not self.banner_pixmap.isNull():
            # 横向填充，保持宽高比裁剪
            scaled = self.banner_pixmap.scaled(
                self.banner_container.width(),
                self.banner_container.height(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )
            
            # 居中裁剪
            x = (scaled.width() - self.banner_container.width()) // 2
            y = (scaled.height() - self.banner_container.height()) // 2
            cropped = scaled.copy(x, y, self.banner_container.width(), self.banner_container.height())
            
            self.banner_label.setPixmap(cropped)
            self.banner_label.setGeometry(0, 0, self.banner_container.width(), self.banner_container.height())
    
    def resizeEvent(self, event):
        """窗口大小改变时重新调整 Banner"""
        super().resizeEvent(event)
        if self.banner_pixmap:
            self.update_banner()
    
    def on_dataset_click(self, dataset_name):
        """数据集卡片点击事件"""
        print(f"点击了数据集: {dataset_name}")
        
        # 根据数据集名称跳转到对应的数据集浏览页
        dataset_info = self.datasets_info.get(dataset_name)
        if dataset_info and dataset_info.get("dataset_type"):
            # 先跳转到数据集浏览页
            SignalBus().navigate.emit(PageType.DATASET_GALLERY)
            # 再通过数据信号传递数据集类型参数
            SignalBus().data_signal.emit("dataset_gallery", {"dataset_type": dataset_info["dataset_type"]})
        else:
            print(f"数据集 {dataset_name} 待开发")

