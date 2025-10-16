from PyQt6.QtWidgets import QPushButton
from PyQt6.QtCore import pyqtProperty


class FlatButton(QPushButton):
    def __init__(self, text=""):
        super().__init__(text)
        self.setCursor(self.cursor())
        self.setObjectName("flat-btn")