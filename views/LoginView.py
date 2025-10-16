from PyQt6.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout
from PyQt6.QtCore import Qt
from core.signal_bus import SignalBus


class LoginView(QWidget):
    def __init__(self, router):
        super().__init__()
        self.router = router
        self.init_ui()

    def init_ui(self):
        self.setObjectName("page-login")

        title = QLabel("Welcome to MyApp")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        user_edit = QLineEdit()
        user_edit.setPlaceholderText("Username")
        user_edit.setObjectName("input")

        pwd_edit = QLineEdit()
        pwd_edit.setPlaceholderText("Password")
        pwd_edit.setEchoMode(QLineEdit.EchoMode.Password)
        pwd_edit.setObjectName("input")

        btn_login = QPushButton("Log in")
        btn_login.setObjectName("primary-btn")
        btn_login.clicked.connect(self.on_login)

        vbox = QVBoxLayout()
        vbox.addStretch()
        vbox.addWidget(title)
        vbox.addSpacing(10)
        vbox.addWidget(user_edit)
        vbox.addWidget(pwd_edit)
        vbox.addSpacing(10)
        vbox.addWidget(btn_login)
        vbox.addStretch()
        vbox.setContentsMargins(220, 100, 220, 100)

        self.setLayout(vbox)

    def on_login(self):
        # 示例：直接导航到 main
        SignalBus().navigate.emit('main')