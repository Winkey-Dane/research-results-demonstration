from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QFrame, QScrollArea, QGridLayout, QLineEdit, QDialog, QSpinBox,
                            QGraphicsOpacityEffect)
from PyQt6.QtCore import (Qt, QThread, pyqtSignal, QSize, QTimer, 
                         QPropertyAnimation, QEasingCurve, QParallelAnimationGroup, QPoint)
from PyQt6.QtGui import QPixmap, QCursor, QFont
from qfluentwidgets import (CardWidget, PushButton, PrimaryPushButton, ToolButton, 
                           FluentIcon, isDarkTheme, TransparentToolButton, IconWidget,
                           BodyLabel, CaptionLabel, StrongBodyLabel, TitleLabel, SubtitleLabel,
                           SmoothScrollArea, MessageBox)

from ptypes.page_type import PageType
from utils.path_util import resource_path
from widgets.dataset_selector import DatasetSelector
from widgets.custom_widgets import BackButton
from core.signal_bus import SignalBus
from views.navigation_frame import NavigationFrame
import os
import glob
import aiohttp
import asyncio
from qasync import asyncSlot
from pathlib import Path


class ImageLoadThread(QThread):
    """图片加载线程（支持URL和本地路径）"""
    image_loaded = pyqtSignal(str, QPixmap)  # 图片路径, 缩略图
    download_progress = pyqtSignal(int, int)  # 已下载数量, 总数量
    
    def __init__(self, image_paths, thumbnail_size, dataset_type="SAR"):
        super().__init__()
        self.image_paths = image_paths
        self.thumbnail_size = thumbnail_size
        self.dataset_type = dataset_type
        self._is_running = True
        
        # 下载目录配置
        self.download_base = Path("downloads")
        self.download_dir = self.download_base / dataset_type
        self.download_dir.mkdir(parents=True, exist_ok=True)
    
    def run(self):
        """运行图片加载和下载"""
        # 创建事件循环用于异步操作
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            downloaded_count = 0
            total_count = len(self.image_paths)
            
            for idx, img_path in enumerate(self.image_paths):
                if not self._is_running:
                    break
                
                # 判断是URL还是本地路径
                if img_path.startswith('http://') or img_path.startswith('https://'):
                    # 从URL加载（并下载到本地）
                    local_path = loop.run_until_complete(self.download_and_load(img_path))
                    if local_path:
                        downloaded_count += 1
                        self.download_progress.emit(downloaded_count, total_count)
                else:
                    # 从本地路径加载
                    self.load_from_local(img_path)
        finally:
            loop.close()
    
    async def download_and_load(self, url):
        """下载图片到本地并加载缩略图"""
        try:
            # 从URL提取文件名
            filename = url.split('/')[-1]
            local_path = self.download_dir / filename
            
            # 检查文件是否已存在
            if local_path.exists():
                # 文件已存在，直接从本地加载
                print(f"文件已存在，跳过下载: {filename}")
                self.load_from_local(str(local_path))
                return str(local_path)
            
            # 下载文件
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=15)) as response:
                    image_data = await response.read()
                    
                    # 保存到本地
                    with open(local_path, 'wb') as f:
                        f.write(image_data)
                    print(f"下载完成: {filename}")
                    
                    # 加载缩略图
                    pixmap = QPixmap()
                    if pixmap.loadFromData(image_data):
                        scaled = pixmap.scaled(
                            self.thumbnail_size, self.thumbnail_size,
                            Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation
                        )
                        self.image_loaded.emit(url, scaled)
                    else:
                        print(f"无法解析图片数据: {url}")
                    
                    return str(local_path)
        except Exception as e:
            print(f"下载图片失败 {url}: {e}")
            return None
    
    def load_from_local(self, img_path):
        """从本地路径加载图片"""
        try:
            pixmap = QPixmap(img_path)
            if not pixmap.isNull():
                scaled = pixmap.scaled(
                    self.thumbnail_size, self.thumbnail_size,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.image_loaded.emit(img_path, scaled)
            else:
                print(f"无法加载本地图片: {img_path}")
        except Exception as e:
            print(f"加载本地图片失败 {img_path}: {e}")
    
    def stop(self):
        self._is_running = False


class ImageThumbnail(CardWidget):
    """图片缩略图组件 - 使用 Fluent Design"""
    imageClicked = pyqtSignal(str)  # 点击时发送图片路径（使用不同的信号名避免冲突）
    
    def __init__(self, img_path=None, thumbnail_size=150, parent=None):
        super().__init__(parent)
        self.img_path = img_path
        self.thumbnail_size = thumbnail_size
        self.init_ui()
        # 连接 CardWidget 的 clicked 信号到我们的处理函数
        self.clicked.connect(self._on_card_clicked)
    
    def _on_card_clicked(self):
        """卡片被点击时触发"""
        if self.img_path:
            self.imageClicked.emit(self.img_path)
    
    def init_ui(self):
        self.setBorderRadius(8)
        self.setFixedSize(self.thumbnail_size + 20, self.thumbnail_size + 60)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)
        
        # 图片标签容器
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
        
        # 图片标签
        self.image_label = QLabel("加载中...")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet("background: transparent; color: #888;")
        self.image_label.setFixedSize(self.thumbnail_size, self.thumbnail_size)
        
        image_layout.addWidget(self.image_label)
        
        # 文件名标签
        self.name_label = CaptionLabel("")
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setWordWrap(True)
        self.name_label.setMaximumHeight(35)
        
        layout.addWidget(image_container)
        layout.addWidget(self.name_label)
    
    def set_image(self, pixmap, img_path):
        """设置图片"""
        self.img_path = img_path
        self.image_label.setPixmap(pixmap)
        self.image_label.setStyleSheet("background: transparent;")
        # 提取文件名，限制长度
        filename = os.path.basename(img_path)
        if len(filename) > 20:
            filename = filename[:17] + "..."
        self.name_label.setText(filename)


