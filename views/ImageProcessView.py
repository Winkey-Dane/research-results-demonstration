from PyQt6.QtWidgets import (QWidget, QLabel, QVBoxLayout, QHBoxLayout, 
                            QGridLayout, QFrame, QFileDialog, QScrollArea)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QSize
from PyQt6.QtGui import QPixmap, QDragEnterEvent, QDropEvent, QCursor
from qfluentwidgets import (CardWidget, PrimaryPushButton, PushButton, ComboBox, 
                            ProgressBar, TitleLabel, SubtitleLabel, BodyLabel,
                            FluentIcon, InfoBar, InfoBarPosition, ImageLabel, 
                            TransparentToolButton, SegmentedWidget)
from core.signal_bus import SignalBus
from ptypes.page_type import PageType
from views.navigation_frame import NavigationFrame
import os


class FlowLayout(QHBoxLayout):
    """自适应流式布局"""
    def __init__(self, parent=None, margin=0, spacing=-1):
        super().__init__(parent)
        if margin != 0:
            self.setContentsMargins(margin, margin, margin, margin)
        if spacing >= 0:
            self.setSpacing(spacing)


class ImageDisplayCard(CardWidget):
    """图片显示卡片组件（无选择功能）"""
    clicked = pyqtSignal(str)  # 点击时发送图片路径
    
    def __init__(self, image_path, pixmap, parent=None):
        super().__init__(parent)
        self.image_path = image_path
        self.thumbnail_size = 150
        self.init_ui(pixmap)
        
    def init_ui(self, pixmap):
        print(f"[DEBUG] ImageDisplayCard init_ui: {self.image_path}")
        print(f"[DEBUG] Pixmap size: {pixmap.size()}, isNull: {pixmap.isNull()}")
        
        self.setFixedSize(self.thumbnail_size + 20, self.thumbnail_size + 20)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setVisible(True)  # 确保卡片可见
        
        # 主布局
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(0)
        
        # 图片容器
        image_container = QWidget()
        image_container.setFixedSize(self.thumbnail_size, self.thumbnail_size)
        image_container.setVisible(True)
        
        # 图片标签
        self.image_label = QLabel(image_container)
        self.image_label.setGeometry(0, 0, self.thumbnail_size, self.thumbnail_size)
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setVisible(True)
        
        # 缩放图片
        scaled_pixmap = pixmap.scaled(
            self.thumbnail_size, self.thumbnail_size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        print(f"[DEBUG] Scaled pixmap size: {scaled_pixmap.size()}")
        self.image_label.setPixmap(scaled_pixmap)
        print(f"[DEBUG] setPixmap 完成，label 尺寸: {self.image_label.size()}")
        
        layout.addWidget(image_container)
        
        self.update_style()
        
        print(f"[DEBUG] ImageDisplayCard 创建完成，卡片尺寸: {self.size()}, 可见: {self.isVisible()}")
    
    def update_style(self):
        """更新卡片样式"""
        self.setStyleSheet("""
            CardWidget {
                border: 2px solid rgba(0, 0, 0, 0.08);
                background-color: white;
            }
            CardWidget:hover {
                border: 2px solid #0078d4;
                background-color: rgba(0, 120, 215, 0.05);
            }
        """)
    
    def mousePressEvent(self, event):
        """点击预览图片"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.image_path)
        super().mousePressEvent(event)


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
                    # 发送原始 pixmap，让卡片组件自己缩放
                    self.image_loaded.emit(path, pixmap)
                self.progress_updated.emit(int((i + 1) / total * 100))
            except Exception as e:
                print(f"加载图片失败: {path}, 错误: {e}")


class ImageCard(CardWidget):
    """图片卡片组件 - 使用 Fluent Design 风格"""
    remove_requested = pyqtSignal(object)
    
    def __init__(self, image_path, pixmap):
        super().__init__()
        self.image_path = image_path
        self.init_ui(pixmap)
        
    def init_ui(self, pixmap):
        self.setFixedSize(220, 280)
        
        # 主布局
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(8)
        main_layout.setContentsMargins(12, 12, 12, 12)
        
        # 顶部区域：关闭按钮
        top_layout = QHBoxLayout()
        top_layout.addStretch()
        
        close_btn = TransparentToolButton(FluentIcon.CLOSE, self)
        close_btn.setFixedSize(32, 32)
        close_btn.setIconSize(QSize(16, 16))
        close_btn.clicked.connect(lambda: self.remove_requested.emit(self))
        top_layout.addWidget(close_btn)
        
        # 图片显示
        image_label = ImageLabel(self)
        image_label.setImage(pixmap)
        image_label.scaledToWidth(190)
        image_label.setBorderRadius(8, 8, 8, 8)
        
        # 文件名
        filename = os.path.basename(self.image_path)
        if len(filename) > 25:
            filename = filename[:22] + "..."
        name_label = BodyLabel(filename, self)
        name_label.setWordWrap(True)
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 图片信息
        size_info = f"{pixmap.width()} × {pixmap.height()}"
        info_label = BodyLabel(size_info, self)
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        main_layout.addLayout(top_layout)
        main_layout.addWidget(image_label)
        main_layout.addWidget(name_label)
        main_layout.addWidget(info_label)
        main_layout.addStretch()


class ImageProcessView(NavigationFrame):
    def __init__(self):
        super().__init__(PageType.IMAGE_PROCESS)
        self.image_cards = []  # 存储所有图片卡片
        self.all_image_paths = []  # 存储所有图片路径
        self.current_preview_image = None  # 当前预览的图片路径
        self.load_thread = None
        self.init_ui()

    def init_ui(self):
        print(f"[DEBUG] ImageProcessView init_ui 开始")
        
        # 主布局
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # 顶部区域：标题 + Pivot 标签栏
        header_widget = QWidget()
        header_layout = QVBoxLayout(header_widget)
        header_layout.setSpacing(15)
        header_layout.setContentsMargins(30, 20, 30, 10)
        
        # 标题行
        title_row = QHBoxLayout()
        title = TitleLabel("图片处理", self)
        subtitle = BodyLabel("使用 AI 模型处理您的图片", self)
        
        title_row.addWidget(title)
        title_row.addSpacing(10)
        title_row.addWidget(subtitle, alignment=Qt.AlignmentFlag.AlignBottom)
        title_row.addStretch()
        
        # SegmentedWidget 标签栏
        self.segmented = SegmentedWidget(self)
        self.segmented.addItem(
            routeKey='recognition',
            text='图像识别',
            onClick=lambda: self.on_tab_changed(0)
        )
        self.segmented.addItem(
            routeKey='detection',
            text='目标检测',
            onClick=lambda: self.on_tab_changed(1)
        )
        self.segmented.addItem(
            routeKey='segmentation',
            text='图像分割',
            onClick=lambda: self.on_tab_changed(2)
        )
        
        # 设置当前选中项
        self.segmented.setCurrentItem('recognition')
        
        header_layout.addLayout(title_row)
        header_layout.addWidget(self.segmented)
        
        # 主要内容区域
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setSpacing(20)
        content_layout.setContentsMargins(30, 20, 30, 30)
        
        # 创建共享的左侧和右侧面板（只创建一次）
        self.left_panel = self.create_shared_left_panel()
        self.right_panel = self.create_right_panel()
        
        content_layout.addWidget(self.left_panel, 1)
        content_layout.addWidget(self.right_panel, 1)
        
        # 添加到主布局
        main_layout.addWidget(header_widget)
        main_layout.addWidget(content_widget, 1)
        
        # 启用拖放
        self.setAcceptDrops(True)
        
        print(f"[DEBUG] ImageProcessView init_ui 完成")
    
    def on_tab_changed(self, index):
        """Tab 切换事件"""
        print(f"[DEBUG] Tab 切换到: {index}")
        task_names = ["图像识别", "目标检测", "图像分割"]
        task_name = task_names[index]
        
        # 更新模型选项
        model_options = {
            "图像识别": [
                "ResNet-50 - 深度残差网络",
                "VGG-16 - 经典卷积网络",
                "EfficientNet - 高效网络",
                "Vision Transformer - 视觉Transformer"
            ],
            "目标检测": [
                "YOLOv8 - 实时检测",
                "Faster R-CNN - 精确检测",
                "SSD - 单次检测",
                "RetinaNet - Focal Loss"
            ],
            "图像分割": [
                "U-Net - 医学图像分割",
                "DeepLab v3+ - 语义分割",
                "Mask R-CNN - 实例分割",
                "SegFormer - Transformer分割"
            ]
        }
        
        # 更新模型下拉框
        self.model_combo.clear()
        self.model_combo.addItems(model_options.get(task_name, []))
    
    def create_shared_left_panel(self):
        """创建共享的左侧面板 - 图片选择网格（所有tab共用）"""
        print(f"[DEBUG] 创建共享左侧面板")
        
        panel = CardWidget(self)
        layout = QVBoxLayout(panel)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题和按钮区域
        header_layout = QHBoxLayout()
        title = SubtitleLabel("图片选择", self)
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        # 按钮组
        self.select_btn = PrimaryPushButton(FluentIcon.FOLDER, "选择图片", self)
        self.select_btn.clicked.connect(self.select_images)
        
        self.clear_btn = PushButton(FluentIcon.DELETE, "清除", self)
        self.clear_btn.clicked.connect(self.clear_images)
        self.clear_btn.setEnabled(False)
        
        header_layout.addWidget(self.select_btn)
        header_layout.addWidget(self.clear_btn)
        
        # 图片网格区域（使用滚动区域）
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
        """)
        
        # 网格容器
        self.grid_container = QWidget()
        self.grid_container.setVisible(True)  # 确保容器可见
        self.grid_layout = QGridLayout(self.grid_container)
        self.grid_layout.setSpacing(10)
        self.grid_layout.setContentsMargins(5, 5, 5, 5)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        
        print(f"[DEBUG] grid_container 初始化完成，可见: {self.grid_container.isVisible()}")
        
        # 占位文字
        self.upload_placeholder = BodyLabel("点击上方按钮选择图片\n或拖拽图片到此处", self)
        self.upload_placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.upload_placeholder.setStyleSheet("padding: 40px; color: #999;")
        self.grid_layout.addWidget(self.upload_placeholder, 0, 0, Qt.AlignmentFlag.AlignCenter)
        
        scroll_area.setWidget(self.grid_container)
        
        # 状态和控制区域
        status_layout = QHBoxLayout()
        self.status_label = BodyLabel("准备就绪", self)
        self.image_count_label = BodyLabel("", self)
        self.image_count_label.setStyleSheet("color: #0078d4; font-weight: bold;")
        
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        status_layout.addWidget(self.image_count_label)
        
        # 进度条
        self.progress_bar = ProgressBar(self)
        self.progress_bar.setVisible(False)
        
        # 控制面板 - 使用默认模型列表
        default_models = [
            "ResNet-50 - 深度残差网络",
            "VGG-16 - 经典卷积网络",
            "EfficientNet - 高效网络",
            "Vision Transformer - 视觉Transformer"
        ]
        control_panel = self.create_control_panel(default_models)
        
        layout.addLayout(header_layout)
        layout.addWidget(scroll_area, 1)  # 占据主要空间
        layout.addLayout(status_layout)
        layout.addWidget(self.progress_bar)
        layout.addWidget(control_panel)
        
        print(f"[DEBUG] 共享左侧面板创建完成")
        return panel
    
    def create_right_panel(self):
        """创建右侧面板 - 预览和结果"""
        panel = CardWidget(self)
        layout = QVBoxLayout(panel)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title = SubtitleLabel("预览结果", self)
        
        # 预览区域
        self.preview_area = CardWidget(self)
        self.preview_area.setMinimumHeight(300)
        preview_layout = QVBoxLayout(self.preview_area)
        preview_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 预览图片标签
        self.preview_image_label = QLabel(self)
        self.preview_image_label.setFixedSize(400, 400)
        self.preview_image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_image_label.setStyleSheet("""
            QLabel {
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                background-color: #f5f5f5;
            }
        """)
        
        # 信息标签
        self.info_label = BodyLabel("暂无预览", self)
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        preview_layout.addWidget(self.preview_image_label, alignment=Qt.AlignmentFlag.AlignCenter)
        preview_layout.addWidget(self.info_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # 统计信息
        self.stats_label = BodyLabel("未加载图片", self)
        self.stats_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(title)
        layout.addWidget(self.preview_area)
        layout.addWidget(self.stats_label)
        layout.addStretch()
        
        return panel
    
    def create_control_panel(self, model_list):
        """创建控制面板 - 模型选择和处理按钮"""
        panel = CardWidget(self)
        layout = QVBoxLayout(panel)
        layout.setSpacing(15)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # 模型选择
        model_label = SubtitleLabel("选择模型", self)
        
        self.model_combo = ComboBox(self)
        self.model_combo.addItems(model_list)
        self.model_combo.currentTextChanged.connect(self.on_model_changed)
        
        # 处理按钮
        self.process_btn = PrimaryPushButton(FluentIcon.PLAY, "开始处理", self)
        self.process_btn.clicked.connect(self.process_images)
        self.process_btn.setEnabled(False)
        
        layout.addWidget(model_label)
        layout.addWidget(self.model_combo)
        layout.addWidget(self.process_btn)
        
        return panel
    
    
    def select_images(self):
        """选择多个图片文件"""
        print(f"[DEBUG] select_images 被调用")
        
        file_paths, _ = QFileDialog.getOpenFileNames(
            self, 
            "选择图片文件（可多选）", 
            "", 
            "图片文件 (*.png *.jpg *.jpeg *.bmp *.gif *.tiff *.webp);;所有文件 (*)"
        )
        
        print(f"[DEBUG] 选择的文件数量: {len(file_paths)}")
        if file_paths:
            print(f"[DEBUG] 文件列表: {file_paths}")
            self.load_multiple_images(file_paths)
        else:
            print(f"[DEBUG] 未选择任何文件")
    
    def load_multiple_images(self, image_paths):
        """加载多张图片到网格"""
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_label.setText(f"正在加载 {len(image_paths)} 张图片...")
        
        # 隐藏占位文字
        if self.upload_placeholder.isVisible():
            self.upload_placeholder.setVisible(False)
        
        # 启动加载线程
        self.load_thread = ImageLoadThread(image_paths)
        self.load_thread.image_loaded.connect(self.on_image_loaded)
        self.load_thread.progress_updated.connect(self.on_load_progress)
        self.load_thread.finished.connect(self.on_load_finished)
        self.load_thread.start()
    
    def on_image_loaded(self, image_path, pixmap):
        """单张图片加载完成"""
        print(f"[DEBUG] 图片加载完成: {image_path}, pixmap size: {pixmap.size()}")
        
        # 创建图片卡片，父对象设置为 grid_container
        card = ImageDisplayCard(image_path, pixmap, self.grid_container)
        card.clicked.connect(self.on_image_clicked)
        
        # 添加到列表
        self.image_cards.append(card)
        self.all_image_paths.append(image_path)
        
        print(f"[DEBUG] 当前图片卡片总数: {len(self.image_cards)}")
        print(f"[DEBUG] 卡片父对象: {card.parent()}")
        print(f"[DEBUG] 卡片可见: {card.isVisible()}")
        
        # 添加到网格布局
        self.update_grid_layout()
    
    def update_grid_layout(self):
        """更新网格布局 - 自适应列数"""
        print(f"[DEBUG] update_grid_layout 被调用")
        print(f"[DEBUG] image_cards 数量: {len(self.image_cards)}")
        print(f"[DEBUG] grid_container 尺寸: {self.grid_container.size()}")
        print(f"[DEBUG] grid_container 可见: {self.grid_container.isVisible()}")
        
        # 清空当前布局（只移除，不隐藏widget）
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            # 只是从布局中移除，不改变可见性
        
        if not self.image_cards:
            self.upload_placeholder.setVisible(True)
            self.grid_layout.addWidget(self.upload_placeholder, 0, 0, Qt.AlignmentFlag.AlignCenter)
            print(f"[DEBUG] 显示占位文字")
            return
        
        # 隐藏占位文字
        self.upload_placeholder.setVisible(False)
        
        # 计算每行显示的列数（根据容器宽度自适应）
        container_width = self.grid_container.width()
        card_width = 170  # 卡片宽度 (150 + 边距)
        cols = max(2, container_width // card_width)
        
        print(f"[DEBUG] 容器宽度: {container_width}, 列数: {cols}")
        
        # 重新排列卡片
        for idx, card in enumerate(self.image_cards):
            row = idx // cols
            col = idx % cols
            
            # 重新设置父对象为 grid_container
            card.setParent(self.grid_container)
            
            # 添加到布局
            self.grid_layout.addWidget(card, row, col)
            
            # 显式设置可见
            card.setVisible(True)
            card.show()
            card.raise_()  # 提升到顶层
            
            print(f"[DEBUG] 添加卡片 {idx} 到位置 ({row}, {col})")
            print(f"[DEBUG]   - 卡片尺寸: {card.size()}")
            print(f"[DEBUG]   - 卡片位置: {card.pos()}")
            print(f"[DEBUG]   - 卡片可见: {card.isVisible()}")
            print(f"[DEBUG]   - 卡片父对象: {card.parent()}")
        
        # 更新容器和布局
        self.grid_container.setVisible(True)
        self.grid_container.updateGeometry()
        self.grid_layout.update()
        self.grid_container.update()
        
        print(f"[DEBUG] 网格布局更新完成")
        print(f"[DEBUG] grid_layout count: {self.grid_layout.count()}")
    
    def on_load_progress(self, progress):
        """更新加载进度"""
        self.progress_bar.setValue(progress)
    
    def on_load_finished(self):
        """所有图片加载完成"""
        self.progress_bar.setVisible(False)
        count = len(self.image_cards)
        self.status_label.setText(f"已加载 {count} 张图片")
        self.image_count_label.setText(f"共 {count} 张图片")
        
        # 启用清除和处理按钮
        self.clear_btn.setEnabled(True)
        self.process_btn.setEnabled(True)
        
        # 自动预览第一张图片
        if self.all_image_paths:
            self.preview_image(self.all_image_paths[0])
        
        InfoBar.success(
            title="加载成功",
            content=f"成功加载 {count} 张图片",
            parent=self,
            position=InfoBarPosition.TOP,
            duration=2000
        )
    
    def on_image_clicked(self, image_path):
        """图片卡片被点击 - 预览该图片"""
        print(f"[DEBUG] 图片被点击: {image_path}")
        self.preview_image(image_path)
    
    def preview_image(self, image_path):
        """预览指定图片"""
        print(f"[DEBUG] 预览图片: {image_path}")
        
        self.current_preview_image = image_path
        pixmap = QPixmap(image_path)
        print(f"[DEBUG] Pixmap isNull: {pixmap.isNull()}, size: {pixmap.size()}")
        
        if not pixmap.isNull():
            # 缩放图片以适应预览区域
            scaled_pixmap = pixmap.scaled(
                400, 400,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            print(f"[DEBUG] 缩放后的图片尺寸: {scaled_pixmap.size()}")
            
            self.preview_image_label.setPixmap(scaled_pixmap)
            print(f"[DEBUG] setPixmap 完成")
            
            # 更新信息
            filename = os.path.basename(image_path)
            file_size = os.path.getsize(image_path) / 1024
            total_count = len(self.all_image_paths)
            current_index = self.all_image_paths.index(image_path) + 1
            
            info_text = f"{filename}\n{pixmap.width()} × {pixmap.height()} px | {file_size:.1f} KB"
            self.info_label.setText(info_text)
            self.stats_label.setText(f"预览: {current_index}/{total_count}")
            print(f"[DEBUG] 预览更新完成")
        else:
            print(f"[DEBUG] 无法加载图片: {image_path}")
    
    def clear_preview(self):
        """清空右侧预览"""
        self.preview_image_label.clear()
        self.preview_image_label.setText("")  # 确保清空文本
        self.info_label.setText("暂无预览")
        if len(self.all_image_paths) > 0:
            self.stats_label.setText(f"共 {len(self.all_image_paths)} 张图片")
        else:
            self.stats_label.setText("未加载图片")
    
    def clear_images(self):
        """清空所有图片"""
        # 清空所有卡片
        for card in self.image_cards:
            card.deleteLater()
        
        # 清空数据
        self.image_cards.clear()
        self.all_image_paths.clear()
        self.current_preview_image = None
        
        # 显示占位文字
        self.upload_placeholder.setVisible(True)
        self.update_grid_layout()
        
        # 清空右侧预览
        self.preview_image_label.clear()
        self.info_label.setText("暂无预览")
        self.stats_label.setText("未加载图片")
        
        # 更新状态
        self.status_label.setText("准备就绪")
        self.image_count_label.setText("")
        
        # 禁用按钮
        self.clear_btn.setEnabled(False)
        self.process_btn.setEnabled(False)
    
    def process_images(self):
        """处理图片"""
        if not self.all_image_paths:
            InfoBar.warning(
                title="提示",
                content="请先上传要处理的图片",
                parent=self,
                position=InfoBarPosition.TOP
            )
            return
        
        count = len(self.all_image_paths)
        current_model = self.model_combo.currentText().split(' - ')[0]
        self.status_label.setText(f"正在使用 {current_model} 处理 {count} 张图片...")
        
        # 显示进度
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        # 模拟处理（实际应用中替换为真实的处理逻辑）
        def update_progress():
            for i in range(101):
                QTimer.singleShot(i * 20, lambda v=i: self.progress_bar.setValue(v))
            
            QTimer.singleShot(2100, lambda: self.on_process_complete(current_model, count))
        
        update_progress()
    
    def on_process_complete(self, model_name, count):
        """处理完成回调"""
        self.progress_bar.setVisible(False)
        self.status_label.setText("处理完成")
        
        InfoBar.success(
            title="处理完成",
            content=f"使用 {model_name} 成功处理 {count} 张图片",
            parent=self,
            position=InfoBarPosition.TOP,
            duration=3000
        )
    
    def on_model_changed(self, model_name):
        """模型选择变化回调"""
        model = model_name.split(' - ')[0]
        self.status_label.setText(f"已选择模型: {model}")
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """拖拽进入事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dropEvent(self, event: QDropEvent):
        """拖放事件 - 支持多文件"""
        urls = event.mimeData().urls()
        if urls:
            file_paths = []
            for url in urls:
                file_path = url.toLocalFile()
                if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff', '.webp')):
                    file_paths.append(file_path)
            
            if file_paths:
                self.load_multiple_images(file_paths)
            else:
                InfoBar.warning(
                    title="格式不支持",
                    content="请拖放图片文件",
                    parent=self,
                    position=InfoBarPosition.TOP
                )
    
    def resizeEvent(self, event):
        """窗口大小变化时重新布局网格"""
        super().resizeEvent(event)
        if hasattr(self, 'grid_layout') and self.image_cards:
            # 延迟执行以避免频繁重绘
            QTimer.singleShot(100, self.update_grid_layout)
