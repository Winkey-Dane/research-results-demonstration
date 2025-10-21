"""
侧边栏导航组件
提供主要功能模块的快速切换
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap, QFont, QIcon
import os


class SidebarButton(QPushButton):
    """侧边栏导航按钮"""
    def __init__(self, text, icon_path=None, parent=None):
        super().__init__(text, parent)
        self.icon_path = icon_path
        self.is_active = False
        
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(50)
        
        # 加载图标
        if icon_path and os.path.exists(icon_path):
            icon = QIcon(icon_path)
            self.setIcon(icon)
            from PyQt6.QtCore import QSize
            self.setIconSize(QSize(24, 24))
        
        self.update_style()
    
    def set_active(self, active):
        """设置激活状态"""
        self.is_active = active
        self.setChecked(active)
        self.update_style()
    
    def update_style(self):
        """更新样式"""
        if self.is_active:
            self.setStyleSheet("""
                SidebarButton {
                    background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, 
                        stop:0 rgba(66, 153, 225, 0.9), stop:1 rgba(49, 130, 206, 0.9));
                    color: white;
                    border: none;
                    border-radius: 8px;
                    text-align: left;
                    padding: 12px 20px;
                    font-size: 14px;
                    font-weight: 600;
                }
                SidebarButton:hover {
                    background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, 
                        stop:0 rgba(66, 153, 225, 1.0), stop:1 rgba(49, 130, 206, 1.0));
                }
            """)
        else:
            self.setStyleSheet("""
                SidebarButton {
                    background: transparent;
                    color: #4a5568;
                    border: none;
                    border-radius: 8px;
                    text-align: left;
                    padding: 12px 20px;
                    font-size: 14px;
                    font-weight: 500;
                }
                SidebarButton:hover {
                    background: rgba(237, 242, 247, 0.8);
                    color: #2d3748;
                }
                SidebarButton:pressed {
                    background: rgba(226, 232, 240, 1.0);
                }
            """)


class Sidebar(QWidget):
    """侧边栏组件"""
    navigate = pyqtSignal(str)  # 导航信号
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.buttons = {}
        self.current_page = None
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        # 设置固定宽度
        self.setFixedWidth(260)
        self.setStyleSheet("""
            Sidebar {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f7fafc, stop:1 #edf2f7);
                border-right: 1px solid #e2e8f0;
            }
        """)
        
        # 主布局
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(15, 20, 15, 20)
        main_layout.setSpacing(0)
        
        # Logo区域
        logo_widget = self.create_logo_section()
        main_layout.addWidget(logo_widget)
        
        main_layout.addSpacing(30)
        
        # 导航菜单区域
        nav_widget = self.create_navigation_section()
        main_layout.addWidget(nav_widget)
        
        main_layout.addStretch()
        
        # 底部信息区域
        footer_widget = self.create_footer_section()
        main_layout.addWidget(footer_widget)
        
        self.setLayout(main_layout)
    
    def create_logo_section(self):
        """创建Logo区域"""
        widget = QFrame()
        widget.setStyleSheet("background: transparent; border: none;")
        
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(5)
        
        # Logo图标
        logo_label = QLabel("🔬")
        logo_label.setStyleSheet("""
            font-size: 36px;
            background: transparent;
        """)
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 应用标题
        title_label = QLabel("研究成果展示")
        title_label.setStyleSheet("""
            font-size: 16px;
            font-weight: 700;
            color: #2d3748;
            background: transparent;
        """)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 副标题
        subtitle_label = QLabel("Research Platform")
        subtitle_label.setStyleSheet("""
            font-size: 11px;
            color: #718096;
            background: transparent;
        """)
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(logo_label)
        layout.addWidget(title_label)
        layout.addWidget(subtitle_label)
        
        widget.setLayout(layout)
        return widget
    
    def create_navigation_section(self):
        """创建导航菜单区域"""
        widget = QFrame()
        widget.setStyleSheet("background: transparent; border: none;")
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        # 菜单标题
        menu_title = QLabel("主菜单")
        menu_title.setStyleSheet("""
            font-size: 11px;
            font-weight: 600;
            color: #a0aec0;
            background: transparent;
            padding-left: 12px;
            padding-bottom: 8px;
        """)
        layout.addWidget(menu_title)
        
        # 导航按钮配置
        base_path = os.path.abspath(".")
        navigation_items = [
            {
                "name": "主页",
                "route": "main",
                "icon": os.path.join(base_path, "web/static/images/icons/home.png")
            },
            {
                "name": "图片处理",
                "route": "image_process",
                "icon": os.path.join(base_path, "web/static/images/icons/gc1.png")
            },
            {
                "name": "模型库",
                "route": "model_list",
                "icon": os.path.join(base_path, "web/static/images/icons/gc2.png")
            },
            {
                "name": "数据集浏览",
                "route": "dataset_list",
                "icon": os.path.join(base_path, "web/static/images/icons/gc3.png")
            },
            {
                "name": "模型演示",
                "route": "model_demo",
                "icon": os.path.join(base_path, "web/static/images/icons/gc4.png")
            }
        ]
        
        # 创建导航按钮
        for item in navigation_items:
            btn = SidebarButton(
                text=f"  {item['name']}",
                icon_path=item['icon'] if os.path.exists(item['icon']) else None
            )
            btn.clicked.connect(lambda checked, route=item['route']: self.on_button_clicked(route))
            self.buttons[item['route']] = btn
            layout.addWidget(btn)
        
        widget.setLayout(layout)
        return widget
    
    def create_footer_section(self):
        """创建底部区域"""
        widget = QFrame()
        widget.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 0.6);
                border: 1px solid #e2e8f0;
                border-radius: 10px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 12, 15, 12)
        layout.setSpacing(8)
        
        # 用户信息
        user_label = QLabel("👤 管理员")
        user_label.setStyleSheet("""
            font-size: 13px;
            font-weight: 600;
            color: #2d3748;
            background: transparent;
        """)
        
        # 退出按钮
        logout_btn = QPushButton("🚪 退出登录")
        logout_btn.setObjectName("logout-btn")
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.setStyleSheet("""
            QPushButton#logout-btn {
                background: transparent;
                color: #e53e3e;
                border: none;
                text-align: left;
                padding: 6px 0;
                font-size: 12px;
                font-weight: 500;
            }
            QPushButton#logout-btn:hover {
                color: #c53030;
                text-decoration: underline;
            }
        """)
        logout_btn.clicked.connect(lambda: self.navigate.emit('login'))
        
        layout.addWidget(user_label)
        layout.addWidget(logout_btn)
        
        widget.setLayout(layout)
        return widget
    
    def on_button_clicked(self, route):
        """按钮点击事件"""
        self.set_active_page(route)
        self.navigate.emit(route)
    
    def set_active_page(self, route):
        """设置当前激活的页面"""
        # 更新按钮状态
        for page_route, button in self.buttons.items():
            button.set_active(page_route == route)
        
        self.current_page = route