class ImagePreviewPanel(QFrame):
    """右侧滑出的图片预览面板 - Fluent Design"""
    closed = pyqtSignal()  # 关闭信号
    
    def __init__(self, parent=None, dataset_type="SAR"):
        super().__init__(parent)
        self.img_path = None
        self.dataset_type = dataset_type
        # 下载目录
        self.download_dir = Path("downloads") / dataset_type
        self.init_ui()
        self.hide()  # 初始隐藏
    
    def init_ui(self):
        """初始化UI"""
        self.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 0.98);
                border-left: 2px solid rgba(0, 120, 212, 0.2);
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)
        
        # 顶部栏：标题 + 关闭按钮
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
        
        # 图片显示区域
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
        
        # 文件信息
        self.info_label = CaptionLabel("")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addLayout(header_layout)
        layout.addWidget(self.image_label, 1)
        layout.addWidget(self.info_label)
    
    def show_image(self, img_path):
        """显示图片（优先使用本地已下载的文件）"""
        # 更新标题
        if img_path.startswith('http://') or img_path.startswith('https://'):
            filename = img_path.split('/')[-1] or "图片"
            # 检查本地是否已下载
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
        
        # 显示加载中
        self.image_label.setText("加载中...")
        self.image_label.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1a1a1a, stop:1 #000000);
                border-radius: 12px;
                color: rgba(255, 255, 255, 0.7);
                padding: 20px;
            }
        """)
        
        # 加载图片
        if img_path.startswith('http://') or img_path.startswith('https://'):
            QTimer.singleShot(0, lambda: asyncio.create_task(self.load_image_from_url()))
        else:
            self.load_image_from_local()
    
    async def load_image_from_url(self):
        """从URL异步加载图片"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.img_path, timeout=aiohttp.ClientTimeout(total=30)) as response:
                    image_data = await response.read()
                    pixmap = QPixmap()
                    if pixmap.loadFromData(image_data):
                        # 根据面板宽度缩放
                        max_width = self.width() - 64  # 减去padding
                        max_height = self.height() - 200  # 减去头部和底部
                        scaled = pixmap.scaled(max_width, max_height, 
                                             Qt.AspectRatioMode.KeepAspectRatio,
                                             Qt.TransformationMode.SmoothTransformation)
                        self.image_label.setPixmap(scaled)
                        self.image_label.setStyleSheet("background: #000; border-radius: 12px;")
                    else:
                        self.image_label.setText("无法解析图片数据")
                        self.image_label.setStyleSheet("background: #f8f9fa; color: #dc3545; border-radius: 8px;")
        except Exception as e:
            self.image_label.setText(f"加载失败: {e}")
            self.image_label.setStyleSheet("background: #f8f9fa; color: #dc3545; border-radius: 8px;")
    
    def load_image_from_local(self):
        """从本地路径加载图片"""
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
            else:
                self.image_label.setText("无法加载图片")
                self.image_label.setStyleSheet("background: #f8f9fa; color: #dc3545; border-radius: 8px;")
        except Exception as e:
            self.image_label.setText(f"加载失败: {e}")
            self.image_label.setStyleSheet("background: #f8f9fa; color: #dc3545; border-radius: 8px;")
    
    def close_panel(self):
        """关闭面板"""
        self.closed.emit()
        

