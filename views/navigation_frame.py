from PyQt6.QtWidgets import QFrame

from ptypes.page_type import PageType


class NavigationFrame(QFrame):

    def __init__(self, page_type: PageType, parent=None):
        super().__init__(parent=parent)
        print("NavigationFrame init", page_type.value)
        self.setObjectName(page_type.value)