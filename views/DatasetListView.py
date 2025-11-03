from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                            QFrame, QScrollArea, QGridLayout, QStackedWidget, QLineEdit,
                            QGraphicsOpacityEffect)
from PyQt6.QtCore import (Qt, pyqtSignal, QSize, QUrl, QThread, QTimer,
                         QPropertyAnimation, QEasingCurve, QParallelAnimationGroup, QPoint)
from PyQt6.QtGui import QPixmap, QCursor, QFont
from PyQt6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
from qfluentwidgets import (CardWidget, SubtitleLabel, TitleLabel, BodyLabel, CaptionLabel,
                           SmoothScrollArea, FluentIcon, IconWidget, TransparentToolButton,
                           PushButton, ToolButton, isDarkTheme)
from core.signal_bus import SignalBus
import os
import aiohttp
import asyncio
from pathlib import Path

from ptypes.page_type import PageType
from utils.path_util import resource_path
from views.navigation_frame import NavigationFrame
from widgets.dataset_selector import DatasetSelector


# ==================== 图片加载和显示组件 ====================

class ImageLoadThread(QThread):
    """图片加载线程（支持URL和本地路径）"""
    image_loaded = pyqtSignal(str, QPixmap)
    download_progress = pyqtSignal(int, int)
    
    def __init__(self, image_paths, thumbnail_size, dataset_type="SAR"):
        super().__init__()
        self.image_paths = image_paths
        self.thumbnail_size = thumbnail_size
        self.dataset_type = dataset_type
        self._is_running = True
        
        self.download_base = Path("downloads")
        self.download_dir = self.download_base / dataset_type
        self.download_dir.mkdir(parents=True, exist_ok=True)
    
    def run(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            downloaded_count = 0
            total_count = len(self.image_paths)
            
            for idx, img_path in enumerate(self.image_paths):
                if not self._is_running:
                    break
                
                if img_path.startswith('http://') or img_path.startswith('https://'):
                    local_path = loop.run_until_complete(self.download_and_load(img_path))
                    if local_path:
                        downloaded_count += 1
                        self.download_progress.emit(downloaded_count, total_count)
                else:
                    self.load_from_local(img_path)
        finally:
            loop.close()
    
    async def download_and_load(self, url):
        try:
            filename = url.split('/')[-1]
            local_path = self.download_dir / filename
            
            if local_path.exists():
                print(f"文件已存在，跳过下载: {filename}")
                self.load_from_local(str(local_path))
                return str(local_path)
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=15)) as response:
                    image_data = await response.read()
                    
                    with open(local_path, 'wb') as f:
                        f.write(image_data)
                    print(f"下载完成: {filename}")
                    
                    pixmap = QPixmap()
                    if pixmap.loadFromData(image_data):
                        scaled = pixmap.scaled(
                            self.thumbnail_size, self.thumbnail_size,
                            Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation
                        )
                        self.image_loaded.emit(url, scaled)
                    
                    return str(local_path)
        except Exception as e:
            print(f"下载图片失败 {url}: {e}")
            return None
    
    def load_from_local(self, img_path):
        try:
            pixmap = QPixmap(img_path)
            if not pixmap.isNull():
                scaled = pixmap.scaled(
                    self.thumbnail_size, self.thumbnail_size,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.image_loaded.emit(img_path, scaled)
        except Exception as e:
            print(f"加载本地图片失败 {img_path}: {e}")
    
    def stop(self):
        self._is_running = False


class ImageThumbnail(CardWidget):
    """图片缩略图组件"""
    imageClicked = pyqtSignal(str)
    
    def __init__(self, img_path=None, thumbnail_size=150, parent=None):
        super().__init__(parent)
        self.img_path = img_path
        self.thumbnail_size = thumbnail_size
        self.init_ui()
        self.clicked.connect(self._on_card_clicked)
    
    def _on_card_clicked(self):
        if self.img_path:
            self.imageClicked.emit(self.img_path)
    
    def init_ui(self):
        self.setBorderRadius(8)
        self.setFixedSize(self.thumbnail_size + 20, self.thumbnail_size + 60)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)
        
        image_container = QFrame()
        image_container.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(247, 247, 247, 180),
                    stop:1 rgba(237, 237, 237, 180));
                border-radius: 6px;
            }
        """ if not isDarkTheme() else """
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(45, 45, 45, 180),
                    stop:1 rgba(35, 35, 35, 180));
                border-radius: 6px;
            }
        """)
        image_container.setFixedSize(self.thumbnail_size, self.thumbnail_size)
        
        image_layout = QVBoxLayout(image_container)
        image_layout.setContentsMargins(0, 0, 0, 0)
        
        self.image_label = QLabel("加载中...")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet("background: transparent; color: #888;")
        self.image_label.setFixedSize(self.thumbnail_size, self.thumbnail_size)
        
        image_layout.addWidget(self.image_label)
        
        self.name_label = CaptionLabel("")
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setWordWrap(True)
        self.name_label.setMaximumHeight(35)
        
        layout.addWidget(image_container)
        layout.addWidget(self.name_label)
    
    def set_image(self, pixmap, img_path):
        self.img_path = img_path
        self.image_label.setPixmap(pixmap)
        self.image_label.setStyleSheet("background: transparent;")
        filename = os.path.basename(img_path)
        if len(filename) > 20:
            filename = filename[:17] + "..."
        self.name_label.setText(filename)


class ImagePreviewPanel(QFrame):
    """右侧滑出的图片预览面板"""
    closed = pyqtSignal()
    
    def __init__(self, parent=None, dataset_type="SAR"):
        super().__init__(parent)
        self.img_path = None
        self.dataset_type = dataset_type
        self.download_dir = Path("downloads") / dataset_type
        self.init_ui()
        self.hide()
    
    def init_ui(self):
        self.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 0.98);
                border-left: 2px solid rgba(0, 120, 212, 0.2);
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)
        
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)
        
        self.title_label = SubtitleLabel("图片预览")
        
        close_btn = TransparentToolButton(FluentIcon.CLOSE, self)
        close_btn.setIconSize(QSize(16, 16))
        close_btn.setFixedSize(32, 32)
        close_btn.clicked.connect(self.close_panel)
        close_btn.setToolTip("关闭")
        
        header_layout.addWidget(self.title_label)
        header_layout.addStretch()
        header_layout.addWidget(close_btn)
        
        self.image_label = QLabel("请选择图片")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1a1a1a, stop:1 #000000);
                border-radius: 12px;
                color: rgba(255, 255, 255, 0.7);
                padding: 20px;
            }
        """)
        self.image_label.setMinimumHeight(500)
        
        self.info_label = CaptionLabel("")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addLayout(header_layout)
        layout.addWidget(self.image_label, 1)
        layout.addWidget(self.info_label)
    
    def show_image(self, img_path):
        if img_path.startswith('http://') or img_path.startswith('https://'):
            filename = img_path.split('/')[-1] or "图片"
            local_path = self.download_dir / filename
            if local_path.exists():
                print(f"📂 使用本地缓存: {filename}")
                self.img_path = str(local_path)
                img_path = str(local_path)
            else:
                self.img_path = img_path
        else:
            filename = os.path.basename(img_path)
            self.img_path = img_path
        
        self.title_label.setText(f"预览 - {filename}")
        self.info_label.setText(filename)
        
        self.image_label.setText("加载中...")
        
        if img_path.startswith('http://') or img_path.startswith('https://'):
            QTimer.singleShot(0, lambda: asyncio.create_task(self.load_image_from_url()))
        else:
            self.load_image_from_local()
    
    async def load_image_from_url(self):
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.img_path, timeout=aiohttp.ClientTimeout(total=30)) as response:
                    image_data = await response.read()
                    pixmap = QPixmap()
                    if pixmap.loadFromData(image_data):
                        max_width = self.width() - 64
                        max_height = self.height() - 200
                        scaled = pixmap.scaled(max_width, max_height, 
                                             Qt.AspectRatioMode.KeepAspectRatio,
                                             Qt.TransformationMode.SmoothTransformation)
                        self.image_label.setPixmap(scaled)
                        self.image_label.setStyleSheet("background: #000; border-radius: 12px;")
        except Exception as e:
            self.image_label.setText(f"加载失败: {e}")
    
    def load_image_from_local(self):
        try:
            pixmap = QPixmap(self.img_path)
            if not pixmap.isNull():
                max_width = self.width() - 64
                max_height = self.height() - 200
                scaled = pixmap.scaled(max_width, max_height, 
                                     Qt.AspectRatioMode.KeepAspectRatio,
                                     Qt.TransformationMode.SmoothTransformation)
                self.image_label.setPixmap(scaled)
                self.image_label.setStyleSheet("background: #000; border-radius: 12px;")
        except Exception as e:
            self.image_label.setText(f"加载失败: {e}")
    
    def close_panel(self):
        self.closed.emit()


