# coding:utf-8
import sys

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon, QGuiApplication
from qfluentwidgets import (MSFluentWindow)
from qfluentwidgets import FluentIcon as FIF

from core.signal_bus import SignalBus
from ptypes.page_type import PageType
from utils.path_util import resource_path
from views.DatasetListView import DatasetListView
from views.DatasetGalleryView import DatasetGalleryView
# from views.ModelListView import ModelListView  # 已弃用：现在使用 ImageProcessView
from views.home_page import HomePage
from views.ImageProcessView import ImageProcessView
from views.navigation_frame import NavigationFrame


class MainWindow(MSFluentWindow):

    def __init__(self):
        super().__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        self.wins: list[NavigationFrame] = []

        self.init_navigation()
        self.init_window()

    def add_navigation_interface(self, interface, icon, text, icon_fill=None):
        self.wins.append(interface)
        self.addSubInterface(interface, icon, text, icon_fill)

    def init_navigation(self):
        self.add_navigation_interface(HomePage(), FIF.HOME, '主页', FIF.HOME_FILL)
        self.add_navigation_interface(ImageProcessView(), FIF.APPLICATION, '模型')
        self.add_navigation_interface(DatasetListView(), FIF.BOOK_SHELF, '数据集')
        self.dataset_gallery = DatasetGalleryView()
        self.wins.append(self.dataset_gallery)
        self.stackedWidget.addWidget(self.dataset_gallery)
        self.navigationInterface.setCurrentItem(PageType.HOME_PAGE.value)
        self.navigationInterface.hide()

        SignalBus().navigate.connect(self.change_view)

    def change_view(self, page_type: PageType):
        if self.navigationInterface.isHidden():
            self.navigationInterface.show()
        for win in self.wins:
            if win.objectName() == page_type.value:
                self.switchTo(win)

    def init_window(self):
        self.resize(1280, 720)
        self.setWindowIcon(QIcon(resource_path('assets/logo.png')))
        self.setWindowTitle('空间信息研究院 · 信息展示平台')

        screen_geometry = QGuiApplication.primaryScreen().availableGeometry()
        w, h = screen_geometry.width(), screen_geometry.height()
        self.move(w//2 - self.width()//2, h//2 - self.height()//2)
