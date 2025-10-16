from PyQt6.QtWidgets import QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout
from PyQt6.QtCore import Qt
from core.signal_bus import SignalBus


class MainView(QWidget):
    def __init__(self, router):
        super().__init__()
        self.router = router
        self.init_ui()

    def init_ui(self):
        self.setObjectName("page-main")

        header = QLabel("Main Dashboard")
        header.setObjectName("title")
        header.setAlignment(Qt.AlignmentFlag.AlignLeft)

        btn_logout = QPushButton("Log out")
        btn_logout.setObjectName("secondary-btn")
        btn_logout.clicked.connect(self.on_logout)

        top_layout = QHBoxLayout()
        top_layout.addWidget(header)
        top_layout.addStretch()
        top_layout.addWidget(btn_logout)

        body_label = QLabel("This is the main page. Add widgets and custom components here.")
        body_label.setWordWrap(True)

        vbox = QVBoxLayout()
        vbox.addLayout(top_layout)
        vbox.addSpacing(20)
        vbox.addWidget(body_label)
        vbox.addStretch()
        vbox.setContentsMargins(20, 20, 20, 20)

        self.setLayout(vbox)

    def on_logout(self):
        SignalBus().navigate.emit('login')