from PyQt6.QtCore import QObject, pyqtSignal


class _SignalBus(QObject):
    """
    真正的信号对象，外部不直接实例化它
    """
    navigate = pyqtSignal(str)

    data_signal = pyqtSignal(str, dict)


# ✅ 单例：模块级全局实例，避免多次初始化
_signal_bus_instance = None

def SignalBus() -> _SignalBus:
    """
    外部调用这个函数获取信号总线对象，而不是直接实例化类
    """
    global _signal_bus_instance
    if _signal_bus_instance is None:
        _signal_bus_instance = _SignalBus()
    return _signal_bus_instance