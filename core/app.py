from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from utils.path_util import resource_path


class Application:
    def __init__(self, argv):
        QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
        # QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
        # QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
        self.qtapp = QApplication(argv)
        # Load global QSS
        # qss_path = resource_path("styles/theme.qss")
        # try:
        #     with open(qss_path, "r", encoding="utf-8") as f:
        #         self.qtapp.setStyleSheet(f.read())
        # except Exception as e:
        #     print(f"加载 QSS 失败: {e}")

        


    def run(self):
        from views.main_window import MainWindow
        self.window = MainWindow()
        self.window.show()
        # sys.exit(self.qtapp.exec())