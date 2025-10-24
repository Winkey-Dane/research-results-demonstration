import asyncio

from PyQt6.QtWidgets import (QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
                            QGridLayout, QFrame, QScrollArea, QFileDialog, QProgressBar,
                            QTextEdit, QSplitter)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QPixmap, QFont, QIcon, QPalette, QColor
from core.signal_bus import SignalBus
from phttp.data_hub import DataHub
from widgets.custom_widgets import (ImageButton, ImageFrame, FileIconButton, ModelSelector, 
                                   LittleButton, CloseButton, BackButton, StartButton, PictureFrameWidget)
import os


class ImageLoadThread(QThread):
    """图片加载线程"""
    image_loaded = pyqtSignal(str, QPixmap)
    progress_updated = pyqtSignal(int)
    
    def __init__(self, image_paths):
        super().__init__()
        self.image_paths = image_paths
        
    def run(self):
        total = len(self.image_paths)
        for i, path in enumerate(self.image_paths):
            try:
                pixmap = QPixmap(path)
                if not pixmap.isNull():
                    # 缩放图片以适应显示
                    scaled_pixmap = pixmap.scaled(200, 200, Qt.AspectRatioMode.KeepAspectRatio, 
                                                Qt.TransformationMode.SmoothTransformation)
                    self.image_loaded.emit(path, scaled_pixmap)
                self.progress_updated.emit(int((i + 1) / total * 100))
            except Exception as e:
                print(f"加载图片失败: {path}, 错误: {e}")


class ImageCard(QFrame):
    """图片卡片组件 - 带关闭按钮"""
    remove_requested = pyqtSignal(object)  # 请求移除卡片的信号
    
    def __init__(self, image_path, pixmap):
        super().__init__()
        self.image_path = image_path
        self.init_ui(pixmap)
        
    def init_ui(self, pixmap):
        self.setObjectName("image-card")
        self.setFixedSize(220, 280)
        self.setStyleSheet("""
            QFrame#image-card {
                background: white;
                border: 2px solid #dee2e6;
                border-radius: 8px;
            }
            QFrame#image-card:hover {
                border: 2px solid #adb5bd;
            }
        """)
        
        # 使用绝对定位的布局
        main_layout = QVBoxLayout()
        main_layout.setSpacing(8)
        main_layout.setContentsMargins(12, 12, 12, 12)
        
        # 顶部区域：关闭按钮
        top_layout = QHBoxLayout()
        top_layout.addStretch()
        
        close_btn = CloseButton()
        close_btn.clicked.connect(lambda: self.remove_requested.emit(self))
        top_layout.addWidget(close_btn)

        # 图片显示
        image_label = QLabel()
        image_label.setPixmap(pixmap)
        image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        image_label.setStyleSheet("background: transparent;")
        
        # 文件名
        filename = os.path.basename(self.image_path)
        if len(filename) > 25:
            filename = filename[:22] + "..."
        name_label = QLabel(filename)
        name_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #495057; background: transparent;")
        name_label.setWordWrap(True)
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 图片信息
        try:
            size_info = f"{pixmap.width()} × {pixmap.height()}"
            info_label = QLabel(size_info)
            info_label.setStyleSheet("font-size: 11px; color: #6c757d; background: transparent;")
            info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        except:
            info_label = QLabel("Unknown size")
            info_label.setStyleSheet("font-size: 11px; color: #6c757d; background: transparent;")
            info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        main_layout.addLayout(top_layout)
        main_layout.addWidget(image_label)
        main_layout.addWidget(name_label)
        main_layout.addWidget(info_label)
        main_layout.addStretch()
        
        self.setLayout(main_layout)


