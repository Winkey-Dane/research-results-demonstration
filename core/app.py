import asyncio
import sys
import os

from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtCore import Qt
from qasync import QEventLoop

from core.router import Router
from utils.path_util import resource_path


class Application:
    def __init__(self, argv):
        self.qtapp = QApplication(argv)
        # Load global QSS
        qss_path = resource_path("styles/theme.qss")
        try:
            with open(qss_path, "r", encoding="utf-8") as f:
                self.qtapp.setStyleSheet(f.read())
        except Exception as e:
            print(f"加载 QSS 失败: {e}")

        self.window = QMainWindow()
        self.window.setWindowTitle("信息处理平台")
        self.window.setWindowIcon(QIcon(resource_path("assets/icon.ico")))
        self.window.setMinimumSize(600, 300)
        self.window.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        # Router (QStackedWidget) will manage central widget

    def run(self):
        print("app run")
        self.router = Router(self.window)
        # 确保已经设置了 central widget，否则创建一个空的
        if self.window.centralWidget() is None:
            from PyQt6.QtWidgets import QLabel
            self.window.setCentralWidget(QLabel("Router not loaded"))
        self.window.show()
        # sys.exit(self.qtapp.exec())