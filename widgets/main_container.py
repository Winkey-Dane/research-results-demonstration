"""
主容器布局 - 整合侧边栏和内容区域
"""
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QStackedWidget
from PyQt6.QtCore import Qt
from widgets.sidebar import Sidebar


class MainContainer(QWidget):
    """主容器 - 侧边栏 + 内容堆栈"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.sidebar = None
        self.content_stack = None
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        # 设置无边距的主布局
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 创建侧边栏
        self.sidebar = Sidebar()
        
        # 创建内容堆栈
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet("""
            QStackedWidget {
                background: white;
                border: none;
            }
        """)
        
        # 添加到布局
        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.content_stack, 1)  # 内容区域占据剩余空间
        
        self.setLayout(main_layout)
    
    def get_sidebar(self):
        """获取侧边栏实例"""
        return self.sidebar
    
    def get_content_stack(self):
        """获取内容堆栈实例"""
        return self.content_stack