# ==================== 数据集卡片组件 ====================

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
    """数据集页面 - 包含列表视图和浏览视图"""
    
    # 数据集API配置
    DATASET_API_MAP = {"SAR": 10, "Visible": 11}
    API_BASE_URL = "http://10.63.9.1:51444"
    
    def __init__(self):
        super().__init__(PageType.DATASET_PREVIEW)
        self.network_manager = QNetworkAccessManager(self)
        self.banner_pixmap = None
        
        # 图片浏览相关状态
        self.current_dataset_type = None
        self.current_page = 1
        self.total_pages = 1
        self.image_paths = []
        self.thumbnails = []
        self.load_thread = None
        
        self.init_ui()
        self.load_banner_image()
    
    def init_ui(self):
        # objectName 已由 NavigationFrame 构造函数设置为 "dataset_preview"
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 使用 QStackedWidget 切换列表视图和浏览视图
        self.view_stack = QStackedWidget()
        self.view_stack.setStyleSheet("QStackedWidget { background: transparent; }")
        
        # 创建两个视图
        self.list_view = self.create_list_view()
        self.gallery_view = self.create_gallery_view()
        
        self.view_stack.addWidget(self.list_view)   # index 0
        self.view_stack.addWidget(self.gallery_view)  # index 1
        
        main_layout.addWidget(self.view_stack)
    
    def create_list_view(self):
        """创建数据集列表视图"""
        list_widget = QWidget()
        list_layout = QVBoxLayout(list_widget)
        list_layout.setContentsMargins(0, 0, 0, 0)
        list_layout.setSpacing(0)
        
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
        
        # 添加到列表视图布局
        list_layout.addWidget(self.banner_container)
        list_layout.addWidget(scroll_area, 1)
        
        return list_widget
    
    def create_gallery_view(self):
        """创建数据集图片浏览视图"""
        gallery_widget = QWidget()
        gallery_layout = QVBoxLayout(gallery_widget)
        gallery_layout.setContentsMargins(32, 32, 32, 32)
        gallery_layout.setSpacing(20)
        
        # 顶部栏：返回按钮 + 标题 + 数据集选择器
        top_layout = QHBoxLayout()
        top_layout.setSpacing(16)
        
        back_btn = TransparentToolButton(FluentIcon.RETURN, self)
        back_btn.setIconSize(QSize(16, 16))
        back_btn.setFixedSize(36, 36)
        back_btn.clicked.connect(self.show_list_view)
        back_btn.setToolTip("返回数据集列表")
        
        title_label = SubtitleLabel("数据集图片浏览")
        
        self.dataset_selector = DatasetSelector(self.current_dataset_type or "SAR")
        self.dataset_selector.dataset_changed.connect(self.on_dataset_type_changed)
        
        top_layout.addWidget(back_btn)
        top_layout.addWidget(title_label)
        top_layout.addSpacing(12)
        top_layout.addWidget(self.dataset_selector)
        top_layout.addStretch()
        
        # 滚动区域
        scroll_area = SmoothScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        # 图片容器
        self.image_container = QWidget()
        self.image_container.setStyleSheet("background: transparent;")
        self.image_layout = QGridLayout(self.image_container)
        self.image_layout.setSpacing(16)
        self.image_layout.setContentsMargins(0, 0, 0, 0)
        
        scroll_area.setWidget(self.image_container)
        
        # 分页控制栏
        pagination_layout = QHBoxLayout()
        pagination_layout.setSpacing(12)
        
        self.prev_btn = ToolButton(FluentIcon.LEFT_ARROW, self)
        self.prev_btn.setIconSize(QSize(14, 14))
        self.prev_btn.clicked.connect(self.prev_page)
        self.prev_btn.setToolTip("上一页")
        
        self.page_label = BodyLabel("第 1 页 / 共 1 页")
        self.page_label.setMinimumWidth(140)
        self.page_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.next_btn = ToolButton(FluentIcon.RIGHT_ARROW, self)
        self.next_btn.setIconSize(QSize(14, 14))
        self.next_btn.clicked.connect(self.next_page)
        self.next_btn.setToolTip("下一页")
        
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.VLine)
        separator.setStyleSheet("background: rgba(0, 0, 0, 0.1);")
        separator.setFixedWidth(1)
        separator.setFixedHeight(24)
        
        self.page_input = QLineEdit()
        self.page_input.setPlaceholderText("跳转...")
        self.page_input.setFixedWidth(80)
        self.page_input.setStyleSheet("""
            QLineEdit {
                background: transparent;
                border: 1px solid rgba(0, 0, 0, 0.1);
                border-radius: 6px;
                padding: 6px 10px;
                font-size: 13px;
            }
            QLineEdit:hover {
                border: 1px solid rgba(0, 0, 0, 0.2);
            }
            QLineEdit:focus {
                border: 1px solid #0078d4;
            }
        """)
        
        jump_btn = PushButton("跳转")
        jump_btn.clicked.connect(self.jump_page)
        jump_btn.setFixedWidth(70)
        
        pagination_layout.addWidget(self.prev_btn)
        pagination_layout.addWidget(self.page_label)
        pagination_layout.addWidget(self.next_btn)
        pagination_layout.addSpacing(8)
        pagination_layout.addWidget(separator)
        pagination_layout.addSpacing(8)
        pagination_layout.addWidget(self.page_input)
        pagination_layout.addWidget(jump_btn)
        pagination_layout.addStretch()
        
        gallery_layout.addLayout(top_layout)
        gallery_layout.addWidget(scroll_area, 1)
        gallery_layout.addLayout(pagination_layout)
        
        # 创建遮罩层和预览面板
        self.overlay = QFrame(gallery_widget)
        self.overlay.setStyleSheet("background: rgba(0, 0, 0, 0.3);")
        self.overlay.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.overlay.hide()
        self.overlay.mousePressEvent = lambda event: self.hide_preview_panel()
        
        self.preview_panel = ImagePreviewPanel(gallery_widget, self.current_dataset_type or "SAR")
        self.preview_panel.closed.connect(self.hide_preview_panel)
        self.preview_panel.raise_()
        
        return gallery_widget
        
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
        """数据集卡片点击事件 - 切换到浏览视图"""
        print(f"点击了数据集: {dataset_name}")
        
        dataset_info = self.datasets_info.get(dataset_name)
        if dataset_info and dataset_info.get("dataset_type"):
            self.show_gallery_view(dataset_info["dataset_type"])
        else:
            print(f"数据集 {dataset_name} 待开发")
    
    def show_gallery_view(self, dataset_type):
        """显示图片浏览视图"""
        self.current_dataset_type = dataset_type
        self.current_page = 1
        
        # 更新数据集选择器（如果方法存在）
        if hasattr(self, 'dataset_selector'):
            if hasattr(self.dataset_selector, 'set_current_dataset'):
                self.dataset_selector.blockSignals(True)
                self.dataset_selector.set_current_dataset(dataset_type)
                self.dataset_selector.blockSignals(False)
        
        # 更新预览面板的数据集类型
        if hasattr(self, 'preview_panel'):
            self.preview_panel.dataset_type = dataset_type
            self.preview_panel.download_dir = Path("downloads") / dataset_type
        
        # 切换到浏览视图
        self.view_stack.setCurrentIndex(1)
        
        # 加载数据集
        QTimer.singleShot(0, lambda: asyncio.create_task(self.load_image_paths_async()))
    
    def show_list_view(self):
        """显示列表视图"""
        # 关闭预览面板
        if hasattr(self, 'preview_panel') and self.preview_panel.isVisible():
            self.preview_panel.hide()
        if hasattr(self, 'overlay'):
            self.overlay.hide()
        
        # 切换回列表视图
        self.view_stack.setCurrentIndex(0)
    
    async def load_image_paths_async(self):
        """从服务器异步加载数据集图片路径"""
        try:
            dataset_id = self.DATASET_API_MAP.get(self.current_dataset_type)
            if dataset_id is None:
                self.show_empty_state(f"未知的数据集类型: {self.current_dataset_type}")
                return
            
            api_url = f"{self.API_BASE_URL}/api/datasets/{dataset_id}"
            print(f"正在从服务器加载数据集: {api_url}")
            
            async with aiohttp.ClientSession() as session:
                async with session.get(api_url) as response:
                    data = await response.json()
                    print(f"服务器返回数据: {data}")
                    
                    if "data" in data:
                        dataset_data = data["data"]
                        
                        raw_paths = []
                        if isinstance(dataset_data, dict) and "paths" in dataset_data:
                            raw_paths = dataset_data["paths"]
                            print(f"数据集名称: {dataset_data.get('name', 'Unknown')}")
                            print(f"原始路径数量: {len(raw_paths)}")
                        elif isinstance(dataset_data, list):
                            raw_paths = dataset_data
                        else:
                            self.show_empty_state("数据集格式不支持")
                            return
                        
                        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff', '.tif'}
                        
                        self.image_paths = []
                        for path in raw_paths:
                            if isinstance(path, str):
                                file_ext = os.path.splitext(path.lower())[1]
                                if file_ext not in image_extensions:
                                    continue
                                
                                if path.startswith('http://') or path.startswith('https://'):
                                    self.image_paths.append(path)
                                elif path.startswith('/'):
                                    full_url = f"{self.API_BASE_URL}{path}"
                                    self.image_paths.append(full_url)
                                else:
                                    full_url = f"{self.API_BASE_URL}/{path}"
                                    self.image_paths.append(full_url)
                        
                        print(f"过滤后成功加载 {len(self.image_paths)} 张图片")
                        
                        if not self.image_paths:
                            self.show_empty_state("数据集中没有图片文件")
                            return
                    else:
                        self.show_empty_state("数据格式错误：缺少data字段")
                        return
            
            self.total_pages = max(1, (len(self.image_paths) + 20 - 1) // 20)
            
            if self.image_paths:
                self.load_page(1)
            else:
                self.show_empty_state("数据集为空")
                
        except Exception as e:
            print(f"加载数据集失败: {e}")
            self.show_empty_state(f"加载失败: {str(e)}")
    
    def load_page(self, page):
        """加载指定页的图片"""
        if page < 1 or page > self.total_pages:
            return
        
        if self.load_thread and self.load_thread.isRunning():
            self.load_thread.stop()
            self.load_thread.wait()
        
        self.clear_page()
        self.current_page = page
        
        start_idx = (page - 1) * 20
        end_idx = min(start_idx + 20, len(self.image_paths))
        current_page_paths = self.image_paths[start_idx:end_idx]
        
        self.thumbnails = []
        for idx, img_path in enumerate(current_page_paths):
            row = idx // 5
            col = idx % 5
            
            thumbnail = ImageThumbnail(thumbnail_size=150)
            thumbnail.imageClicked.connect(self.show_preview)
            self.image_layout.addWidget(thumbnail, row, col)
            self.thumbnails.append((thumbnail, img_path))
        
        self.update_page_info()
        
        self.load_thread = ImageLoadThread(current_page_paths, 150, self.current_dataset_type)
        self.load_thread.image_loaded.connect(self.on_image_loaded)
        self.load_thread.download_progress.connect(self.on_download_progress)
        self.load_thread.start()
    
    def on_image_loaded(self, img_path, pixmap):
        """图片加载完成回调"""
        if img_path.startswith('http://') or img_path.startswith('https://'):
            filename = img_path.split('/')[-1]
        else:
            filename = os.path.basename(img_path)
        
        for thumbnail, path in self.thumbnails:
            path_filename = path.split('/')[-1] if path.startswith('http') else os.path.basename(path)
            if path_filename == filename:
                thumbnail.set_image(pixmap, path)
                break
    
    def on_download_progress(self, downloaded, total):
        """下载进度更新"""
        if downloaded == total:
            print(f"✅ 第 {self.current_page} 页下载完成：{downloaded}/{total}")
        else:
            print(f"下载进度：{downloaded}/{total}")
    
    def on_dataset_type_changed(self, dataset_type):
        """数据集类型切换"""
        self.current_dataset_type = dataset_type
        self.current_page = 1
        QTimer.singleShot(0, lambda: asyncio.create_task(self.load_image_paths_async()))
    
    def clear_page(self):
        """清空当前页"""
        for i in reversed(range(self.image_layout.count())):
            widget = self.image_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        self.thumbnails.clear()
    
    def show_empty_state(self, text):
        """显示空状态"""
        label = BodyLabel(text)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_layout.addWidget(label, 0, 0, 1, 5)
    
    def prev_page(self):
        """上一页"""
        if self.current_page > 1:
            self.load_page(self.current_page - 1)
    
    def next_page(self):
        """下一页"""
        if self.current_page < self.total_pages:
            self.load_page(self.current_page + 1)
    
    def jump_page(self):
        """跳转到指定页"""
        try:
            page = int(self.page_input.text())
            if 1 <= page <= self.total_pages:
                self.load_page(page)
                self.page_input.clear()
        except ValueError:
            pass
    
    def update_page_info(self):
        """更新页码信息"""
        self.page_label.setText(f"第 {self.current_page} 页 / 共 {self.total_pages} 页")
        self.prev_btn.setEnabled(self.current_page > 1)
        self.next_btn.setEnabled(self.current_page < self.total_pages)
    
    def show_preview(self, img_path):
        """显示图片预览 - 从右侧滑出"""
        if self.preview_panel.isVisible():
            self.preview_panel.show_image(img_path)
            return
        
        self.overlay.setGeometry(0, 0, self.gallery_view.width(), self.gallery_view.height())
        self.overlay.show()
        self.overlay.raise_()
        
        panel_width = self.gallery_view.width() // 2
        self.preview_panel.setFixedWidth(panel_width)
        
        start_x = self.gallery_view.width()
        end_x = self.gallery_view.width() - panel_width
        
        self.preview_panel.move(start_x, 0)
        self.preview_panel.setFixedHeight(self.gallery_view.height())
        self.preview_panel.show()
        self.preview_panel.raise_()
        
        self.preview_panel.show_image(img_path)
        
        self.overlay_opacity_effect = QGraphicsOpacityEffect(self.overlay)
        self.overlay.setGraphicsEffect(self.overlay_opacity_effect)
        
        self.overlay_fade_in = QPropertyAnimation(self.overlay_opacity_effect, b"opacity")
        self.overlay_fade_in.setDuration(350)
        self.overlay_fade_in.setStartValue(0.0)
        self.overlay_fade_in.setEndValue(1.0)
        
        self.opacity_effect = QGraphicsOpacityEffect(self.preview_panel)
        self.preview_panel.setGraphicsEffect(self.opacity_effect)
        
        self.slide_in_animation = QPropertyAnimation(self.preview_panel, b"pos")
        self.slide_in_animation.setDuration(350)
        self.slide_in_animation.setStartValue(QPoint(start_x, 0))
        self.slide_in_animation.setEndValue(QPoint(end_x, 0))
        self.slide_in_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        self.fade_in_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_in_animation.setDuration(350)
        self.fade_in_animation.setStartValue(0.0)
        self.fade_in_animation.setEndValue(1.0)
        
        self.animation_group = QParallelAnimationGroup()
        self.animation_group.addAnimation(self.overlay_fade_in)
        self.animation_group.addAnimation(self.slide_in_animation)
        self.animation_group.addAnimation(self.fade_in_animation)
        self.animation_group.start()
    
    def hide_preview_panel(self):
        """隐藏预览面板"""
        if not self.preview_panel.isVisible():
            return
        
        panel_width = self.preview_panel.width()
        start_x = self.gallery_view.width() - panel_width
        end_x = self.gallery_view.width()
        
        self.slide_out_animation = QPropertyAnimation(self.preview_panel, b"pos")
        self.slide_out_animation.setDuration(250)
        self.slide_out_animation.setStartValue(QPoint(start_x, 0))
        self.slide_out_animation.setEndValue(QPoint(end_x, 0))
        self.slide_out_animation.setEasingCurve(QEasingCurve.Type.InCubic)
        
        self.fade_out_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_out_animation.setDuration(250)
        self.fade_out_animation.setStartValue(1.0)
        self.fade_out_animation.setEndValue(0.0)
        
        self.overlay_fade_out = QPropertyAnimation(self.overlay_opacity_effect, b"opacity")
        self.overlay_fade_out.setDuration(250)
        self.overlay_fade_out.setStartValue(1.0)
        self.overlay_fade_out.setEndValue(0.0)
        
        def on_animation_finished():
            self.preview_panel.hide()
            self.overlay.hide()
        
        self.animation_group_out = QParallelAnimationGroup()
        self.animation_group_out.addAnimation(self.slide_out_animation)
        self.animation_group_out.addAnimation(self.fade_out_animation)
        self.animation_group_out.addAnimation(self.overlay_fade_out)
        self.animation_group_out.finished.connect(on_animation_finished)
        self.animation_group_out.start()

