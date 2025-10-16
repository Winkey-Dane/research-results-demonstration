# animation.py
from PyQt6.QtCore import QPropertyAnimation, QRect
from PyQt6.QtWidgets import QStackedWidget, QWidget

def slide_switch(stack: QStackedWidget, new_index: int, direction="left", duration=300):
    current_widget: QWidget = stack.currentWidget()
    next_widget: QWidget = stack.widget(new_index)

    if current_widget is next_widget:
        return

    # 🔥 实时获取宽高，避免 0 的问题
    stack_width = stack.width()
    stack_height = stack.height()

    if stack_width == 0:  # 未 show() 即调用，先强制刷新
        stack.show()
        stack_width = stack.width()
        stack_height = stack.height()

    if direction == "left":
        start_next = QRect(stack_width, 0, stack_width, stack_height)
        end_next   = QRect(0, 0, stack_width, stack_height)
        start_current = QRect(0, 0, stack_width, stack_height)
        end_current   = QRect(-stack_width, 0, stack_width, stack_height)
    else:
        start_next = QRect(-stack_width, 0, stack_width, stack_height)
        end_next   = QRect(0, 0, stack_width, stack_height)
        start_current = QRect(0, 0, stack_width, stack_height)
        end_current   = QRect(stack_width, 0, stack_width, stack_height)

    next_widget.setGeometry(start_next)
    next_widget.show()

    anim_current = QPropertyAnimation(current_widget, b"geometry")
    anim_current.setDuration(duration)
    anim_current.setStartValue(start_current)
    anim_current.setEndValue(end_current)

    anim_next = QPropertyAnimation(next_widget, b"geometry")
    anim_next.setDuration(duration)
    anim_next.setStartValue(start_next)
    anim_next.setEndValue(end_next)

    def on_finish():
        stack.setCurrentIndex(new_index)

    anim_next.finished.connect(on_finish)

    # ✅ 防止垃圾回收：保存引用
    stack._anim_current = anim_current
    stack._anim_next = anim_next

    anim_current.start()
    anim_next.start()
