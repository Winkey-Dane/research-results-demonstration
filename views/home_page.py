import sys
import os
from PyQt6.QtWidgets import (QApplication, QMainWindow, QPushButton, 
                             QVBoxLayout, QHBoxLayout, QWidget, QLabel,
                             QSizePolicy)
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QFont, QPalette, QColor, QPixmap, QDesktopServices

from core.signal_bus import SignalBus
from ptypes.page_type import PageType
from utils.path_util import resource_path
from views.navigation_frame import NavigationFrame


class HomePage(NavigationFrame):
    def __init__(self):
        super().__init__(PageType.HOME_PAGE, parent=None)
        
        # 中央容器（承载背景和内容）
        self.central_widget = self
        self.setStyleSheet("background: transparent;")
        
        # 1. 初始化图片背景（底层）
        self.init_image_background()
        # 2. 初始化内容层（上层：Logo、标题、按钮等）
        self.init_content_layout()
        
        # 初始尺寸适配
        self.adjust_sizes()

    def init_image_background(self):
        """设置图片背景：铺满窗口、保持比例、置于最底层"""
        self.background_label = QLabel(self.central_widget)
        self.background_label.setGeometry(self.central_widget.rect())
        self.background_label.setScaledContents(False)
        
        # 使用正确的背景图片路径并缓存原始图片
        image_path = resource_path("assets/Home/end_background.png")
        print(f"Loading background image from: {image_path}")
        self.original_background_pixmap = QPixmap(image_path)
        
        # 检查图片是否加载成功（调试用）
        if self.original_background_pixmap.isNull():
            print(f"⚠️ 背景图片加载失败！请检查路径：{image_path}")
            self.background_label.setStyleSheet("background-color: #333;")  # 加载失败时显示深灰色
        else:
            self._update_background_size()
        
        self.background_label.lower()  # 置于最底层
    
    def _update_background_size(self):
        """更新背景图片尺寸 - 从原始图片重新缩放"""
        if not self.original_background_pixmap.isNull():
            scaled_pixmap = self.original_background_pixmap.scaled(
                self.central_widget.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )
            self.background_label.setPixmap(scaled_pixmap)

    def init_content_layout(self):
        """初始化上层内容：Logo、标题、副标题、按钮等"""
        self.main_v_layout = QVBoxLayout(self.central_widget)
        self.main_v_layout.setContentsMargins(60, 60, 60, 60)
        self.main_v_layout.setSpacing(50)  # 手动控制组件间距
        self.main_v_layout.addStretch(1)  # 顶部伸缩空间

        # 添加 Logo
        self.add_logo()
        self.main_v_layout.addSpacing(70)  # Logo 与主标题之间的间距
        
        # 标题
        self.add_centered_title()
        self.main_v_layout.addSpacing(10)  # 主副标题间距
        # 副标题
        self.add_centered_subtitle()
        self.main_v_layout.addSpacing(20)  # 副标题与按钮间距
        # 按钮组
        self.add_centered_buttons()

        self.main_v_layout.addStretch(1)  # 底部伸缩空间

    def add_logo(self):
        """添加 Logo 图片，居中显示"""
        logo_layout = QHBoxLayout()
        logo_layout.addStretch(1)  # 左右伸缩，使 Logo 居中

        self.logo_label = QLabel()
        self.logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 使用正确的Logo图片路径并缓存原始图片
        logo_path = resource_path("assets/Home/logo.png")
        self.original_logo_pixmap = QPixmap(logo_path)

        if self.original_logo_pixmap.isNull():
            # Logo 加载失败时，显示文字替代
            print(f"⚠️ Logo 加载失败！请检查路径：{logo_path}")
            self.logo_label.setText("Logo")
            self.logo_label.setStyleSheet("color: #282d7a; font-size: 24px; font-weight: bold;")
        else:
            self._update_logo_size()

        logo_layout.addWidget(self.logo_label)
        logo_layout.addStretch(1)
        self.main_v_layout.addLayout(logo_layout)
    
    def _update_logo_size(self):
        """更新 Logo 尺寸 - 从原始图片重新缩放"""
        if not self.original_logo_pixmap.isNull():
            # 根据窗口大小动态调整 Logo 尺寸
            window_size = min(self.width(), self.height())
            logo_size = max(120, min(250, int(window_size * 0.15)))
            
            scaled_logo = self.original_logo_pixmap.scaled(
                logo_size, logo_size,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.logo_label.setPixmap(scaled_logo)
            # 设置 QLabel 的固定大小以匹配 pixmap，避免裁剪
            self.logo_label.setFixedSize(scaled_logo.size())

    def add_centered_title(self):
        title_layout = QHBoxLayout()
        title_layout.addStretch(1)
        
        self.title_label = QLabel("空间信息・成果全景")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 直接设置合适的字体大小
        title_font = QFont("Microsoft YaHei", 58)  # 调整为58px
        title_font.setWeight(QFont.Weight.Bold)
        self.title_label.setFont(title_font)
        
        self.title_label.setStyleSheet("""
            color: #282d7a;
            letter-spacing: 3px;
            text-shadow: 0 2px 4px rgba(0,0,0,0.3);
            font-family: "Microsoft YaHei" !important;
            font-size: 58px !important;
            font-weight: bold !important;
        """)
        self.title_label.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        
        title_layout.addWidget(self.title_label)
        title_layout.addStretch(1)
        self.main_v_layout.addLayout(title_layout)

    def add_centered_subtitle(self):
        subtitle_layout = QHBoxLayout()
        subtitle_layout.addStretch(1)
        
        self.subtitle_label = QLabel("研究院核心技术与应用成果数字化展示平台")
        self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 直接设置合适的字体大小
        subtitle_font = QFont("Microsoft YaHei", 32)  # 设置更大的副标题字体
        subtitle_font.setWeight(QFont.Weight.Normal)
        self.subtitle_label.setFont(subtitle_font)
        
        self.subtitle_label.setStyleSheet("""
            color: #282d7a;
            letter-spacing: 1px;
            text-shadow: 0 1px 3px rgba(0,0,0,0.1);
            font-family: "Microsoft YaHei" !important;
            font-size: 20px !important;
            font-weight: normal !important;
        """)
        self.subtitle_label.setWordWrap(False)
        self.subtitle_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        subtitle_layout.addWidget(self.subtitle_label)
        subtitle_layout.addStretch(1)
        self.main_v_layout.addLayout(subtitle_layout)

    def add_centered_buttons(self):
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch(1)
        
        button_group = QHBoxLayout()
        button_group.setSpacing(50)
        
        # 成果展示按钮（使用蓝色渐变）
        show_btn = QPushButton("成果展示")
        show_btn.clicked.connect(self.goto_show_page)
        show_btn.setFixedSize(200, 56)
        show_btn.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        
        # 蓝色渐变样式
        show_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0078d4, stop:1 #005a9e);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1084d8, stop:1 #0066b3);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #005a9e, stop:1 #004578);
            }
        """)
        
        # 关于我们按钮（使用青色渐变）
        about_btn = QPushButton("关于我们")
        about_btn.clicked.connect(self.goto_about_url)
        about_btn.setFixedSize(200, 56)
        about_btn.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        
        # 青色渐变样式
        about_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #17a2b8, stop:1 #138496);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1fb5cc, stop:1 #1698aa);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #138496, stop:1 #106d7e);
            }
        """)
        
        button_group.addWidget(show_btn)
        button_group.addWidget(about_btn)
        buttons_layout.addLayout(button_group)
        buttons_layout.addStretch(1)
        self.main_v_layout.addLayout(buttons_layout)

    def adjust_sizes(self):
        """窗口缩放时，调整文字、按钮尺寸"""
        window_width = self.width()
        window_height = self.height()
        base_size = min(window_width, window_height)

        # 主标题尺寸 - 设置固定的大字体，不依赖窗口大小
        title_font_size = 58  # 固定大小
        title_font = QFont("Microsoft YaHei", title_font_size)
        title_font.setWeight(QFont.Weight.Bold)
        self.title_label.setFont(title_font)
        
        # 副标题尺寸 - 设置固定的副标题字体
        subtitle_font_size = 32  # 固定大小
        subtitle_font = QFont("Microsoft YaHei", subtitle_font_size)
        subtitle_font.setWeight(QFont.Weight.Normal)
        self.subtitle_label.setFont(subtitle_font)
        
        # Logo 尺寸调整 - 从原始图片重新缩放
        if hasattr(self, 'original_logo_pixmap'):
            self._update_logo_size()
        
        # 按钮尺寸
        button_width = max(150, min(150, int(window_width * 0.15)))
        button_height = max(60, min(30, int(button_width * 0.25)))
        button_font_size = 18  # 固定按钮字体大小
        for btn in self.findChildren(QPushButton):
            btn.setFont(QFont("Arial", button_font_size, QFont.Weight.Bold))  # 同上，调整字体粗细枚举
            btn.setMinimumSize(button_width, button_height)
            btn.setMaximumSize(button_width, button_height)

    def resizeEvent(self, event):
        """窗口缩放时：1. 背景图片自适应；2. 内容尺寸调整"""
        super().resizeEvent(event)
        # 背景图片随窗口同步缩放（从原始图片重新缩放，避免质量下降）
        if hasattr(self, "background_label") and hasattr(self, "original_background_pixmap"):
            self.background_label.setGeometry(self.central_widget.rect())
            self._update_background_size()
            # 确保背景始终在最底层
            self.background_label.lower()
        self.adjust_sizes()

    def keyPressEvent(self, event):
    # 按 ESC 键退出全屏
        if event.key() == Qt.Key.Key_Escape:
            self.showNormal()  # 恢复正常窗口模式


    def goto_show_page(self):
        # 跳转到成果展示页面（确保Show_Page.py存在且适配PyQt6）
        print("成果展示按钮被点击")  # 添加这句
        SignalBus().navigate.emit(PageType.MODEL_PREVIEW)
    
    def goto_about_url(self):
        target_url = QUrl("https://siri.hdu.edu.cn/")  # 目标链接
        QDesktopServices.openUrl(target_url)  # 调用系统默认浏览器打开链接

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = QMainWindow()
    window.setCentralWidget(HomePage(window))
    window.showMaximized()
    sys.exit(app.exec())  # PyQt6 中 exec_() 改为 exec()