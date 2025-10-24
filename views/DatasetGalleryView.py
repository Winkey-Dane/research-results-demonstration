from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QFrame, QScrollArea, QGridLayout, QLineEdit, QDialog, QSpinBox)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QPixmap, QCursor

from utils.path_util import resource_path
from widgets.dataset_selector import DatasetSelector
from widgets.custom_widgets import LittleButton, BackButton
from core.signal_bus import SignalBus
import os
import glob


class ImageLoadThread(QThread):
    """图片加载线程"""
    image_loaded = pyqtSignal(str, QPixmap)  # 图片路径, 缩略图
    
    def __init__(self, image_paths, thumbnail_size):
        super().__init__()
        self.image_paths = image_paths
        self.thumbnail_size = thumbnail_size
        self._is_running = True
    
    def run(self):
        for img_path in self.image_paths:
            if not self._is_running:
                break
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
                print(f"加载图片失败 {img_path}: {e}")
    
    def stop(self):
        self._is_running = False


class ImageThumbnail(QFrame):
    """图片缩略图组件"""
    clicked = pyqtSignal(str)  # 点击时发送图片路径
    
    def __init__(self, img_path=None, thumbnail_size=150, parent=None):
        super().__init__(parent)
        self.img_path = img_path
        self.thumbnail_size = thumbnail_size
        self.init_ui()
    
    def init_ui(self):
        self.setObjectName("image-thumbnail")
        self.setStyleSheet("""
            QFrame#image-thumbnail {
                background: #f0f0f0;
                border: 1px solid #dee2e6;
                border-radius: 4px;
            }
            QFrame#image-thumbnail:hover {
                border-color: #adb5bd;
                background: #e9ecef;
            }
        """)
        self.setFixedSize(self.thumbnail_size + 10, self.thumbnail_size + 40)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        
        layout = QVBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        
        # 图片标签
        self.image_label = QLabel("加载中...")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet("background: transparent; color: #6c757d; font-size: 11px;")
        self.image_label.setFixedSize(self.thumbnail_size, self.thumbnail_size)
        
        # 文件名标签
        self.name_label = QLabel("")
        self.name_label.setStyleSheet("background: transparent; color: #495057; font-size: 10px;")
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setWordWrap(True)
        self.name_label.setMaximumHeight(25)
        
        layout.addWidget(self.image_label)
        layout.addWidget(self.name_label)
        
        self.setLayout(layout)
    
    def set_image(self, pixmap, img_path):
        """设置图片"""
        self.img_path = img_path
        self.image_label.setPixmap(pixmap)
        self.image_label.setStyleSheet("background: transparent;")
        self.name_label.setText(os.path.basename(img_path))
    
    def mousePressEvent(self, event):
        """鼠标点击事件"""
        if event.button() == Qt.MouseButton.LeftButton and self.img_path:
            self.clicked.emit(self.img_path)
        super().mousePressEvent(event)


class ImagePreviewDialog(QDialog):
    """图片预览对话框"""
    
    def __init__(self, img_path, parent=None):
        super().__init__(parent)
        self.img_path = img_path
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(f"预览 - {os.path.basename(self.img_path)}")
        self.setModal(True)
        self.resize(800, 600)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 图片显示
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet("background: #000; border-radius: 4px;")
        
        try:
            pixmap = QPixmap(self.img_path)
            if not pixmap.isNull():
                scaled = pixmap.scaled(760, 520, Qt.AspectRatioMode.KeepAspectRatio,
                                      Qt.TransformationMode.SmoothTransformation)
                self.image_label.setPixmap(scaled)
        except Exception as e:
            self.image_label.setText(f"加载失败: {e}")
            self.image_label.setStyleSheet("background: #f8f9fa; color: #dc3545;")
        
        # 关闭按钮
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.close)
        close_btn.setStyleSheet("""
            QPushButton {
                padding: 8px 20px;
                background: #6c757d;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 13px;
            }
            QPushButton:hover {
                background: #5a6268;
            }
        """)
        
        layout.addWidget(self.image_label, 1)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        
        self.setLayout(layout)


