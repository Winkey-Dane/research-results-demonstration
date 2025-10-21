import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QPushButton, 
                             QVBoxLayout, QHBoxLayout, QWidget, QLabel,
                             QSizePolicy)
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QFont, QPixmap, QDesktopServices
from core.signal_bus import SignalBus


class MainView(QWidget):
    def __init__(self, router):
        super().__init__()
        self.router = router
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("空间信息研究院")
        self.setGeometry(500, 500, 1500, 900)
        self.setMinimumSize(900, 500)
        
        # 加载QSS样式
        self.load_qss_style("home_style.qss")
        
        # 中央容器（承载背景和内容）
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.central_widget.setObjectName("central_widget")  # 用于QSS定位
        
        # 1. 初始化图片背景（底层）
        self.init_image_background()
        # 2. 初始化内容层（上层：Logo、标题、按钮等）
        self.init_content_layout()
        
        # 初始尺寸适配
        self.adjust_sizes()

    def load_qss_style(self, qss_path):
        """加载QSS样式文件"""
        try:
            with open(qss_path, 'r', encoding='utf-8') as f:
                self.setStyleSheet(f.read())
        except Exception as e:
            print(f"加载QSS样式失败：{e}")

    def init_image_background(self):
        """设置图片背景：铺满窗口、保持比例、置于最底层"""
        self.background_label = QLabel(self.central_widget)
        self.background_label.setObjectName("background_label")  # 用于QSS定位
        self.background_label.setGeometry(self.central_widget.rect())
        # 替换为你的背景图片路径（同目录下的图片文件）
        image_path = "background.png"  
        pixmap = QPixmap(image_path)
        
        # 检查图片是否加载成功（调试用）
        if pixmap.isNull():
            print(f"⚠️ 背景图片加载失败！请检查路径：{image_path}")
            self.background_label.setStyleSheet("background-color: #333;")  # 加载失败时显示深灰色
        else:
            self.background_label.setPixmap(pixmap.scaled(
                self.central_widget.size(),
                Qt.KeepAspectRatioByExpanding,  # 保持比例并铺满
                Qt.SmoothTransformation  # 平滑缩放
            ))
        
        self.background_label.lower()  # 置于最底层

    def init_content_layout(self):
        """初始化上层内容：Logo、标题、副标题、按钮等"""
        self.main_v_layout = QVBoxLayout(self.central_widget)
        self.main_v_layout.setContentsMargins(60, 60, 60, 60)
        self.main_v_layout.setSpacing(100)  # 手动控制组件间距
        self.main_v_layout.addStretch(1)  # 顶部伸缩空间

        # 添加 Logo
        self.add_logo()
        self.main_v_layout.addSpacing(200)  # Logo 与主标题之间的间距
        
        # 标题
        self.add_centered_title()
        self.main_v_layout.addSpacing(10)  # 主副标题间距
        # 副标题
        self.add_centered_subtitle()
        self.main_v_layout.addSpacing(100)  # 副标题与按钮间距
        # 按钮组
        self.add_centered_buttons()

        self.main_v_layout.addStretch(1)  # 底部伸缩空间

    def add_logo(self):
        """添加 Logo 图片，居中显示"""
        logo_layout = QHBoxLayout()
        logo_layout.addStretch(1)  # 左右伸缩，使 Logo 居中

        self.logo_label = QLabel()
        self.logo_label.setObjectName("logo_label")  # 用于QSS定位
        logo_path = "logo.png"  # 替换为你的 Logo 图片路径（同目录下）
        logo_pixmap = QPixmap(logo_path)

        if logo_pixmap.isNull():
            # Logo 加载失败时，显示文字替代
            print(f"⚠️ Logo 加载失败！请检查路径：{logo_path}")
            self.logo_label.setText("Logo")
            self.logo_label.setAlignment(Qt.AlignCenter)
        else:
            # 缩放 Logo 到合适尺寸
            scaled_logo = logo_pixmap.scaled(
                400, 400, 
                Qt.KeepAspectRatio,  # 保持图片比例
                Qt.SmoothTransformation  # 平滑缩放
            )
            self.logo_label.setPixmap(scaled_logo)

        self.logo_label.setAlignment(Qt.AlignCenter)
        logo_layout.addWidget(self.logo_label)
        logo_layout.addStretch(1)
        self.main_v_layout.addLayout(logo_layout)

    def add_centered_title(self):
        title_layout = QHBoxLayout()
        title_layout.addStretch(1)
        
        self.title_label = QLabel("空间信息・成果全景")
        self.title_label.setObjectName("title_label")  # 用于QSS定位
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        
        title_layout.addWidget(self.title_label)
        title_layout.addStretch(1)
        self.main_v_layout.addLayout(title_layout)

    def add_centered_subtitle(self):
        subtitle_layout = QHBoxLayout()
        subtitle_layout.addStretch(1)
        
        self.subtitle_label = QLabel("研究院核心技术与应用成果数字化展示平台")
        self.subtitle_label.setObjectName("subtitle_label")  # 用于QSS定位
        self.subtitle_label.setAlignment(Qt.AlignCenter)
        self.subtitle_label.setWordWrap(False)
        self.subtitle_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        subtitle_layout.addWidget(self.subtitle_label)
        subtitle_layout.addStretch(1)
        self.main_v_layout.addLayout(subtitle_layout)

    def add_centered_buttons(self):
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch(1)
        
        button_group = QHBoxLayout()
        button_group.setSpacing(50)
        
        # 成果展示按钮（初始状态为悬浮样式）
        self.show_btn = QPushButton("成果展示")
        self.show_btn.setObjectName("show_btn")  # 用于QSS定位
        self.show_btn.clicked.connect(self.goto_show_page)
        
        # 关于我们按钮（保持默认样式）
        self.about_btn = QPushButton("关于我们")
        self.about_btn.setObjectName("about_btn")  # 用于QSS定位
        self.about_btn.clicked.connect(self.goto_about_url) 
        
        button_group.addWidget(self.show_btn)
        button_group.addWidget(self.about_btn)
        buttons_layout.addLayout(button_group)
        buttons_layout.addStretch(1)
        self.main_v_layout.addLayout(buttons_layout)

    def adjust_sizes(self):
        """窗口缩放时，调整文字、按钮尺寸"""
        window_width = self.width()
        window_height = self.height()
        base_size = min(window_width, window_height)
        
        # 主标题尺寸
        title_font_size = max(30, min(60, int(base_size * 0.08)))
        title_font = QFont("Orbitron, Roboto, sans-serif")
        title_font.setPointSize(title_font_size)
        title_font.setWeight(600)
        self.title_label.setFont(title_font)
        
        # 副标题尺寸
        subtitle_font_size = max(16, min(20, int(window_width * 0.015)))
        self.subtitle_label.setFont(QFont("Arial", subtitle_font_size))
        
        # 按钮尺寸
        button_width = max(300, min(250, int(window_width * 0.15)))
        button_height = max(100, min(60, int(button_width * 0.25)))
        button_font_size = max(12, min(16, int(button_height * 0.3)))
        for btn in [self.show_btn, self.about_btn]:
            btn.setFont(QFont("Arial", button_font_size, QFont.Bold))
            btn.setMinimumSize(button_width, button_height)
            btn.setMaximumSize(button_width, button_height)

    def resizeEvent(self, event):
        """窗口缩放时：1. 背景图片自适应；2. 内容尺寸调整"""
        super().resizeEvent(event)
        # 背景图片随窗口同步缩放
        if hasattr(self, "background_label"):
            self.background_label.setGeometry(self.central_widget.rect())
            if self.background_label.pixmap():
                self.background_label.setPixmap(
                    self.background_label.pixmap().scaled(
                        self.central_widget.size(),
                        Qt.KeepAspectRatioByExpanding,
                        Qt.SmoothTransformation
                    )
                )
        self.adjust_sizes()

    def goto_about_url(self):
        target_url = QUrl("https://siri.hdu.edu.cn/")  # 目标链接
        QDesktopServices.openUrl(target_url)  # 调用系统默认浏览器打开链接


    def on_logout(self):
        SignalBus().navigate.emit('login')