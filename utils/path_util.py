import os, sys


def resource_path(relative_path: str) -> str:
    """兼容 PyInstaller 的资源路径解析"""
    try:
        base_path = sys._MEIPASS  # type: ignore
    except Exception:
        base_path = os.path.abspath(".")
    # print(base_path)
    return os.path.join(base_path, relative_path)