class ImageProcessView(QWidget):
    def __init__(self, router):
        super().__init__()
        self.router = router
        self.image_cards = []
        self.current_image_path = None
        self.current_pixmap = None
        self.load_thread = None
        self.model_info = None
        SignalBus().data_signal.connect(self.handle_data_signal)
        self.init_ui()

    def init_ui(self):
        self.setObjectName("page-image-process")
        
        # 主布局
        main_layout = QVBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # 内容区域 - 使用水平布局分为左右两部分
        content_splitter = QSplitter(Qt.Orientation.Horizontal)
        content_splitter.setStyleSheet("""
            QSplitter {
                border: none;
            }
            QSplitter::handle {
                background: #e9ecef;
                width: 1px;
            }
            QSplitter::handle:hover {
                background: #ced4da;
            }
        """)
        
        # 左侧：选择图片区域
        left_panel = self.create_left_panel()
        content_splitter.addWidget(left_panel)
        
        # 右侧：展示图片区域
        right_panel = self.create_right_panel()
        content_splitter.addWidget(right_panel)
        
        # 设置初始比例 (左:右 = 1:2)
        content_splitter.setStretchFactor(0, 1)
        content_splitter.setStretchFactor(1, 2)
        
        main_layout.addWidget(content_splitter)
        
        self.setLayout(main_layout)
    
    def create_left_panel(self):
        """创建左侧面板 - 选择图片区域"""
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background: #f8f9fa;
                border: none;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(25)
        
        # 标题
        title_label = QLabel("模型输入")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50; background: transparent;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 上传区域 - 使用 PictureFrame
        self.upload_picture_frame = PictureFrameWidget()
        self.upload_picture_frame.setMinimumSize(450, 450)
        self.upload_picture_frame.setMaximumSize(500, 500)
        # 连接信号
        self.upload_picture_frame.close_clicked.connect(self.clear_preview)
        self.upload_picture_frame.play_clicked.connect(self.process_images)  # 左侧运行按钮也用于处理图片
        
        # 初始状态不显示运行按钮
        self.upload_picture_frame.image_label.setText("点击下方按钮\n选择图片")
        self.upload_picture_frame.play_btn.setVisible(False)  # 初始隐藏，上传后才显示
        
        # 选择图片按钮
        select_btn = ImageButton("选择图片")
        select_btn.clicked.connect(self.select_images)
        
        # 状态信息
        self.status_label = QLabel("准备就绪")
        self.status_label.setStyleSheet("background: transparent; color: #495057; font-size: 13px; font-weight: 600;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setObjectName("hf-progress")
        self.progress_bar.setVisible(False)
        self.progress_bar.setMaximumWidth(300)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #dee2e6;
                border-radius: 5px;
                background: white;
                height: 20px;
                text-align: center;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4facfe, stop:1 #00f2fe);
                border-radius: 3px;
            }
        """)
        
        # 控制面板
        control_panel = self.create_control_panel()
        
        # 组合布局
        layout.addWidget(title_label)
        layout.addWidget(self.upload_picture_frame, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(select_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.progress_bar, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(10)
        layout.addWidget(control_panel)
        layout.addStretch()
        
        panel.setLayout(layout)
        return panel
    
    def create_right_panel(self):
        """创建右侧面板 - 展示图片区域"""
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background: white;
                border: none;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(25)
        
        # 标题
        display_title = QLabel("模型输出")
        display_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50; background: transparent;")
        display_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 图片显示区域 - 使用 PictureFrame
        self.preview_picture_frame = PictureFrameWidget()
        self.preview_picture_frame.setMinimumSize(450, 450)
        self.preview_picture_frame.setMaximumSize(500, 500)
        # 右侧预览区域不需要任何按钮，直接隐藏
        self.preview_picture_frame.play_btn.setVisible(False)
        self.preview_picture_frame.play_btn.setEnabled(False)
        self.preview_picture_frame.close_btn.setVisible(False)
        self.preview_picture_frame.close_btn.setEnabled(False)
        
        # 统计信息
        self.stats_label = QLabel("")
        self.stats_label.setStyleSheet("font-size: 14px; color: #6c757d; background: transparent;")
        self.stats_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 组合布局
        layout.addWidget(display_title)
        layout.addWidget(self.preview_picture_frame, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.stats_label)
        layout.addStretch()
        
        panel.setLayout(layout)
        return panel
    
    def create_control_panel(self):
        """创建控制面板 - 模型选择和操作按钮（垂直布局）"""
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background: transparent;
            }
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        # 模型选择器区域
        model_label = QLabel("选择模型")
        model_label.setStyleSheet("font-size: 15px; font-weight: bold; color: #495057; background: transparent;")
        
        self.model_selector = ModelSelector()
        self.model_selector.add_model("ResNet-50", "图像分类")
        self.model_selector.add_model("YOLOv8", "目标检测")
        self.model_selector.add_model("Stable Diffusion", "图像生成")
        self.model_selector.add_model("GPT-Vision", "图像理解")
        self.model_selector.model_changed.connect(self.on_model_changed)
        
        # 操作按钮区域
        action_label = QLabel("快速操作")
        action_label.setStyleSheet("font-size: 15px; font-weight: bold; color: #495057; background: transparent;")
        
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(15)
        
        process_btn = StartButton("")
        process_btn.clicked.connect(self.process_images)
        
        clear_btn = LittleButton("清空")
        clear_btn.clicked.connect(self.clear_images)
        
        buttons_layout.addWidget(process_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        buttons_layout.addWidget(clear_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        buttons_layout.addStretch()
        
        # 组合布局
        layout.addWidget(model_label)
        layout.addWidget(self.model_selector, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(15)
        layout.addWidget(action_label)
        layout.addLayout(buttons_layout)
        
        return panel
    
    
    def select_images(self):
        """选择图片文件（单张）"""
        # 如果已经有图片，先清空
        if self.image_cards:
            self.clear_preview()
        
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getOpenFileName(
            self, 
            "选择图片文件", 
            "", 
            "图片文件 (*.png *.jpg *.jpeg *.bmp *.gif *.tiff);;所有文件 (*)"
        )
        
        if file_path:
            self.load_single_image(file_path)
    
    def load_single_image(self, image_path):
        """加载单张图片并在左右两侧显示"""
        try:
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)
            self.status_label.setText("正在加载图片...")
            
            # 加载原始图片
            pixmap = QPixmap(image_path)
            if pixmap.isNull():
                self.status_label.setText("图片加载失败")
                self.progress_bar.setVisible(False)
                return
            
            self.progress_bar.setValue(30)
            
            # 保存图片信息
            self.current_image_path = image_path
            self.current_pixmap = pixmap
            
            # 准备图片信息
            filename = os.path.basename(image_path)
            file_size = os.path.getsize(image_path) / 1024  # KB
            info_text = f"📄 {filename}\n📐 {pixmap.width()} × {pixmap.height()} px | 💾 {file_size:.1f} KB"
            
            # === 左侧：上传区域 PictureFrame 显示图片 ===
            self.upload_picture_frame.set_image(pixmap, info_text)
            # 图片加载后，显示运行按钮
            self.upload_picture_frame.play_btn.setVisible(True)
            
            self.progress_bar.setValue(60)
            
            # === 右侧：预览区域 PictureFrame 显示大图 ===
            # self.preview_picture_frame.set_image(pixmap, info_text)
            # 确保右侧不显示任何按钮（纯预览）
            self.preview_picture_frame.play_btn.setVisible(False)
            self.preview_picture_frame.close_btn.setVisible(False)
            
            self.progress_bar.setValue(100)
            
            # 更新状态
            self.progress_bar.setVisible(False)
            self.status_label.setText("✓ 图片加载完成")
            self.stats_label.setText("")
            
            # 标记为已有图片
            self.image_cards = [image_path]
            
        except Exception as e:
            self.status_label.setText(f"✗ 加载失败: {str(e)}")
            self.progress_bar.setVisible(False)
    
    def clear_preview(self):
        """清空左右两侧的预览区域"""
        # 清空左侧 PictureFrame
        self.upload_picture_frame.clear_image()
        self.upload_picture_frame.image_label.setText("点击下方按钮\n选择图片")
        self.upload_picture_frame.play_btn.setVisible(False)  # 清空后隐藏运行按钮
        
        # 清空右侧 PictureFrame
        self.preview_picture_frame.clear_image()
        
        # 清空数据
        self.current_image_path = None
        self.current_pixmap = None
        self.image_cards = []
        
        # 更新状态
        self.status_label.setText("准备就绪")
        self.stats_label.setText("未加载图片")
    
    def process_images(self):
        """处理图片（示例功能）"""
        if not self.image_cards:
            self.status_label.setText("请先上传图片")
            return
        
        current_model = self.model_selector.get_current_model()
        self.status_label.setText(f"正在使用 {current_model} 处理图片...")
        # 这里可以添加实际的图片处理逻辑
        
        # 模拟处理延迟
        # QTimer.singleShot(2000, lambda: self.status_label.setText("处理完成！"))
        DataHub.set_current_model(self.model_info)
        async def run():
            res = await DataHub.ai_client().run(self.image_cards[0].image_path)
            if len(res) > 0:
                self.preview_picture_frame.set_image(DataHub().get_pixmap(res[0]['url']), res[0]['key'])
            else:
                self.preview_picture_frame.set_image(self.current_pixmap, "处理失败")
        asyncio.run(run())
    
    def clear_images(self):
        """清空所有图片"""
        self.clear_preview()
    
    def on_model_changed(self, model_name):
        """模型选择变化回调"""
        self.status_label.setText(f"已选择模型: {model_name}")

    def handle_data_signal(self, view_name, data: dict = None):
        """处理数据信号"""
        print("handle_data_signal ", self.router.pages[view_name], self)
        if self.router.pages[view_name] != self:
            return
        if data is None:
            return
        model_id = data.get("model_id", -1)
        self.model_info = DataHub().get_model_info(model_id)
        self.model_selector.clear_models()
        self.model_selector.add_model(self.model_info.get("name", ""), self.model_info.get("description", ""))