class DatasetGalleryView(NavigationFrame):
    """数据集图片浏览页（支持分页）"""
    
    # 数据集类型到API端点ID的映射
    DATASET_API_MAP = {
        "SAR": 10,
        "Visible": 11
    }
    
    # API基础URL
    API_BASE_URL = "http://10.63.9.1:51444"
    
    def __init__(self, dataset_type="SAR"):
        super().__init__(PageType.DATASET_GALLERY)
        self.dataset_type = dataset_type
        self.COLUMNS = 5  # 每行5张
        self.PER_PAGE = 20  # 每页20张
        self.THUMBNAIL_SIZE = 150
        
        self.current_page = 1
        self.total_pages = 1
        self.image_paths = []
        self.load_thread = None
        self.thumbnails = []
        
        # 监听数据信号，用于切换数据集类型
        SignalBus().data_signal.connect(self.on_data_signal)
        
        self.init_ui()
        # 延迟加载数据，等待事件循环启动
        QTimer.singleShot(0, lambda: asyncio.create_task(self.load_image_paths_async()))
    
    def on_data_signal(self, signal_type, data):
        """处理数据信号"""
        if signal_type == "dataset_gallery" and "dataset_type" in data:
            # 关闭预览面板
            if hasattr(self, 'preview_panel') and self.preview_panel.isVisible():
                self.preview_panel.hide()
            
            self.dataset_type = data["dataset_type"]
            # 更新预览面板的数据集类型
            if hasattr(self, 'preview_panel'):
                self.preview_panel.dataset_type = self.dataset_type
                self.preview_panel.download_dir = Path("downloads") / self.dataset_type
            
            # 重置页码到第一页
            self.current_page = 1
            
            # 使用QTimer确保在事件循环中调度
            QTimer.singleShot(0, lambda: asyncio.create_task(self.load_image_paths_async()))
    
    def init_ui(self):
        # objectName 已由 NavigationFrame 构造函数设置，不要重复设置
        
        # 主内容区域布局
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(32, 32, 32, 32)
        main_layout.setSpacing(20)
        
        # 顶部栏：返回按钮 + 标题 + 数据集选择器
        top_layout = QHBoxLayout()
        top_layout.setSpacing(16)
        
        # 返回按钮
        back_btn = TransparentToolButton(FluentIcon.RETURN, self)
        back_btn.setIconSize(QSize(16, 16))
        back_btn.setFixedSize(36, 36)
        back_btn.clicked.connect(lambda: SignalBus().navigate.emit(PageType.DATASET_PREVIEW))
        back_btn.setToolTip("返回数据集列表")
        
        # 标题
        title_label = SubtitleLabel("数据集图片浏览")
        
        # 数据集选择器
        self.dataset_selector = DatasetSelector(self.dataset_type)
        self.dataset_selector.dataset_changed.connect(self.on_dataset_changed)
        
        top_layout.addWidget(back_btn)
        top_layout.addWidget(title_label)
        top_layout.addSpacing(12)
        top_layout.addWidget(self.dataset_selector)
        top_layout.addStretch()
        
        # 滚动区域 - 使用 SmoothScrollArea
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
        
        # 上一页按钮
        self.prev_btn = ToolButton(FluentIcon.LEFT_ARROW, self)
        self.prev_btn.setIconSize(QSize(14, 14))
        self.prev_btn.clicked.connect(self.prev_page)
        self.prev_btn.setToolTip("上一页")
        
        # 页码信息
        self.page_label = BodyLabel("第 1 页 / 共 1 页")
        self.page_label.setMinimumWidth(140)
        self.page_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 下一页按钮
        self.next_btn = ToolButton(FluentIcon.RIGHT_ARROW, self)
        self.next_btn.setIconSize(QSize(14, 14))
        self.next_btn.clicked.connect(self.next_page)
        self.next_btn.setToolTip("下一页")
        
        # 分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.VLine)
        separator.setStyleSheet("background: rgba(0, 0, 0, 0.1);")
        separator.setFixedWidth(1)
        separator.setFixedHeight(24)
        
        # 页码输入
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
        
        # 跳转按钮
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
        
        # 组合布局
        main_layout.addLayout(top_layout)
        main_layout.addWidget(scroll_area, 1)
        main_layout.addLayout(pagination_layout)
        
        # 创建遮罩层（点击关闭预览面板）
        self.overlay = QFrame(self)
        self.overlay.setStyleSheet("background: rgba(0, 0, 0, 0.3);")
        self.overlay.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.overlay.hide()
        self.overlay.mousePressEvent = lambda event: self.hide_preview_panel()
        
        # 创建右侧预览面板（使用绝对定位，浮动在主内容之上）
        self.preview_panel = ImagePreviewPanel(self, self.dataset_type)
        self.preview_panel.closed.connect(self.hide_preview_panel)
        self.preview_panel.raise_()  # 提升到最上层
        
    async def load_image_paths_async(self):
        """从服务器异步加载数据集图片路径"""
        try:
            # 获取数据集ID
            dataset_id = self.DATASET_API_MAP.get(self.dataset_type)
            if dataset_id is None:
                self.show_empty_state(f"未知的数据集类型: {self.dataset_type}")
                return
            
            # 构建API URL
            api_url = f"{self.API_BASE_URL}/api/datasets/{dataset_id}"
            print(f"正在从服务器加载数据集: {api_url}")
            
            # 发送HTTP请求
            async with aiohttp.ClientSession() as session:
                async with session.get(api_url) as response:
                    data = await response.json()
                    print(f"服务器返回数据: {data}")
                    
                    # 解析图片路径列表
                    # API返回格式: {"data": {"paths": ["/api/files/...", ...], "name": "SAR", ...}}
                    if "data" in data:
                        dataset_data = data["data"]
                        
                        # 提取路径列表
                        raw_paths = []
                        if isinstance(dataset_data, dict) and "paths" in dataset_data:
                            raw_paths = dataset_data["paths"]
                            # 打印数据集信息
                            print(f"数据集名称: {dataset_data.get('name', 'Unknown')}")
                            print(f"数据集类别: {dataset_data.get('category', 'Unknown')}")
                            print(f"原始路径数量: {len(raw_paths)}")
                        elif isinstance(dataset_data, list):
                            raw_paths = dataset_data
                        else:
                            self.show_empty_state("数据集格式不支持")
                            return
                        
                        # 图片扩展名白名单
                        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff', '.tif'}
                        
                        # 将相对路径转换为完整URL，并过滤出图片文件
                        self.image_paths = []
                        for path in raw_paths:
                            if isinstance(path, str):
                                # 检查文件扩展名，只保留图片文件
                                file_ext = os.path.splitext(path.lower())[1]
                                if file_ext not in image_extensions:
                                    continue  # 跳过非图片文件（如.json）
                                
                                # 如果已经是完整URL，直接使用
                                if path.startswith('http://') or path.startswith('https://'):
                                    self.image_paths.append(path)
                                # 如果是相对路径，转换为完整URL
                                elif path.startswith('/'):
                                    full_url = f"{self.API_BASE_URL}{path}"
                                    self.image_paths.append(full_url)
                                else:
                                    # 没有开头的斜杠，添加它
                                    full_url = f"{self.API_BASE_URL}/{path}"
                                    self.image_paths.append(full_url)
                        
                        print(f"过滤后成功加载 {len(self.image_paths)} 张图片")
                        if self.image_paths:
                            print(f"示例URL: {self.image_paths[0]}")
                        
                        if not self.image_paths:
                            self.show_empty_state("数据集中没有图片文件")
                            return
                    else:
                        self.show_empty_state("数据格式错误：缺少data字段")
                        return
            
            # 计算总页数
            self.total_pages = max(1, (len(self.image_paths) + self.PER_PAGE - 1) // self.PER_PAGE)
            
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
        
        # 停止之前的加载线程
        if self.load_thread and self.load_thread.isRunning():
            self.load_thread.stop()
            self.load_thread.wait()
        
        # 清空当前页
        self.clear_page()
        self.current_page = page
        
        # 计算当前页的图片范围
        start_idx = (page - 1) * self.PER_PAGE
        end_idx = min(start_idx + self.PER_PAGE, len(self.image_paths))
        current_page_paths = self.image_paths[start_idx:end_idx]
        
        # 创建缩略图占位符
        self.thumbnails = []
        for idx, img_path in enumerate(current_page_paths):
            row = idx // self.COLUMNS
            col = idx % self.COLUMNS
            
            thumbnail = ImageThumbnail(thumbnail_size=self.THUMBNAIL_SIZE)
            thumbnail.imageClicked.connect(self.show_preview)  # 使用 imageClicked 信号
            self.image_layout.addWidget(thumbnail, row, col)
            self.thumbnails.append((thumbnail, img_path))
        
        # 更新页码显示
        self.update_page_info()
        
        # 启动加载线程（传入数据集类型用于下载路径）
        self.load_thread = ImageLoadThread(current_page_paths, self.THUMBNAIL_SIZE, self.dataset_type)
        self.load_thread.image_loaded.connect(self.on_image_loaded)
        self.load_thread.download_progress.connect(self.on_download_progress)
        self.load_thread.start()
    
    def on_image_loaded(self, img_path, pixmap):
        """图片加载完成回调"""
        # 提取文件名用于匹配（因为缓存文件返回的是本地路径，URL是服务器路径）
        if img_path.startswith('http://') or img_path.startswith('https://'):
            filename = img_path.split('/')[-1]
        else:
            filename = os.path.basename(img_path)
        
        for thumbnail, path in self.thumbnails:
            # 比较文件名而不是完整路径
            path_filename = path.split('/')[-1] if path.startswith('http') else os.path.basename(path)
            if path_filename == filename:
                thumbnail.set_image(pixmap, path)  # 使用原始URL作为标识
                break
    
    def on_download_progress(self, downloaded, total):
        """下载进度更新"""
        if downloaded == total:
            # 下载完成，只在控制台输出
            print(f"✅ 第 {self.current_page} 页下载完成：{downloaded}/{total}")
        else:
            print(f"下载进度：{downloaded}/{total}")
    
    def clear_page(self):
        """清空当前页"""
        for i in reversed(range(self.image_layout.count())):
            widget = self.image_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        self.thumbnails.clear()
    
    def show_empty_state(self, text):
        """显示空状态"""
        label = QLabel(text)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("font-size: 14px; color: #6c757d;")
        self.image_layout.addWidget(label, 0, 0, 1, self.COLUMNS)
    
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
            else:
                print(f"页码超出范围: {page}")
        except ValueError:
            print("请输入有效的页码")
    
    def update_page_info(self):
        """更新页码信息"""
        self.page_label.setText(f"第 {self.current_page} 页 / 共 {self.total_pages} 页")
        self.prev_btn.setEnabled(self.current_page > 1)
        self.next_btn.setEnabled(self.current_page < self.total_pages)
    
    def on_dataset_changed(self, dataset_type):
        """数据集切换"""
        self.dataset_type = dataset_type
        QTimer.singleShot(0, lambda: asyncio.create_task(self.load_image_paths_async()))
    
    def show_preview(self, img_path):
        """显示图片预览 - 从右侧滑出（宽度为页面的一半）"""
        # 如果面板已经显示，只更新图片内容
        if self.preview_panel.isVisible():
            self.preview_panel.show_image(img_path)
            return
        
        # 显示遮罩层
        self.overlay.setGeometry(0, 0, self.width(), self.height())
        self.overlay.show()
        self.overlay.raise_()
        
        # 设置面板宽度为页面的一半
        panel_width = self.width() // 2
        self.preview_panel.setFixedWidth(panel_width)
        
        # 设置初始位置（在屏幕右侧外面）
        start_x = self.width()
        end_x = self.width() - panel_width
        
        self.preview_panel.move(start_x, 0)
        self.preview_panel.setFixedHeight(self.height())
        self.preview_panel.show()
        self.preview_panel.raise_()  # 确保在遮罩层之上
        
        # 显示图片内容
        self.preview_panel.show_image(img_path)
        
        # 创建遮罩层淡入动画
        self.overlay_opacity_effect = QGraphicsOpacityEffect(self.overlay)
        self.overlay.setGraphicsEffect(self.overlay_opacity_effect)
        
        self.overlay_fade_in = QPropertyAnimation(self.overlay_opacity_effect, b"opacity")
        self.overlay_fade_in.setDuration(350)
        self.overlay_fade_in.setStartValue(0.0)
        self.overlay_fade_in.setEndValue(1.0)
        
        # 创建面板透明度效果
        self.opacity_effect = QGraphicsOpacityEffect(self.preview_panel)
        self.preview_panel.setGraphicsEffect(self.opacity_effect)
        
        # 创建滑入动画
        self.slide_in_animation = QPropertyAnimation(self.preview_panel, b"pos")
        self.slide_in_animation.setDuration(350)
        self.slide_in_animation.setStartValue(QPoint(start_x, 0))
        self.slide_in_animation.setEndValue(QPoint(end_x, 0))
        self.slide_in_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        # 创建淡入动画
        self.fade_in_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_in_animation.setDuration(350)
        self.fade_in_animation.setStartValue(0.0)
        self.fade_in_animation.setEndValue(1.0)
        
        # 同时执行所有动画
        self.animation_group = QParallelAnimationGroup()
        self.animation_group.addAnimation(self.overlay_fade_in)
        self.animation_group.addAnimation(self.slide_in_animation)
        self.animation_group.addAnimation(self.fade_in_animation)
        self.animation_group.start()
    
    def hide_preview_panel(self):
        """隐藏预览面板 - 向右滑出"""
        if not self.preview_panel.isVisible():
            return
        
        # 创建滑出动画
        panel_width = self.preview_panel.width()
        start_x = self.width() - panel_width
        end_x = self.width()
        
        self.slide_out_animation = QPropertyAnimation(self.preview_panel, b"pos")
        self.slide_out_animation.setDuration(250)
        self.slide_out_animation.setStartValue(QPoint(start_x, 0))
        self.slide_out_animation.setEndValue(QPoint(end_x, 0))
        self.slide_out_animation.setEasingCurve(QEasingCurve.Type.InCubic)
        
        # 创建面板淡出动画
        self.fade_out_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_out_animation.setDuration(250)
        self.fade_out_animation.setStartValue(1.0)
        self.fade_out_animation.setEndValue(0.0)
        
        # 创建遮罩层淡出动画
        self.overlay_fade_out = QPropertyAnimation(self.overlay_opacity_effect, b"opacity")
        self.overlay_fade_out.setDuration(250)
        self.overlay_fade_out.setStartValue(1.0)
        self.overlay_fade_out.setEndValue(0.0)
        
        # 动画结束后隐藏面板和遮罩
        def on_animation_finished():
            self.preview_panel.hide()
            self.overlay.hide()
        
        # 同时执行所有动画
        self.animation_group_out = QParallelAnimationGroup()
        self.animation_group_out.addAnimation(self.slide_out_animation)
        self.animation_group_out.addAnimation(self.fade_out_animation)
        self.animation_group_out.addAnimation(self.overlay_fade_out)
        self.animation_group_out.finished.connect(on_animation_finished)
        self.animation_group_out.start()
    
    def resizeEvent(self, event):
        """窗口大小改变时调整预览面板和遮罩"""
        super().resizeEvent(event)
        
        # 调整遮罩层大小
        if hasattr(self, 'overlay'):
            self.overlay.setGeometry(0, 0, self.width(), self.height())
        
        if hasattr(self, 'preview_panel') and self.preview_panel.isVisible():
            # 调整面板宽度为窗口的一半
            panel_width = self.width() // 2
            self.preview_panel.setFixedWidth(panel_width)
            self.preview_panel.setFixedHeight(self.height())
            # 保持面板在右侧
            self.preview_panel.move(self.width() - panel_width, 0)
    
    def showEvent(self, event):
        """页面显示时重置状态"""
        super().showEvent(event)
        # 确保预览面板关闭
        if hasattr(self, 'preview_panel'):
            self.preview_panel.hide()
        if hasattr(self, 'overlay'):
            self.overlay.hide()
    
    def hideEvent(self, event):
        """页面隐藏时清理状态"""
        super().hideEvent(event)
        # 停止加载线程
        if self.load_thread and self.load_thread.isRunning():
            self.load_thread.stop()
            self.load_thread.wait()
        # 关闭预览面板
        if hasattr(self, 'preview_panel'):
            self.preview_panel.hide()
        if hasattr(self, 'overlay'):
            self.overlay.hide()
    
    def closeEvent(self, event):
        """关闭事件"""
        if self.load_thread and self.load_thread.isRunning():
            self.load_thread.stop()
            self.load_thread.wait()
        super().closeEvent(event)



