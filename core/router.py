from PyQt6.QtWidgets import QStackedWidget, QWidget

from animations.slide_switch import slide_switch
from views.LoginView import LoginView
from views.MainView import MainView
from core.signal_bus import SignalBus

print("Router initialized successfully")

class Router:
    def __init__(self, main_window):
        self.main_window = main_window
        self.stack = QStackedWidget()
        self.pages = {}

        # add view
        self.register('login', LoginView(self))
        self.register('main', MainView(self))

        # set initial
        self.stack.setCurrentWidget(self.pages['login'])
        self.main_window.setCentralWidget(self.stack)

        # listen to global signals
        SignalBus().navigate.connect(self.handle_navigate)

    def register(self, name: str, widget: QWidget):
        self.pages[name] = widget
        self.stack.addWidget(widget)

    def handle_navigate(self, name: str):
        if name not in self.pages:
            print(f"[Router] Page {name} not found")
            return

        new_index = self.stack.indexOf(self.pages[name])
        slide_switch(self.stack, new_index, direction="left")  # ✅ 所有跳转固定左滑