class DatasetGalleryView(QWidget):
    """数据集图片浏览页（支持分页）"""
    
    def __init__(self, router, dataset_type="SAR"):
        super().__init__()
        self.router = router
        self.dataset_type = dataset_type
        self.COLUMNS = 5  # 每行5张
        self.PER_PAGE = 20  # 每页20张
        self.THUMBNAIL_SIZE = 150
        
        self.current_page = 1
        self.total_pages = 1
        self.image_paths = []
        self.load_thread = None
        self.thumbnails = []
        
        self.init_ui()
        self.load_image_paths()
    
    def init_ui(self):
        self.setObjectName("page-dataset-gallery")
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # 顶部栏：返回按钮 + 数据集选择器
        top_layout = QHBoxLayout()
        top_layout.setSpacing(20)
        
        back_btn = BackButton()
        back_btn.clicked.connect(lambda: SignalBus().navigate.emit('dataset_list'))
        
        self.dataset_selector = DatasetSelector(self.dataset_type)
        self.dataset_selector.dataset_changed.connect(self.on_dataset_changed)
        
        top_layout.addWidget(back_btn)
        top_layout.addWidget(self.dataset_selector)
        top_layout.addStretch()
        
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
        
        # 图片容器
        self.image_container = QWidget()
        self.image_container.setStyleSheet("background: transparent;")
        self.image_layout = QGridLayout()
        self.image_layout.setSpacing(10)
        self.image_layout.setContentsMargins(0, 0, 0, 0)
        self.image_container.setLayout(self.image_layout)
        
        scroll_area.setWidget(self.image_container)
        
        # 分页控制栏
        pagination_layout = QHBoxLayout()
        pagination_layout.setSpacing(10)
        
        self.prev_btn = LittleButton("上一页")
        self.prev_btn.clicked.connect(self.prev_page)
        
        self.page_label = QLabel("第 1 页 / 共 1 页")
        self.page_label.setStyleSheet("font-size: 13px; color: #495057;")
        self.page_label.setMinimumWidth(150)
        self.page_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.next_btn = LittleButton("下一页")
        self.next_btn.clicked.connect(self.next_page)
        
        self.page_input = QLineEdit()
        self.page_input.setPlaceholderText("页码")
        self.page_input.setFixedWidth(60)
        self.page_input.setStyleSheet("""
            QLineEdit {
                padding: 5px;
                border: 1px solid #ced4da;
                border-radius: 4px;
                font-size: 12px;
            }
        """)
        
        jump_btn = LittleButton("跳转")
        jump_btn.clicked.connect(self.jump_page)
        
        pagination_layout.addWidget(self.prev_btn)
        pagination_layout.addWidget(self.page_label)
        pagination_layout.addWidget(self.next_btn)
        pagination_layout.addSpacing(20)
        pagination_layout.addWidget(self.page_input)
        pagination_layout.addWidget(jump_btn)
        pagination_layout.addStretch()
        
        # 组合布局
        main_layout.addLayout(top_layout)
        main_layout.addWidget(scroll_area, 1)
        main_layout.addLayout(pagination_layout)
        
        self.setLayout(main_layout)
    
    def load_image_paths(self):
        """加载所有图片路径"""
        # 根据数据集类型确定图片文件夹
        if self.dataset_type == "SAR":
            folder = "model01/SAR/test/images"
        else:  # Visible
            folder = "model01/Visible/train/images"
        
        image_folder = os.path.join(resource_path("assets/web/static/datasets"), folder)
        
        if not os.path.exists(image_folder):
            self.show_empty_state(f"文件夹不存在: {folder}")
            return
        
        # 加载所有图片
        exts = ['*.jpg', '*.jpeg', '*.png', '*.bmp']
        self.image_paths = []
        for ext in exts:
            self.image_paths.extend(glob.glob(os.path.join(image_folder, ext)))
        self.image_paths = sorted(self.image_paths)
        
        # 计算总页数
        self.total_pages = max(1, (len(self.image_paths) + self.PER_PAGE - 1) // self.PER_PAGE)
        
        if self.image_paths:
            self.load_page(1)
        else:
            self.show_empty_state("未找到图片")
    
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
            thumbnail.clicked.connect(self.show_preview)
            self.image_layout.addWidget(thumbnail, row, col)
            self.thumbnails.append((thumbnail, img_path))
        
        # 更新页码显示
        self.update_page_info()
        
        # 启动加载线程
        self.load_thread = ImageLoadThread(current_page_paths, self.THUMBNAIL_SIZE)
        self.load_thread.image_loaded.connect(self.on_image_loaded)
        self.load_thread.start()
    
    def on_image_loaded(self, img_path, pixmap):
        """图片加载完成回调"""
        for thumbnail, path in self.thumbnails:
            if path == img_path:
                thumbnail.set_image(pixmap, img_path)
                break
    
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
        self.load_image_paths()
    
    def show_preview(self, img_path):
        """显示图片预览"""
        dialog = ImagePreviewDialog(img_path, self)
        dialog.exec()
    
    def closeEvent(self, event):
        """关闭事件"""
        if self.load_thread and self.load_thread.isRunning():
            self.load_thread.stop()
            self.load_thread.wait()
        super().closeEvent(event)



