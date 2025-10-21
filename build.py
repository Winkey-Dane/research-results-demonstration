#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
跨平台 PyQt6 打包脚本
支持 Windows / macOS / Linux
"""

import os
import sys
import platform
import subprocess
import shutil

# =============================
# 🔧 基础配置
# =============================
APP_NAME = "信息处理平台"
ENTRY_FILE = "main.py"
ICON_PATH = "assets/icon.png"
EXTRA_DATA = [
    ("styles/theme.qss", "styles"),
    ("assets", "assets"),
]
WINDOWED = True          # True: 隐藏控制台窗口
ONE_FILE = True          # 打包为单文件
CLEAN_BUILD = True       # 清理旧构建
LOG_LEVEL = "INFO"       # DEBUG / INFO / WARN / ERROR


# =============================
# 🧰 工具函数
# =============================

def color(text, code):
    return f"\033[{code}m{text}\033[0m"

def print_info(msg):
    print(color(f"[INFO] {msg}", "36"))

def print_success(msg):
    print(color(f"[OK] {msg}", "32"))

def print_error(msg):
    print(color(f"[ERROR] {msg}", "31"))


# =============================
# 🧹 清理构建目录
# =============================
def clean_build():
    if CLEAN_BUILD:
        for folder in ("build", "dist"):
            if os.path.exists(folder):
                shutil.rmtree(folder)
                print_info(f"Removed old folder: {folder}")


# =============================
# ⚙️ 组装命令
# =============================
def build_command():
    system = platform.system().lower()
    sep = ";" if system == "windows" else ":"

    cmd = [
        "pyinstaller",
        "--noconfirm",
        f"--name={APP_NAME}",
        f"--log-level={LOG_LEVEL}"
    ]

    if WINDOWED:
        cmd.append("--windowed")
    if ONE_FILE:
        cmd.append("--onefile")
    if ICON_PATH and os.path.exists(ICON_PATH):
        cmd.append(f"--icon={ICON_PATH}")

    for src, dst in EXTRA_DATA:
        src = src.replace("\\", "/")
        cmd.append(f"--add-data={src}{sep}{dst}")

    cmd.append(ENTRY_FILE)
    return cmd


# =============================
# 🚀 主执行逻辑
# =============================
def main():
    print_info("Starting PyQt6 Build Process...")
    print_info(f"Detected OS: {platform.system()}")
    print_info(f"Python: {sys.version.split()[0]}")

    clean_build()

    cmd = build_command()
    print_info("Executing PyInstaller command:")
    print(" ".join(cmd))

    try:
        subprocess.run(cmd, check=True)
        output_file = (
            f"dist/{APP_NAME}.exe" if platform.system() == "Windows"
            else f"dist/{APP_NAME}"
        )
        if os.path.exists(output_file):
            print_success(f"Build completed successfully! ✅")
            print_success(f"Output: {output_file}")
        else:
            print_error("Build finished, but output file not found.")
    except subprocess.CalledProcessError as e:
        print_error(f"Build failed with error code {e.returncode}.")
    except Exception as e:
        print_error(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()
