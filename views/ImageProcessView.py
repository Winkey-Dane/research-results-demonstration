from PyQt6.QtWidgets import (QWidget, QLabel, QVBoxLayout, QHBoxLayout,
                             QGridLayout, QFileDialog, QScrollArea, QApplication)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QPixmap, QDragEnterEvent, QDropEvent
from qfluentwidgets import (CardWidget, PrimaryPushButton, PushButton, ComboBox,
                            ProgressBar, SubtitleLabel, BodyLabel,
                            FluentIcon, InfoBar, InfoBarPosition, TransparentToolButton,
                            SegmentedWidget)
from core.signal_bus import SignalBus
from phttp.data_hub import DataHub
from ptypes.category import ModelCategory
from ptypes.page_type import PageType
from views.Change_M_ComboBox import Change_M_ComboBox
from views.navigation_frame import NavigationFrame
import os
import asyncio

class FlowLayout(QHBoxLayout):
    """自适应流式布局（保留基础布局类）"""

    def __init__(self, parent=None, margin=0, spacing=-1):
        super().__init__(parent)
        if margin != 0:
            self.setContentsMargins(margin, margin, margin, margin)
        if spacing >= 0:
            self.setSpacing(spacing)


class ImageDisplayCard(CardWidget):
    """图片显示卡片组件（最大化图片显示）"""

    def __init__(self, image_path, pixmap, parent=None):
        super().__init__(parent)
        self.image_path = image_path
        self.pixmap = pixmap
        self.init_ui()

    def init_ui(self):
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        # 主布局（无固定大小，由布局管理器控制）
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(0)

        # 图片标签（占满卡片空间）
        self.image_label = QLabel(self)
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet("QLabel { background-color: #f5f5f5; }")
        layout.addWidget(self.image_label)  # 让图片占满卡片高度

        self.update_image_scale()

    def update_image_scale(self):
        """极简缩放逻辑：仅依赖当前标签尺寸，无任何条件延迟"""
        if self.pixmap.isNull():
            return
        # 实时读取image_label的当前宽高（窗口缩放后已更新）
        label_w = self.image_label.width()
        label_h = self.image_label.height()
        orig_w, orig_h = self.pixmap.width(), self.pixmap.height()

        # 直接计算缩放（无额外条件，确保每次都执行）
        scale = min(label_w / orig_w, label_h / orig_h, 1.0)
        new_w = int(orig_w * scale)
        new_h = int(orig_h * scale)
        scaled_pixmap = self.pixmap.scaled(
            new_w, new_h,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        self.image_label.setPixmap(scaled_pixmap)

class ImageLoadThread(QThread):
    """图片加载线程（仅保留基础加载功能）"""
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
                    self.image_loaded.emit(path, pixmap)
                self.progress_updated.emit(int((i + 1) / total * 100))
            except Exception as e:
                print(f"加载图片失败: {path}, 错误: {e}")


class ImageProcessView(NavigationFrame):
    def __init__(self):
        super().__init__(PageType.MODEL_PREVIEW)
        self.model_combo = None
        self.left_image_cards = []  # 左侧数据选择卡片
        self.right_image_cards = []  # 右侧结果卡片
        self.all_image_paths = []  # 存储所有图片路径
        self.load_thread = None

        # 缓存：按类别分好组的模型列表 \{ModelCategory: [dict,...]\}
        self.models_by_category = {}

        self.init_ui()

        # 初始化完 UI 之后，从后端拉取模型列表
        asyncio.run(self.init_models_from_backend())

    async def init_models_from_backend(self):
        """从后端拉取模型列表并按类别分组缓存，然后刷新当前 tab 的下拉框"""
        model_list = await DataHub().get_model_info_list()
        grouped: dict[ModelCategory, list] = {}  # 按类别分组的模型字典

        for m in model_list:
            cat = m.get("category")
            if cat not in grouped:
                grouped[cat] = []
            grouped[cat].append(m)

        self.models_by_category = grouped

        # 默认当前 tab 是`图像识别`（index 0），这里根据需要映射到枚举
        self.refresh_model_combo_by_category(ModelCategory.IMAGE_DETECTION)

    def init_ui(self):
        # 主布局
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # 1. 顶部区域：标签栏
        header_widget = QWidget()
        header_layout = QVBoxLayout(header_widget)
        header_layout.setSpacing(20)
        header_layout.setContentsMargins(30, 20, 30, 10)

        # 标签栏（图像识别/目标检测/图像分割）
        self.segmented = SegmentedWidget(self)
        self.segmented.addItem(routeKey='recognition', text='图像识别', onClick=lambda: self.on_tab_changed(0))
        self.segmented.addItem(routeKey='detection', text='目标检测', onClick=lambda: self.on_tab_changed(1))
        self.segmented.addItem(routeKey='segmentation', text='图像分割', onClick=lambda: self.on_tab_changed(2))
        self.segmented.setCurrentItem('recognition')

        header_layout.addWidget(self.segmented)
        main_layout.addWidget(header_widget)

        # 2. 模型选择区域
        self.change_model = self.create_change_model()
        main_layout.addWidget(self.change_model)

        # 3. 主要内容区域（左：数据选择 / 中：运行按钮 / 右：结果展示）
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setSpacing(20)
        content_layout.setContentsMargins(30, 20, 30, 30)

        # 左侧面板：数据选择
        self.left_panel = self.create_left_panel()
        # 中间面板：运行按钮
        self.middle_panel = self.create_middle_panel()
        # 右侧面板：结果展示
        self.right_panel = self.create_right_panel()

        content_layout.addWidget(self.left_panel, 1)
        content_layout.addWidget(self.middle_panel)
        content_layout.addWidget(self.right_panel, 1)

        main_layout.addWidget(content_widget, 1)

        # 启用拖放功能
        self.setAcceptDrops(True)

    def on_tab_changed(self, index):
        """Tab切换时更新模型选项"""
        task_names = ["图像识别", "目标检测", "图像分割"]
        task_name = task_names[index]


        # 模型选项配置（匹配图片中的ResNet-50等模型）
        # model_options = {
        #     "图像识别": [
        #         "ResNet-50 - 深度残差网络",
        #         "VGG-16 - 经典卷积网络",
        #         "EfficientNet - 高效网络",
        #         "Vision Transformer - 视觉Transformer"
        #     ],
        #     "目标检测": [
        #         "YOLOv8 - 实时检测",
        #         "Faster R-CNN - 精确检测",
        #         "SSD - 单次检测",
        #         "RetinaNet - Focal Loss"
        #     ],
        #     "图像分割": [
        #         "U-Net - 医学图像分割",
        #         "DeepLab v3+ - 语义分割",
        #         "Mask R-CNN - 实例分割",
        #         "SegFormer - Transformer分割"
        #     ]
        # }
        """Tab 切换时，根据类别刷新模型下拉框"""
        index_to_category = {
            0: ModelCategory.IMAGE_RECOGNITION,
            1: ModelCategory.IMAGE_DETECTION,
            2: ModelCategory.IMAGE_CLASSIFICATION,
        }
        category = index_to_category.get(index)
        if category is not None:
            self.refresh_model_combo_by_category(category)

    def refresh_model_combo_by_category(self, category: ModelCategory):
        """根据模型类别，使用后端数据刷新下拉框"""
        if self.model_combo is None:
            return

        self.model_combo.blockSignals(True)
        self.model_combo.clear()

        models = self.models_by_category.get(category, [])

        # 用后端的`name`字段作为显示文本
        for m in models:
            name = m.get("name", "")
            # 第二个参数作为 userData 传 id，后面如果需要可以再从 DataHub 里查详情
            self.model_combo.addItem(name, userData=m.get("id"))

        self.model_combo.blockSignals(False)

        # 如果有数据，顺手更新标题
        if models:
            first_name = models[0].get("name", "")
            self.on_model_changed(first_name)

    def create_change_model(self):
        """创建模型选择面板（匹配图片中的ResNet-50显示）"""
        panel = QWidget(self)
        layout = QHBoxLayout(panel)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 20, 20, 20)

        # 模型标题
        self.model_title_label = SubtitleLabel("ResNet-50 - 深度残差网络训练", self)
        # 模型选择下拉框
        default_models = [
            "ResNet-50 - 深度残差网络",
            "VGG-16 - 经典卷积网络",
            "EfficientNet - 高效网络",
            "Vision Transformer - 视觉Transformer"
        ]
        self.control_panel = self.create_control_panel(default_models)

        self.control_panel.setFixedWidth(40)
        layout.addWidget(self.control_panel)
        layout.addWidget(self.model_title_label, alignment=Qt.AlignmentFlag.AlignCenter)
        return panel

    def create_control_panel(self, model_list):
        """创建模型选择下拉框"""
        panel = CardWidget(self)
        layout = QVBoxLayout(panel)
        layout.setSpacing(15)
        layout.setContentsMargins(2, 2, 2, 2)

        self.model_combo = Change_M_ComboBox(self)
        self.model_combo.addItems(model_list)
        self.model_combo.currentTextChanged.connect(self.on_model_changed)

        layout.addWidget(self.model_combo)
        return panel

    def create_left_panel(self):
        """左侧面板：数据选择（文件/数据集按钮 + 图片网格）"""
        panel = CardWidget(self)
        layout = QVBoxLayout(panel)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # 面板标题
        header_layout = QHBoxLayout()
        title = SubtitleLabel("数据选择", self)
        header_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addLayout(header_layout)

        # 图片网格（滚动区域）
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        # 网格容器
        self.left_grid_container = QWidget()
        self.left_grid_layout = QGridLayout(self.left_grid_container)
        self.left_grid_layout.setSpacing(10)
        self.left_grid_layout.setContentsMargins(5, 5, 5, 5)
        self.left_grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        scroll_area.setWidget(self.left_grid_container)
        layout.addWidget(scroll_area, 1)

        # 状态信息
        self.left_status_label = BodyLabel("未加载图片", self)
        self.left_status_label.setStyleSheet("color: #666; font-size: 13px;")
        layout.addWidget(self.left_status_label, alignment=Qt.AlignmentFlag.AlignCenter)

        # 进度条
        self.left_progress_bar = ProgressBar(self)
        self.left_progress_bar.setVisible(False)
        layout.addWidget(self.left_progress_bar)

        # 操作按钮（文件/数据集）
        btn_layout = QHBoxLayout()
        self.file_btn = PrimaryPushButton(FluentIcon.FOLDER, "文件", self)
        self.data_btn = PushButton(FluentIcon.BOOK_SHELF, "数据集", self)
        self.file_btn.clicked.connect(self.select_images)

        btn_layout.addWidget(self.file_btn)
        btn_layout.addWidget(self.data_btn)
        layout.addLayout(btn_layout)

        return panel

    def create_middle_panel(self):
        """中间面板：仅保留运行按钮（匹配图片布局）"""
        panel = QWidget(self)
        panel.setFixedSize(150, 100)
        panel.setStyleSheet("CardWidget { border: none; background-color: transparent; }")

        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        layout.setContentsMargins(8, 8, 8, 8)

        # 运行按钮
        self.run_btn = PrimaryPushButton("运行", self)
        self.run_btn.setFixedSize(120, 40)
        layout.addWidget(self.run_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        return panel

    def create_right_panel(self):
        """右侧面板：结果展示（匹配图片中的结果区域）"""
        panel = CardWidget(self)
        layout = QVBoxLayout(panel)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # 面板标题
        header_layout = QHBoxLayout()
        title = SubtitleLabel("结果", self)
        header_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addLayout(header_layout)

        # 结果网格（滚动区域）
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        # 网格容器
        self.right_grid_container = QWidget()
        self.right_grid_layout = QGridLayout(self.right_grid_container)
        self.right_grid_layout.setSpacing(10)
        self.right_grid_layout.setContentsMargins(5, 5, 5, 5)
        self.right_grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        scroll_area.setWidget(self.right_grid_container)
        layout.addWidget(scroll_area, 1)

        # 状态信息
        self.right_status_label = BodyLabel("暂无结果", self)
        self.right_status_label.setStyleSheet("color: #666; font-size: 13px;")
        layout.addWidget(self.right_status_label, alignment=Qt.AlignmentFlag.AlignCenter)

        # 进度条
        self.right_progress_bar = ProgressBar(self)
        self.right_progress_bar.setVisible(False)
        layout.addWidget(self.right_progress_bar)

        return panel

    def select_images(self):
        """选择图片文件（支持多选）"""
        file_paths, _ = QFileDialog.getOpenFileNames(
            self,
            "选择图片文件（可多选）",
            "",
            "图片文件 (*.png *.jpg *.jpeg *.bmp *.gif *.tiff *.webp);;所有文件 (*)"
        )

        if file_paths:
            self.load_multiple_images(file_paths)

    def load_multiple_images(self, image_paths):
        """加载图片到左侧数据选择面板"""
        self.left_progress_bar.setVisible(True)
        self.left_progress_bar.setValue(0)
        self.left_status_label.setText(f"正在加载 {len(image_paths)} 张图片...")

        # 启动加载线程
        self.load_thread = ImageLoadThread(image_paths)
        self.load_thread.image_loaded.connect(self.on_image_loaded)
        self.load_thread.progress_updated.connect(self.on_load_progress)
        self.load_thread.finished.connect(self.on_load_finished)
        self.load_thread.start()

    def on_image_loaded(self, image_path, pixmap):
        """图片加载完成后添加到左侧网格"""
        card = ImageDisplayCard(image_path, pixmap, self.left_grid_container)
        self.left_image_cards.append(card)
        self.all_image_paths.append(image_path)
        self.update_left_grid_layout()
        QTimer.singleShot(100, lambda: card.update_image_scale())

    def resizeEvent(self, event):
        """窗口缩放时，强制布局重算 + 事件循环刷新 + 全局重绘"""
        super().resizeEvent(event)
        self.update_left_grid_layout()  # 先更新布局结构
        for card in self.left_image_cards:
            card.update_image_scale()  # 强制卡片重新计算尺寸
            card.update()  # 强制卡片重绘
        # 强制Qt立即处理布局和重绘事件
        QApplication.processEvents()
        self.left_grid_container.update()
        self.left_panel.update()

    def update_left_grid_layout(self):
        """网格布局：根据图片数量动态调整列数，确保卡片均匀分布"""
        while self.left_grid_layout.count():
            item = self.left_grid_layout.takeAt(0)

        if not self.left_image_cards:
            self.left_status_label.setText("未加载图片")
            return

        count = len(self.left_image_cards)
        if count == 1:
            # 单张图片：占满容器
            card = self.left_image_cards[0]
            self.left_grid_layout.addWidget(card, 0, 0)
            self.left_grid_layout.setRowStretch(0, 1)
            self.left_grid_layout.setColumnStretch(0, 1)
        else:
            # 多张图片：动态计算列数（最多3列，且保证卡片不被过度压缩）
            container_width = self.left_grid_container.width()
            min_card_width = 180  # 卡片最小宽度（避免过度压缩）
            cols = min(3, max(1, container_width // min_card_width))  # 最多3列，最少1列

            # 若图片数量≤列数，强制列数为图片数量（避免单行多列导致卡片过小）
            if count <= cols:
                cols = count

            for idx, card in enumerate(self.left_image_cards):
                row = idx // cols
                col = idx % cols
                self.left_grid_layout.addWidget(card, row, col)
                self.left_grid_layout.setColumnStretch(col, 1)  # 每列均匀拉伸
            for row in range((count + cols - 1) // cols):
                self.left_grid_layout.setRowStretch(row, 1)  # 每行均匀拉伸

        # 强制所有卡片重新缩放
        for card in self.left_image_cards:
            card.update_image_scale()

    def on_load_progress(self, progress):
        """更新加载进度"""
        self.left_progress_bar.setValue(progress)

    def on_load_finished(self):
        """图片加载完成"""
        self.left_progress_bar.setVisible(False)
        count = len(self.left_image_cards)
        self.left_status_label.setText(f"已加载 {count} 张图片")

        InfoBar.success(
            title="加载成功",
            content=f"成功加载 {count} 张图片",
            parent=self,
            position=InfoBarPosition.TOP,
            duration=2000
        )

    def on_model_changed(self, model_name):
        """模型选择变化时更新标题"""
        self.model_title_label.setText(f"{model_name} 训练")



