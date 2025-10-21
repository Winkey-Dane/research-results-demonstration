from PyQt6.QtWidgets import QStackedWidget, QWidget

from animations.slide_switch import slide_switch
from views.LoginView import LoginView
from views.MainView import MainView
from views.ImageProcessView import ImageProcessView
from views.ModelDemoView import ModelDemoView
from views.ModelListView import ModelListView
from views.DatasetListView import DatasetListView
from views.DatasetGalleryView import DatasetGalleryView
from core.signal_bus import SignalBus
from widgets.main_container import MainContainer

print("Router initialized successfully")

class Router:
    def __init__(self, main_window):
        self.main_window = main_window
        self.main_container = None
        self.content_stack = None
        self.sidebar = None
        self.pages = {}
        self.is_logged_in = False

        # 创建外层堆栈（用于登录页和主容器的切换）
        self.outer_stack = QStackedWidget()
        
        # 创建登录页
        self.login_page = LoginView(self)
        self.outer_stack.addWidget(self.login_page)
        
        # 创建主容器（侧边栏 + 内容区域）
        self.main_container = MainContainer()
        self.content_stack = self.main_container.get_content_stack()
        self.sidebar = self.main_container.get_sidebar()
        self.outer_stack.addWidget(self.main_container)
        
        # 注册所有内容页面到主容器的堆栈中
        self.register('main', MainView(self))
        self.register('image_process', ImageProcessView(self))
        self.register('model_demo', ModelDemoView(self))
        self.register('model_list', ModelListView(self))
        self.register('dataset_list', DatasetListView(self))
        
        # 数据集浏览页
        self.register('dataset_gallery:SAR', DatasetGalleryView(self, "SAR"))
        self.register('dataset_gallery:Visible', DatasetGalleryView(self, "Visible"))

        # 设置初始页面为登录页
        self.outer_stack.setCurrentIndex(0)
        self.main_window.setCentralWidget(self.outer_stack)

        # 连接侧边栏导航信号
        self.sidebar.navigate.connect(self.handle_navigate)
        
        # 监听全局导航信号
        SignalBus().navigate.connect(self.handle_navigate)

    def register(self, name: str, widget: QWidget):
        """注册页面到内容堆栈"""
        self.pages[name] = widget
        self.content_stack.addWidget(widget)

    def handle_navigate(self, name: str):
        """处理导航请求"""
        # 特殊处理：登录页
        if name == 'login':
            self.is_logged_in = False
            self.outer_stack.setCurrentIndex(0)  # 切换到登录页
            return
        
        # 如果是从登录页进入主应用
        if not self.is_logged_in and name == 'main':
            self.is_logged_in = True
            self.outer_stack.setCurrentIndex(1)  # 切换到主容器
            self.sidebar.set_active_page('main')
            new_index = self.content_stack.indexOf(self.pages['main'])
            self.content_stack.setCurrentIndex(new_index)
            return
        
        # 普通页面导航
        if name not in self.pages:
            print(f"[Router] Page {name} not found")
            return

        # 更新侧边栏激活状态
        self.sidebar.set_active_page(name)
        
        # 切换内容页面（使用动画）
        new_index = self.content_stack.indexOf(self.pages[name])
        slide_switch(self.content_stack, new_index, direction="left")