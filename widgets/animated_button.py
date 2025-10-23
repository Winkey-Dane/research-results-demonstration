"""
带动画过渡效果的按钮组件
"""
from PyQt6.QtWidgets import QPushButton
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtProperty
from PyQt6.QtGui import QColor


class AnimatedButton(QPushButton):
    """带颜色过渡动画的按钮"""
    
    def __init__(self, text, border_color, hover_bg_color, parent=None):
        super().__init__(text, parent)
        
        self.border_color = QColor(border_color)
        self.hover_bg_color = QColor(hover_bg_color)
        self.text_color = QColor(border_color)
        self.hover_text_color = QColor("#000000")
        
        self._bg_color = QColor(0, 0, 0, 0)  # 透明
        self._current_text_color = self.text_color
        
        self.bg_animation = None
        
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumWidth(62)
        self.setFixedHeight(36)
        
        self.update_style()
    
    def get_bg_color(self):
        return self._bg_color
    
    def set_bg_color(self, color):
        self._bg_color = color
        self.update_style()
    
    bg_color = pyqtProperty(QColor, get_bg_color, set_bg_color)
    
    def update_style(self):
        """更新样式"""
        bg_rgba = f"rgba({self._bg_color.red()}, {self._bg_color.green()}, {self._bg_color.blue()}, {self._bg_color.alpha()})"
        border_rgba = f"rgba({self.border_color.red()}, {self.border_color.green()}, {self.border_color.blue()}, 255)"
        
        # 根据背景透明度判断文字颜色
        if self._bg_color.alpha() > 128:
            text_color = self.hover_text_color
        else:
            text_color = self.text_color
        
        text_rgba = f"rgba({text_color.red()}, {text_color.green()}, {text_color.blue()}, 255)"
        
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg_rgba};
                border: 1px solid {border_rgba};
                padding: 8px 16px;
                font-size: 14px;
                color: {text_rgba};
            }}
        """)
    
    def enterEvent(self, event):
        """鼠标进入 - 开始动画"""
        if self.bg_animation:
            self.bg_animation.stop()
        
        self.bg_animation = QPropertyAnimation(self, b"bg_color")
        self.bg_animation.setDuration(400)  # 0.4s
        self.bg_animation.setStartValue(self._bg_color)
        
        # 目标颜色：完全不透明的悬停背景色
        target_color = QColor(self.hover_bg_color)
        target_color.setAlpha(255)
        self.bg_animation.setEndValue(target_color)
        
        self.bg_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.bg_animation.start()
        
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """鼠标离开 - 恢复透明"""
        if self.bg_animation:
            self.bg_animation.stop()
        
        self.bg_animation = QPropertyAnimation(self, b"bg_color")
        self.bg_animation.setDuration(400)  # 0.4s
        self.bg_animation.setStartValue(self._bg_color)
        
        # 目标颜色：透明
        target_color = QColor(0, 0, 0, 0)
        self.bg_animation.setEndValue(target_color)
        
        self.bg_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.bg_animation.start()
        
        super().leaveEvent(event)




