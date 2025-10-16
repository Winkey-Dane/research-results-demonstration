import sys
import os
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtCore import Qt
from core.router import Router


def resource_path(relative_path: str) -> str:
    """兼容 PyInstaller 的资源路径解析"""
    try:
        base_path = sys._MEIPASS  # type: ignore
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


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
        self.window.setMinimumSize(600, 300)
        self.window.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        # Router (QStackedWidget) will manage central widget
        self.router = Router(self.window)

    def run(self):
        # 确保已经设置了 central widget，否则创建一个空的
        if self.window.centralWidget() is None:
            from PyQt6.QtWidgets import QLabel
            self.window.setCentralWidget(QLabel("Router not loaded"))
        self.window.show()
        sys.exit(self.qtapp.exec())