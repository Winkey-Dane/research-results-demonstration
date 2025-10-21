from PyQt6.QtWidgets import QPushButton, QFrame, QLabel, QWidget, QVBoxLayout, QHBoxLayout, QScrollArea
from PyQt6.QtCore import pyqtProperty, Qt, pyqtSignal, QPointF, QRect
from PyQt6.QtGui import QPixmap, QPainter, QColor, QFont, QCursor, QPen, QPainterPath, QLinearGradient
import os


class FlatButton(QPushButton):
    def __init__(self, text=""):
        super().__init__(text)
        self.setCursor(self.cursor())
        self.setObjectName("flat-btn")


class ImageButton(QPushButton):
    """使用图片背景的自定义按钮 - 支持9-slice缩放"""
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.normal_image = None
        self.clicked_image = None
        self.is_pressed = False
        
        # 9-slice参数：定义四个角和边缘不拉伸的区域（像素）
        # 根据按钮图片的圆角和边框设计调整这些值
        self.slice_left = 10       # 左边缘宽度（圆角大小）
        self.slice_right = 10      # 右边缘宽度（圆角大小）
        self.slice_top = 10        # 上边缘高度
        self.slice_bottom = 10     # 下边缘高度
        
        # 加载按钮图片
        self.load_button_images()
        
        # 设置按钮的最小和默认尺寸
        if self.normal_image:
            # 最小宽度确保至少能显示左右边缘
            min_width = self.slice_left + self.slice_right + 40  # 中间至少留40像素
            self.setMinimumWidth(max(140, min_width))
            
            # 最小高度确保至少能显示上下边缘（增加高度以容纳倒影）
            min_height = self.slice_top + self.slice_bottom + 15
            self.setMinimumHeight(max(50, min_height))  # 从35增加到50以容纳倒影
        
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # 设置字体 - 使用文鼎晶栩中黑
        font = QFont()
        font.setFamily("文鼎晶栩中黑")  # 设置字体家族
        font.setPointSize(16)  # 增大字号到16
        font.setBold(True)
        self.setFont(font)
        
    def load_button_images(self):
        """加载按钮图片"""
        base_path = os.path.abspath(".")
        normal_path = os.path.join(base_path, "web/static/images/Button_Unclicked.png")
        clicked_path = os.path.join(base_path, "web/static/images/Button_Onclicked.png")
        
        if os.path.exists(normal_path):
            self.normal_image = QPixmap(normal_path)
        if os.path.exists(clicked_path):
            self.clicked_image = QPixmap(clicked_path)
            
        # 如果图片加载成功，更新样式
        if self.normal_image and self.clicked_image:
            self.update_style()
    
    def update_style(self):
        """更新按钮样式"""
        # 使用CSS样式来设置按钮
        self.setStyleSheet("""
            ImageButton {
                color: white;
                border: none;
                background: transparent;
                text-align: center;
                padding: 15px 30px;
            }
        """)
    
    def paintEvent(self, event):
        """自定义绘制事件 - 使用9-slice缩放"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        
        # 选择要绘制的背景图片
        if self.is_pressed and self.clicked_image:
            bg_image = self.clicked_image
        elif self.normal_image:
            bg_image = self.normal_image
        else:
            # 如果没有图片，使用默认绘制
            super().paintEvent(event)
            return
        
        # 实现9-slice缩放
        self.draw_9slice(painter, bg_image)
        
        # 绘制带描边和阴影效果的文字
        self.draw_styled_text(painter, self.text())
    
    def draw_9slice(self, painter, image):
        """
        绘制9-slice（九宫格）图片
        将图片分为9个部分：
        +-------+-------------+-------+
        |  TL   |     Top     |  TR   |  (Top-Left, Top, Top-Right)
        +-------+-------------+-------+
        | Left  |   Center    | Right |  (左边、中心、右边)
        +-------+-------------+-------+
        |  BL   |   Bottom    |  BR   |  (Bottom-Left, Bottom, Bottom-Right)
        +-------+-------------+-------+
        
        四个角和四条边保持原始尺寸，只有中心区域会被拉伸
        """
        if not image:
            return
        
        img_width = image.width()
        img_height = image.height()
        btn_width = self.width()
        btn_height = self.height()
        
        # 获取切片参数
        left = self.slice_left
        right = self.slice_right
        top = self.slice_top
        bottom = self.slice_bottom
        
        # 验证切片参数的有效性
        if left + right >= img_width:
            left = img_width // 3
            right = img_width // 3
        if top + bottom >= img_height:
            top = img_height // 3
            bottom = img_height // 3
        
        # 如果按钮尺寸小于等于图片尺寸，直接绘制
        if btn_width <= img_width and btn_height <= img_height:
            painter.drawPixmap(0, 0, image)
            return
        
        # 计算中间可拉伸区域的尺寸
        middle_src_width = img_width - left - right
        middle_src_height = img_height - top - bottom
        middle_dst_width = btn_width - left - right
        middle_dst_height = btn_height - top - bottom
        
        # === 绘制四个角（永不拉伸）===
        
        # 1. 左上角 (Top-Left)
        tl_corner = image.copy(0, 0, left, top)
        painter.drawPixmap(0, 0, tl_corner)
        
        # 2. 右上角 (Top-Right)
        tr_corner = image.copy(img_width - right, 0, right, top)
        painter.drawPixmap(btn_width - right, 0, tr_corner)
        
        # 3. 左下角 (Bottom-Left)
        bl_corner = image.copy(0, img_height - bottom, left, bottom)
        painter.drawPixmap(0, btn_height - bottom, bl_corner)
        
        # 4. 右下角 (Bottom-Right)
        br_corner = image.copy(img_width - right, img_height - bottom, right, bottom)
        painter.drawPixmap(btn_width - right, btn_height - bottom, br_corner)
        
        # === 绘制四条边（单向拉伸）===
        
        # 5. 顶边 (Top) - 水平拉伸
        if middle_dst_width > 0 and middle_src_width > 0:
            top_edge = image.copy(left, 0, middle_src_width, top)
            scaled_top = top_edge.scaled(
                middle_dst_width, top,
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            painter.drawPixmap(left, 0, scaled_top)
        
        # 6. 底边 (Bottom) - 水平拉伸
        if middle_dst_width > 0 and middle_src_width > 0:
            bottom_edge = image.copy(left, img_height - bottom, middle_src_width, bottom)
            scaled_bottom = bottom_edge.scaled(
                middle_dst_width, bottom,
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            painter.drawPixmap(left, btn_height - bottom, scaled_bottom)
        
        # 7. 左边 (Left) - 垂直拉伸
        if middle_dst_height > 0 and middle_src_height > 0:
            left_edge = image.copy(0, top, left, middle_src_height)
            scaled_left = left_edge.scaled(
                left, middle_dst_height,
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            painter.drawPixmap(0, top, scaled_left)
        
        # 8. 右边 (Right) - 垂直拉伸
        if middle_dst_height > 0 and middle_src_height > 0:
            right_edge = image.copy(img_width - right, top, right, middle_src_height)
            scaled_right = right_edge.scaled(
                right, middle_dst_height,
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            painter.drawPixmap(btn_width - right, top, scaled_right)
        
        # === 绘制中心区域（双向拉伸）===
        
        # 9. 中心 (Center) - 双向拉伸
        if middle_dst_width > 0 and middle_dst_height > 0 and middle_src_width > 0 and middle_src_height > 0:
            center = image.copy(left, top, middle_src_width, middle_src_height)
            scaled_center = center.scaled(
                middle_dst_width, middle_dst_height,
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            painter.drawPixmap(left, top, scaled_center)
    
    def draw_styled_text(self, painter, text):
        """
        绘制带描边和阴影效果的文字
        效果：深色阴影 + 黑色描边 + 上中下渐变填充
        根据按钮状态改变文字颜色
        """
        if not text:
            return
        
        # 确保使用文鼎晶栩中黑字体
        font = QFont()
        font.setFamily("文鼎晶栩中黑")
        font.setPointSize(16)
        font.setBold(True)
        
        # 创建文字路径
        path = QPainterPath()
        
        # 获取文字的居中位置
        painter.setFont(font)
        fm = painter.fontMetrics()
        text_width = fm.horizontalAdvance(text)
        text_height = fm.height()
        x = (self.width() - text_width) / 2
        y = (self.height() + text_height) / 2 - fm.descent()
        
        # 添加文字到路径
        path.addText(x, y, font, text)
        
        # 获取文字边界以设置渐变
        bounds = path.boundingRect()
        
        # 保存painter状态
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # === 1. 绘制倒影 ===
        painter.save()
        # 移动到倒影位置（文字下方，留一点间隙）
        reflection_offset = bounds.height() + 2
        painter.translate(0, reflection_offset)
        
        # 垂直翻转
        painter.scale(1, -1)
        
        # 创建倒影渐变（从上到下逐渐透明）
        reflection_gradient = QLinearGradient(
            QPointF(bounds.center().x(), bounds.top()),
            QPointF(bounds.center().x(), bounds.bottom())
        )
        
        # 倒影渐变：从半透明到完全透明
        if self.is_pressed:
            # 点击状态的倒影颜色（深色）
            reflection_gradient.setColorAt(0.0, QColor(28, 35, 40, 60))    # 上部
            reflection_gradient.setColorAt(0.5, QColor(40, 50, 60, 30))    # 中部
            reflection_gradient.setColorAt(1.0, QColor(50, 62, 76, 0))     # 下部：完全透明
        else:
            # 未点击状态的倒影颜色（浅色）
            reflection_gradient.setColorAt(0.0, QColor(200, 210, 215, 80))   # 上部
            reflection_gradient.setColorAt(0.5, QColor(180, 195, 200, 40))   # 中部
            reflection_gradient.setColorAt(1.0, QColor(160, 180, 190, 0))    # 下部：完全透明
        
        # 绘制倒影路径
        painter.fillPath(path, reflection_gradient)
        
        painter.restore()
        
        # === 2. 绘制主文字 - 黑色描边 ===
        pen = QPen(QColor(0, 0, 0), 1)  # 黑色描边，1像素宽
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)
        
        # === 3. 绘制主文字 - 创建垂直渐变（上下）===
        gradient = QLinearGradient(QPointF(bounds.center().x(), bounds.top()),
                                   QPointF(bounds.center().x(), bounds.bottom()))
        
        if self.is_pressed:
            # 点击状态：深色渐变（上#1C2328 下#323E4C）
            gradient.setColorAt(0.0, QColor(0x1C, 0x23, 0x28))  # 上部：#1C2328
            gradient.setColorAt(1.0, QColor(0x32, 0x3E, 0x4C))  # 下部：#323E4C
        else:
            # 未点击状态：浅色渐变
            gradient.setColorAt(0.0, QColor(255, 235, 238))     # 上部：浅灰白色
            gradient.setColorAt(0.5, QColor(0xCA, 0xD6, 0xD8))  # 中部：#CAD6D8
            gradient.setColorAt(1.0, QColor(180, 195, 200))     # 下部：较深的灰蓝色
        
        # 填充渐变
        painter.fillPath(path, gradient)
        
        # 恢复painter状态
        painter.restore()
    
    def mousePressEvent(self, event):
        """鼠标按下事件"""
        self.is_pressed = True
        self.update()
        super().mousePressEvent(event)
    
    def mouseReleaseEvent(self, event):
        """鼠标释放事件"""
        self.is_pressed = False
        self.update()
        super().mouseReleaseEvent(event)
    
    def enterEvent(self, event):
        """鼠标进入事件"""
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """鼠标离开事件"""
        self.is_pressed = False
        self.update()
        super().leaveEvent(event)


class ImageFrame(QFrame):
    """使用9-slice的图片背景框架组件"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.background_image = None
        
        # 9-slice参数：根据Image_Select_Frame.png的边框调整
        # 这个图片有明显的圆角边框
        self.slice_left = 12      # 左边缘宽度
        self.slice_right = 12     # 右边缘宽度
        self.slice_top = 12       # 上边缘高度
        self.slice_bottom = 12    # 下边缘高度
        
        # 加载背景图片
        self.load_background_image()
        
        # 设置基本样式
        self.setStyleSheet("background: transparent; border: none;")
    
    def load_background_image(self):
        """加载背景图片"""
        base_path = os.path.abspath(".")
        image_path = os.path.join(base_path, "web/static/images/Image_Select_Frame.png")
        
        if os.path.exists(image_path):
            self.background_image = QPixmap(image_path)
    
    def set_slice_margins(self, left, right, top, bottom):
        """设置9-slice的切片边距"""
        self.slice_left = left
        self.slice_right = right
        self.slice_top = top
        self.slice_bottom = bottom
        self.update()
    
    def paintEvent(self, event):
        """自定义绘制事件 - 使用9-slice缩放背景"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        
        # 如果有背景图片，使用9-slice绘制
        if self.background_image and not self.background_image.isNull():
            self.draw_9slice_background(painter, self.background_image)
        
        # 调用父类绘制其他内容
        super().paintEvent(event)
    
    def draw_9slice_background(self, painter, image):
        """
        绘制9-slice背景图片
        """
        if not image:
            return
        
        img_width = image.width()
        img_height = image.height()
        widget_width = self.width()
        widget_height = self.height()
        
        # 获取切片参数
        left = self.slice_left
        right = self.slice_right
        top = self.slice_top
        bottom = self.slice_bottom
        
        # 验证切片参数的有效性
        if left + right >= img_width:
            left = img_width // 3
            right = img_width // 3
        if top + bottom >= img_height:
            top = img_height // 3
            bottom = img_height // 3
        
        # 如果控件尺寸小于等于图片尺寸，直接绘制
        if widget_width <= img_width and widget_height <= img_height:
            painter.drawPixmap(0, 0, image)
            return
        
        # 计算中间可拉伸区域的尺寸
        middle_src_width = img_width - left - right
        middle_src_height = img_height - top - bottom
        middle_dst_width = widget_width - left - right
        middle_dst_height = widget_height - top - bottom
        
        # === 绘制四个角（永不拉伸）===
        
        # 1. 左上角
        if left > 0 and top > 0:
            tl_corner = image.copy(0, 0, left, top)
            painter.drawPixmap(0, 0, tl_corner)
        
        # 2. 右上角
        if right > 0 and top > 0:
            tr_corner = image.copy(img_width - right, 0, right, top)
            painter.drawPixmap(widget_width - right, 0, tr_corner)
        
        # 3. 左下角
        if left > 0 and bottom > 0:
            bl_corner = image.copy(0, img_height - bottom, left, bottom)
            painter.drawPixmap(0, widget_height - bottom, bl_corner)
        
        # 4. 右下角
        if right > 0 and bottom > 0:
            br_corner = image.copy(img_width - right, img_height - bottom, right, bottom)
            painter.drawPixmap(widget_width - right, widget_height - bottom, br_corner)
        
        # === 绘制四条边（单向拉伸）===
        
        # 5. 顶边 - 水平拉伸
        if middle_dst_width > 0 and middle_src_width > 0 and top > 0:
            top_edge = image.copy(left, 0, middle_src_width, top)
            scaled_top = top_edge.scaled(
                middle_dst_width, top,
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            painter.drawPixmap(left, 0, scaled_top)
        
        # 6. 底边 - 水平拉伸
        if middle_dst_width > 0 and middle_src_width > 0 and bottom > 0:
            bottom_edge = image.copy(left, img_height - bottom, middle_src_width, bottom)
            scaled_bottom = bottom_edge.scaled(
                middle_dst_width, bottom,
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            painter.drawPixmap(left, widget_height - bottom, scaled_bottom)
        
        # 7. 左边 - 垂直拉伸
        if middle_dst_height > 0 and middle_src_height > 0 and left > 0:
            left_edge = image.copy(0, top, left, middle_src_height)
            scaled_left = left_edge.scaled(
                left, middle_dst_height,
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            painter.drawPixmap(0, top, scaled_left)
        
        # 8. 右边 - 垂直拉伸
        if middle_dst_height > 0 and middle_src_height > 0 and right > 0:
            right_edge = image.copy(img_width - right, top, right, middle_src_height)
            scaled_right = right_edge.scaled(
                right, middle_dst_height,
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            painter.drawPixmap(widget_width - right, top, scaled_right)
        
        # === 绘制中心区域（双向拉伸）===
        
        # 9. 中心 - 双向拉伸
        if middle_dst_width > 0 and middle_dst_height > 0 and middle_src_width > 0 and middle_src_height > 0:
            center = image.copy(left, top, middle_src_width, middle_src_height)
            scaled_center = center.scaled(
                middle_dst_width, middle_dst_height,
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            painter.drawPixmap(left, top, scaled_center)


class GradientTextLabel(QLabel):
    """带渐变效果的文字标签"""
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setStyleSheet("background: transparent;")
    
    def paintEvent(self, event):
        """绘制带渐变的文字"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        text = self.text()
        if not text:
            return
        
        font = QFont("文鼎晶栩中黑", 16, QFont.Weight.Bold)
        painter.setFont(font)
        
        path = QPainterPath()
        fm = painter.fontMetrics()
        text_width = fm.horizontalAdvance(text)
        text_height = fm.height()
        
        # 根据对齐方式计算x位置
        if self.alignment() & Qt.AlignmentFlag.AlignCenter:
            x = (self.width() - text_width) / 2
        elif self.alignment() & Qt.AlignmentFlag.AlignRight:
            x = self.width() - text_width
        else:
            x = 0
        
        y = (self.height() + text_height) / 2 - fm.descent()
        
        path.addText(x, y, font, text)
        bounds = path.boundingRect()
        
        painter.save()
        
        # 黑色描边
        pen = QPen(QColor(0, 0, 0), 1)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)
        
        # 渐变填充 - 使用未点击状态的浅色渐变
        gradient = QLinearGradient(QPointF(bounds.center().x(), bounds.top()),
                                   QPointF(bounds.center().x(), bounds.bottom()))
        gradient.setColorAt(0.0, QColor(255, 235, 238))
        gradient.setColorAt(0.5, QColor(0xCA, 0xD6, 0xD8))
        gradient.setColorAt(1.0, QColor(180, 195, 200))
        
        painter.fillPath(path, gradient)
        painter.restore()


class FileIconButton(QLabel):
    """文件图标按钮 - 支持点击和未点击两种状态"""
    clicked = pyqtSignal()  # 点击信号
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.normal_icon = None
        self.clicked_icon = None
        self.is_pressed = False
        
        # 加载图标
        self.load_icons()
        
        # 设置固定大小（根据图标大小）
        if self.normal_icon:
            self.setFixedSize(self.normal_icon.width(), self.normal_icon.height())
        
        # 设置鼠标样式
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        
        # 初始显示未点击状态
        self.update_icon()
    
    def load_icons(self):
        """加载图标图片"""
        base_path = os.path.abspath(".")
        normal_path = os.path.join(base_path, "web/static/images/File_Icon_Unclicked.png")
        clicked_path = os.path.join(base_path, "web/static/images/File_Icon_Clicked.png")
        
        if os.path.exists(normal_path):
            self.normal_icon = QPixmap(normal_path)
        if os.path.exists(clicked_path):
            self.clicked_icon = QPixmap(clicked_path)
    
    def update_icon(self):
        """更新显示的图标"""
        if self.is_pressed and self.clicked_icon:
            self.setPixmap(self.clicked_icon)
        elif self.normal_icon:
            self.setPixmap(self.normal_icon)
    
    def mousePressEvent(self, event):
        """鼠标按下事件"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_pressed = True
            self.update_icon()
        super().mousePressEvent(event)
    
    def mouseReleaseEvent(self, event):
        """鼠标释放事件"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_pressed = False
            self.update_icon()
            # 如果鼠标在图标范围内释放，发出点击信号
            if self.rect().contains(event.pos()):
                self.clicked.emit()
        super().mouseReleaseEvent(event)
    
    def enterEvent(self, event):
        """鼠标进入事件 - 可以添加悬停效果"""
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """鼠标离开事件"""
        self.is_pressed = False
        self.update_icon()
        super().leaveEvent(event)


class ModelSelectorTriggerButton(QPushButton):
    """模型选择器触发按钮 - 使用大按钮图片"""
    def __init__(self, text="选择模型", parent=None):
        super().__init__(text, parent)
        self.normal_image = None
        self.clicked_image = None
        self.is_pressed = False
        
        # 加载按钮图片
        self.load_button_images()
        
        # 初始化UI
        self.init_ui()
    
    def load_button_images(self):
        """加载按钮图片"""
        base_path = os.path.abspath(".")
        normal_path = os.path.join(base_path, "web/static/images/Button_Large.png")
        clicked_path = os.path.join(base_path, "web/static/images/Button_Large_Onclicked.png")
        
        if os.path.exists(normal_path):
            self.normal_image = QPixmap(normal_path)
        if os.path.exists(clicked_path):
            self.clicked_image = QPixmap(clicked_path)
    
    def init_ui(self):
        """初始化UI"""
        # 按钮原始比例约为 3.32:1 (342x103)
        if self.normal_image and not self.normal_image.isNull():
            target_height = 50
            aspect_ratio = self.normal_image.width() / self.normal_image.height()
            target_width = int(target_height * aspect_ratio)
            self.setFixedSize(target_width, target_height)
        else:
            self.setFixedSize(166, 50)
        
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setStyleSheet("background: transparent; border: none;")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
    
    def mousePressEvent(self, event):
        """鼠标按下"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_pressed = True
            self.update()
        super().mousePressEvent(event)
    
    def mouseReleaseEvent(self, event):
        """鼠标释放"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_pressed = False
            self.update()
        super().mouseReleaseEvent(event)
    
    def paintEvent(self, event):
        """绘制按钮"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        
        # 选择背景图片
        bg_image = self.clicked_image if self.is_pressed else self.normal_image
        
        if bg_image and not bg_image.isNull():
            # 保持原图比例缩放
            scaled_image = bg_image.scaled(
                self.width(), 
                self.height(), 
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            x = (self.width() - scaled_image.width()) // 2
            y = (self.height() - scaled_image.height()) // 2
            painter.drawPixmap(x, y, scaled_image)
        
        # 绘制文字
        self.draw_styled_text(painter)
    
    def draw_styled_text(self, painter):
        """绘制带样式的文字"""
        text = self.text()
        if not text:
            return
        
        font = QFont("文鼎晶栩中黑", 16, QFont.Weight.Bold)
        painter.setFont(font)
        
        path = QPainterPath()
        fm = painter.fontMetrics()
        text_width = fm.horizontalAdvance(text)
        text_height = fm.height()
        x = (self.width() - text_width) / 2
        y = (self.height() + text_height) / 2 - fm.descent()
        
        path.addText(x, y, font, text)
        bounds = path.boundingRect()
        
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 黑色描边
        pen = QPen(QColor(0, 0, 0), 1)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)
        
        # 渐变填充
        gradient = QLinearGradient(QPointF(bounds.center().x(), bounds.top()),
                                   QPointF(bounds.center().x(), bounds.bottom()))
        
        if self.is_pressed:
            gradient.setColorAt(0.0, QColor(0x1C, 0x23, 0x28))
            gradient.setColorAt(1.0, QColor(0x32, 0x3E, 0x4C))
        else:
            gradient.setColorAt(0.0, QColor(255, 235, 238))
            gradient.setColorAt(0.5, QColor(0xCA, 0xD6, 0xD8))
            gradient.setColorAt(1.0, QColor(180, 195, 200))
        
        painter.fillPath(path, gradient)
        painter.restore()


class ModelSelectorPopup(QFrame):
    """模型选择器弹出菜单 - 使用9-slice的菜单背景"""
    model_changed = pyqtSignal(str)  # 模型改变信号
    
    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.Popup)
        self.menu_background = None
        self.models = []
        self.current_model = None
        self.model_items = []
        
        # 9-slice参数：根据Menu.png的设计调整
        self.slice_left = 15
        self.slice_right = 15
        self.slice_top = 15
        self.slice_bottom = 15
        
        # 加载菜单背景
        self.load_menu_background()
        
        # 初始化UI
        self.init_ui()
    
    def load_menu_background(self):
        """加载菜单背景图片"""
        base_path = os.path.abspath(".")
        image_path = os.path.join(base_path, "web/static/images/Menu.png")
        
        if os.path.exists(image_path):
            self.menu_background = QPixmap(image_path)
    
    def init_ui(self):
        """初始化UI"""
        # 设置更大的弹出菜单尺寸
        self.setMinimumWidth(280)
        self.setMinimumHeight(200)
        
        # 设置透明背景和无边框
        self.setStyleSheet("background: transparent; border: none;")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        
        # 主布局
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(25, 12, 25, 20)  # 减少顶部边距
        main_layout.setSpacing(8)
        
        # 创建带渐变效果的标题
        self.title_label = GradientTextLabel("选择模型")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setFixedHeight(20)  # 固定高度
        main_layout.addWidget(self.title_label)
        
        # 模型列表容器
        self.model_container = QWidget()
        self.model_container.setStyleSheet("background: transparent;")
        self.model_layout = QVBoxLayout()
        self.model_layout.setSpacing(8)  # 增加按钮间距
        self.model_layout.setContentsMargins(0, 8, 0, 5)
        self.model_container.setLayout(self.model_layout)
        
        # 滚动区域
        scroll = QScrollArea()
        scroll.setWidget(self.model_container)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                background: #e0e0e0;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #a0a0a0;
                border-radius: 4px;
            }
        """)
        main_layout.addWidget(scroll)
        
        self.setLayout(main_layout)
    
    def add_model(self, model_name, description=""):
        """添加模型选项"""
        item = ModelItem(model_name, description)
        item.clicked.connect(lambda: self.select_model(model_name))
        # 使用水平布局使按钮居中
        item_layout = QHBoxLayout()
        item_layout.addStretch()
        item_layout.addWidget(item)
        item_layout.addStretch()
        item_layout.setContentsMargins(0, 0, 0, 0)
        self.model_layout.addLayout(item_layout)
        self.model_items.append(item)
        self.models.append(model_name)
        
        # 如果是第一个模型，自动选中
        if len(self.models) == 1:
            self.select_model(model_name)
    
    def select_model(self, model_name):
        """选择模型"""
        if self.current_model == model_name:
            return
        
        self.current_model = model_name
        
        # 更新所有项的选中状态
        for item in self.model_items:
            item.set_selected(item.model_name == model_name)
        
        # 发出信号
        self.model_changed.emit(model_name)
    
    def get_current_model(self):
        """获取当前选中的模型"""
        return self.current_model
    
    def paintEvent(self, event):
        """绘制9-slice背景"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        
        if self.menu_background and not self.menu_background.isNull():
            self.draw_9slice_menu(painter, self.menu_background)
        
        super().paintEvent(event)
    
    def draw_9slice_menu(self, painter, image):
        """绘制9-slice菜单背景"""
        if not image:
            return
        
        img_width = image.width()
        img_height = image.height()
        widget_width = self.width()
        widget_height = self.height()
        
        left = self.slice_left
        right = self.slice_right
        top = self.slice_top
        bottom = self.slice_bottom
        
        # 验证切片参数
        if left + right >= img_width:
            left = img_width // 3
            right = img_width // 3
        if top + bottom >= img_height:
            top = img_height // 3
            bottom = img_height // 3
        
        # 计算中间区域尺寸
        middle_src_width = img_width - left - right
        middle_src_height = img_height - top - bottom
        middle_dst_width = widget_width - left - right
        middle_dst_height = widget_height - top - bottom
        
        # 四个角
        if left > 0 and top > 0:
            painter.drawPixmap(0, 0, image.copy(0, 0, left, top))
        if right > 0 and top > 0:
            painter.drawPixmap(widget_width - right, 0, image.copy(img_width - right, 0, right, top))
        if left > 0 and bottom > 0:
            painter.drawPixmap(0, widget_height - bottom, image.copy(0, img_height - bottom, left, bottom))
        if right > 0 and bottom > 0:
            painter.drawPixmap(widget_width - right, widget_height - bottom, 
                             image.copy(img_width - right, img_height - bottom, right, bottom))
        
        # 四条边
        if middle_dst_width > 0 and middle_src_width > 0 and top > 0:
            top_edge = image.copy(left, 0, middle_src_width, top).scaled(
                middle_dst_width, top, Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
            painter.drawPixmap(left, 0, top_edge)
        
        if middle_dst_width > 0 and middle_src_width > 0 and bottom > 0:
            bottom_edge = image.copy(left, img_height - bottom, middle_src_width, bottom).scaled(
                middle_dst_width, bottom, Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
            painter.drawPixmap(left, widget_height - bottom, bottom_edge)
        
        if middle_dst_height > 0 and middle_src_height > 0 and left > 0:
            left_edge = image.copy(0, top, left, middle_src_height).scaled(
                left, middle_dst_height, Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
            painter.drawPixmap(0, top, left_edge)
        
        if middle_dst_height > 0 and middle_src_height > 0 and right > 0:
            right_edge = image.copy(img_width - right, top, right, middle_src_height).scaled(
                right, middle_dst_height, Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
            painter.drawPixmap(widget_width - right, top, right_edge)
        
        # 中心区域
        if middle_dst_width > 0 and middle_dst_height > 0 and middle_src_width > 0 and middle_src_height > 0:
            center = image.copy(left, top, middle_src_width, middle_src_height).scaled(
                middle_dst_width, middle_dst_height, Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
            painter.drawPixmap(left, top, center)


class ModelItem(QFrame):
    """模型选项项 - 使用图片按钮背景"""
    clicked = pyqtSignal()
    
    def __init__(self, model_name, description="", parent=None):
        super().__init__(parent)
        self.model_name = model_name
        self.description = description
        self.is_selected = False
        self.is_hovered = False
        
        # 加载按钮背景图片
        self.normal_bg = None
        self.selected_bg = None
        self.load_button_backgrounds()
        
        self.init_ui()
    
    def load_button_backgrounds(self):
        """加载按钮背景图片"""
        base_path = os.path.abspath(".")
        normal_path = os.path.join(base_path, "web/static/images/Model_Selector_Button.png")
        selected_path = os.path.join(base_path, "web/static/images/Model_Selector_Button_Onclicked.png")
        
        if os.path.exists(normal_path):
            self.normal_bg = QPixmap(normal_path)
        if os.path.exists(selected_path):
            self.selected_bg = QPixmap(selected_path)
    
    def init_ui(self):
        """初始化UI"""
        # 按钮原始比例约为 3.27:1 (294x90)
        # 按照原图比例锁定尺寸
        if self.normal_bg and not self.normal_bg.isNull():
            # 根据目标高度计算宽度，保持原图比例
            target_height = 40
            aspect_ratio = self.normal_bg.width() / self.normal_bg.height()
            target_width = int(target_height * aspect_ratio)
            self.setFixedSize(target_width, target_height)
        else:
            # 如果图片加载失败，使用默认尺寸
            self.setFixedSize(131, 40)  # 40 * 3.27 ≈ 131
        
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setStyleSheet("background: transparent; border: none;")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
    
    def set_selected(self, selected):
        """设置选中状态"""
        self.is_selected = selected
        self.update()
    
    def paintEvent(self, event):
        """绘制按钮背景和文字"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        
        # 选择背景图片
        bg_image = self.selected_bg if self.is_selected else self.normal_bg
        
        if bg_image and not bg_image.isNull():
            # 保持原图比例缩放背景图片
            scaled_image = bg_image.scaled(
                self.width(), 
                self.height(), 
                Qt.AspectRatioMode.KeepAspectRatio,  # 保持宽高比
                Qt.TransformationMode.SmoothTransformation
            )
            # 居中绘制
            x = (self.width() - scaled_image.width()) // 2
            y = (self.height() - scaled_image.height()) // 2
            painter.drawPixmap(x, y, scaled_image)
        
        # 绘制带样式的文字
        self.draw_model_text(painter)
    
    def draw_model_text(self, painter):
        """绘制带渐变和倒影的文字"""
        text = self.model_name
        if not text:
            return
        
        font = QFont("文鼎晶栩中黑", 14, QFont.Weight.Bold)
        painter.setFont(font)
        
        path = QPainterPath()
        fm = painter.fontMetrics()
        text_width = fm.horizontalAdvance(text)
        text_height = fm.height()
        x = (self.width() - text_width) / 2
        y = (self.height() + text_height) / 2 - fm.descent()
        
        path.addText(x, y, font, text)
        bounds = path.boundingRect()
        
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 黑色描边
        pen = QPen(QColor(0, 0, 0), 1)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)
        
        # 渐变填充
        gradient = QLinearGradient(QPointF(bounds.center().x(), bounds.top()),
                                   QPointF(bounds.center().x(), bounds.bottom()))
        
        if self.is_selected:
            # 点击状态：深色渐变
            gradient.setColorAt(0.0, QColor(0x1C, 0x23, 0x28))
            gradient.setColorAt(1.0, QColor(0x32, 0x3E, 0x4C))
        else:
            # 未点击状态：浅色渐变
            gradient.setColorAt(0.0, QColor(255, 235, 238))
            gradient.setColorAt(0.5, QColor(0xCA, 0xD6, 0xD8))
            gradient.setColorAt(1.0, QColor(180, 195, 200))
        
        painter.fillPath(path, gradient)
        painter.restore()
    
    def mousePressEvent(self, event):
        """鼠标点击"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)
    
    def enterEvent(self, event):
        """鼠标进入"""
        self.is_hovered = True
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """鼠标离开"""
        self.is_hovered = False
        super().leaveEvent(event)


class ModelSelector(QWidget):
    """模型选择器组合组件 - 包含触发按钮和弹出菜单"""
    model_changed = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.popup = None
        self.trigger_button = None
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 创建触发按钮
        self.trigger_button = ModelSelectorTriggerButton("选择模型")
        self.trigger_button.clicked.connect(self.show_popup)
        layout.addWidget(self.trigger_button)
        
        self.setLayout(layout)
        
        # 创建弹出菜单
        self.popup = ModelSelectorPopup(self)
        self.popup.model_changed.connect(self.on_model_changed)
        self.popup.hide()
    
    def add_model(self, model_name, description=""):
        """添加模型选项"""
        if self.popup:
            self.popup.add_model(model_name, description)
    
    def show_popup(self):
        """显示弹出菜单"""
        if not self.popup:
            return
        
        # 计算弹出位置（按钮下方）
        button_pos = self.trigger_button.mapToGlobal(self.trigger_button.rect().bottomLeft())
        self.popup.move(button_pos)
        self.popup.show()
        self.popup.raise_()
        self.popup.activateWindow()
    
    def on_model_changed(self, model_name):
        """模型改变回调"""
        # 更新按钮文字
        self.trigger_button.setText(model_name)
        # 隐藏弹出菜单
        if self.popup:
            self.popup.hide()
        # 发出信号
        self.model_changed.emit(model_name)
    
    def get_current_model(self):
        """获取当前选中的模型"""
        if self.popup:
            return self.popup.get_current_model()
        return None


class LittleButton(QPushButton):
    """小按钮组件 - 使用 Little_Button 图片"""
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.normal_image = None
        self.clicked_image = None
        self.is_pressed = False
        
        # 加载按钮图片
        self.load_button_images()
        
        # 初始化UI
        self.init_ui()
    
    def load_button_images(self):
        """加载按钮图片"""
        base_path = os.path.abspath(".")
        normal_path = os.path.join(base_path, "web/static/images/Little_Button.png")
        clicked_path = os.path.join(base_path, "web/static/images/Little_Button_Onclicked.png")
        
        if os.path.exists(normal_path):
            self.normal_image = QPixmap(normal_path)
        if os.path.exists(clicked_path):
            self.clicked_image = QPixmap(clicked_path)
    
    def init_ui(self):
        """初始化UI"""
        if self.normal_image and not self.normal_image.isNull():
            target_height = 35
            aspect_ratio = self.normal_image.width() / self.normal_image.height()
            target_width = int(target_height * aspect_ratio)
            self.setFixedSize(target_width, target_height)
        else:
            self.setFixedSize(100, 35)
        
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setStyleSheet("background: transparent; border: none;")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
    
    def mousePressEvent(self, event):
        """鼠标按下"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_pressed = True
            self.update()
        super().mousePressEvent(event)
    
    def mouseReleaseEvent(self, event):
        """鼠标释放"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_pressed = False
            self.update()
        super().mouseReleaseEvent(event)
    
    def paintEvent(self, event):
        """绘制按钮"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        
        # 选择背景图片
        bg_image = self.clicked_image if self.is_pressed else self.normal_image
        
        if bg_image and not bg_image.isNull():
            # 保持原图比例缩放
            scaled_image = bg_image.scaled(
                self.width(), 
                self.height(), 
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            x = (self.width() - scaled_image.width()) // 2
            y = (self.height() - scaled_image.height()) // 2
            painter.drawPixmap(x, y, scaled_image)
        
        # 绘制文字
        self.draw_styled_text(painter)
    
    def draw_styled_text(self, painter):
        """绘制带样式的文字"""
        text = self.text()
        if not text:
            return
        
        font = QFont("文鼎晶栩中黑", 13, QFont.Weight.Bold)
        painter.setFont(font)
        
        path = QPainterPath()
        fm = painter.fontMetrics()
        text_width = fm.horizontalAdvance(text)
        text_height = fm.height()
        x = (self.width() - text_width) / 2
        y = (self.height() + text_height) / 2 - fm.descent()
        
        path.addText(x, y, font, text)
        bounds = path.boundingRect()
        
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 黑色描边
        pen = QPen(QColor(0, 0, 0), 1)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)
        
        # 渐变填充
        gradient = QLinearGradient(QPointF(bounds.center().x(), bounds.top()),
                                   QPointF(bounds.center().x(), bounds.bottom()))
        
        if self.is_pressed:
            gradient.setColorAt(0.0, QColor(0x1C, 0x23, 0x28))
            gradient.setColorAt(1.0, QColor(0x32, 0x3E, 0x4C))
        else:
            gradient.setColorAt(0.0, QColor(255, 235, 238))
            gradient.setColorAt(0.5, QColor(0xCA, 0xD6, 0xD8))
            gradient.setColorAt(1.0, QColor(180, 195, 200))
        
        painter.fillPath(path, gradient)
        painter.restore()


class StartButton(QPushButton):
    """运行/开始按钮 - 使用 Button_Start 图片"""
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.normal_image = None
        self.clicked_image = None
        self.is_pressed = False
        
        # 加载按钮图片
        self.load_button_images()
        
        # 初始化UI
        self.init_ui()
    
    def load_button_images(self):
        """加载按钮图片"""
        base_path = os.path.abspath(".")
        normal_path = os.path.join(base_path, "web/static/images/Button_Start.png")
        clicked_path = os.path.join(base_path, "web/static/images/Button_Start_Onclicked.png")
        
        if os.path.exists(normal_path):
            self.normal_image = QPixmap(normal_path)
        if os.path.exists(clicked_path):
            self.clicked_image = QPixmap(clicked_path)
    
    def init_ui(self):
        """初始化UI"""
        if self.normal_image and not self.normal_image.isNull():
            target_height = 45  # 增加高度使按钮更突出
            aspect_ratio = self.normal_image.width() / self.normal_image.height()
            target_width = int(target_height * aspect_ratio)
            self.setFixedSize(target_width, target_height)
        else:
            self.setFixedSize(65, 65)
        
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setStyleSheet("background: transparent; border: none;")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
    
    def mousePressEvent(self, event):
        """鼠标按下"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_pressed = True
            self.update()
        super().mousePressEvent(event)
    
    def mouseReleaseEvent(self, event):
        """鼠标释放"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_pressed = False
            self.update()
        super().mouseReleaseEvent(event)
    
    def paintEvent(self, event):
        """绘制按钮"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        
        # 选择背景图片
        bg_image = self.clicked_image if self.is_pressed else self.normal_image
        
        if bg_image and not bg_image.isNull():
            # 保持原图比例缩放
            scaled_image = bg_image.scaled(
                self.width(), 
                self.height(), 
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            x = (self.width() - scaled_image.width()) // 2
            y = (self.height() - scaled_image.height()) // 2
            painter.drawPixmap(x, y, scaled_image)
        
        # 绘制文字
        self.draw_styled_text(painter)
    
    def draw_styled_text(self, painter):
        """绘制带样式的文字"""
        text = self.text()
        if not text:
            return
        
        font = QFont("文鼎晶栩中黑", 16, QFont.Weight.Bold)
        painter.setFont(font)
        
        path = QPainterPath()
        fm = painter.fontMetrics()
        text_width = fm.horizontalAdvance(text)
        text_height = fm.height()
        x = (self.width() - text_width) / 2
        y = (self.height() + text_height) / 2 - fm.descent()
        
        path.addText(x, y, font, text)
        bounds = path.boundingRect()
        
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 黑色描边
        pen = QPen(QColor(0, 0, 0), 1)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)
        
        # 渐变填充
        gradient = QLinearGradient(QPointF(bounds.center().x(), bounds.top()),
                                   QPointF(bounds.center().x(), bounds.bottom()))
        
        if self.is_pressed:
            gradient.setColorAt(0.0, QColor(0x1C, 0x23, 0x28))
            gradient.setColorAt(1.0, QColor(0x32, 0x3E, 0x4C))
        else:
            gradient.setColorAt(0.0, QColor(255, 235, 238))
            gradient.setColorAt(0.5, QColor(0xCA, 0xD6, 0xD8))
            gradient.setColorAt(1.0, QColor(180, 195, 200))
        
        painter.fillPath(path, gradient)
        painter.restore()


class BackButton(QPushButton):
    """返回按钮 - 支持图层叠加（背景+文字）"""
    def __init__(self, parent=None):
        super().__init__(parent)
        # 背景图层
        self.bg_normal = None
        self.bg_clicked = None
        # 文字图层
        self.text_normal = None
        self.text_clicked = None
        
        self.is_pressed = False
        
        # 加载所有图层
        self.load_images()
        
        # 初始化UI
        self.init_ui()
    
    def load_images(self):
        """加载所有图层图片"""
        base_path = os.path.abspath(".")
        
        # 背景图层
        bg_normal_path = os.path.join(base_path, "web/static/images/back_unclicked.png")
        bg_clicked_path = os.path.join(base_path, "web/static/images/back_onclicked.png")
        
        # 文字图层
        text_normal_path = os.path.join(base_path, "web/static/images/back_text_unclicked.png")
        text_clicked_path = os.path.join(base_path, "web/static/images/back_text_onclicked.png")
        
        if os.path.exists(bg_normal_path):
            self.bg_normal = QPixmap(bg_normal_path)
        if os.path.exists(bg_clicked_path):
            self.bg_clicked = QPixmap(bg_clicked_path)
        if os.path.exists(text_normal_path):
            self.text_normal = QPixmap(text_normal_path)
        if os.path.exists(text_clicked_path):
            self.text_clicked = QPixmap(text_clicked_path)
    
    def init_ui(self):
        """初始化UI"""
        # 根据背景图片设置按钮大小
        if self.bg_normal and not self.bg_normal.isNull():
            target_height = 40
            aspect_ratio = self.bg_normal.width() / self.bg_normal.height()
            target_width = int(target_height * aspect_ratio)
            self.setFixedSize(target_width, target_height)
        else:
            self.setFixedSize(80, 40)
        
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setStyleSheet("background: transparent; border: none;")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
    
    def mousePressEvent(self, event):
        """鼠标按下"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_pressed = True
            self.update()
        super().mousePressEvent(event)
    
    def mouseReleaseEvent(self, event):
        """鼠标释放"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_pressed = False
            self.update()
        super().mouseReleaseEvent(event)
    
    def paintEvent(self, event):
        """绘制按钮 - 叠加图层"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        
        # 选择对应状态的图层
        bg_layer = self.bg_clicked if self.is_pressed else self.bg_normal
        text_layer = self.text_clicked if self.is_pressed else self.text_normal
        
        # 第一层：绘制背景
        if bg_layer and not bg_layer.isNull():
            scaled_bg = bg_layer.scaled(
                self.width(), 
                self.height(), 
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            x = (self.width() - scaled_bg.width()) // 2
            y = (self.height() - scaled_bg.height()) // 2
            painter.drawPixmap(x, y, scaled_bg)
        
        # 第二层：绘制文字（缩小至80%）
        if text_layer and not text_layer.isNull():
            # 将文字图层缩小到80%
            text_width = int(self.width() * 0.7)
            text_height = int(self.height() * 0.7)
            
            scaled_text = text_layer.scaled(
                text_width, 
                text_height, 
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            # 居中绘制
            x = (self.width() - scaled_text.width()) // 2 + 2
            y = (self.height() - scaled_text.height()) // 2
            painter.drawPixmap(x, y, scaled_text)


class CloseButton(QLabel):
    """关闭按钮 - 使用 Button_Close 图片"""
    clicked = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.close_icon = None
        self.is_hovered = False
        
        # 加载图标
        self.load_icon()
        
        # 初始化UI
        self.init_ui()
    
    def load_icon(self):
        """加载关闭图标"""
        base_path = os.path.abspath(".")
        icon_path = os.path.join(base_path, "web/static/images/Button_Close.png")
        
        if os.path.exists(icon_path):
            self.close_icon = QPixmap(icon_path)
    
    def init_ui(self):
        """初始化UI"""
        if self.close_icon and not self.close_icon.isNull():
            # 设置固定大小
            self.setFixedSize(30, 30)
            self.setScaledContents(False)
        else:
            self.setFixedSize(30, 30)
        
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setStyleSheet("background: transparent;")
        self.update_icon()
    
    def update_icon(self):
        """更新图标显示"""
        if self.close_icon and not self.close_icon.isNull():
            # 缩放图标以适应大小
            scaled = self.close_icon.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.setPixmap(scaled)
    
    def mousePressEvent(self, event):
        """鼠标点击"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)
    
    def enterEvent(self, event):
        """鼠标进入 - 添加悬停效果"""
        self.is_hovered = True
        self.setStyleSheet("background: rgba(255, 0, 0, 30); border-radius: 15px;")
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """鼠标离开"""
        self.is_hovered = False
        self.setStyleSheet("background: transparent;")
        super().leaveEvent(event)


class PlayButton(QPushButton):
    """播放/运行按钮 - 使用 Play 图片"""
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.normal_image = None
        self.clicked_image = None
        self.is_pressed = False
        
        # 加载按钮图片
        self.load_button_images()
        
        # 初始化UI
        self.init_ui()
    
    def load_button_images(self):
        """加载按钮图片"""
        base_path = os.path.abspath(".")
        normal_path = os.path.join(base_path, "web/static/images/Play.png")
        clicked_path = os.path.join(base_path, "web/static/images/Play_Onclicked.png")
        
        if os.path.exists(normal_path):
            self.normal_image = QPixmap(normal_path)
        if os.path.exists(clicked_path):
            self.clicked_image = QPixmap(clicked_path)
    
    def init_ui(self):
        """初始化UI"""
        if self.normal_image and not self.normal_image.isNull():
            # 根据图片大小设置按钮尺寸
            target_size = 80  # 播放按钮要足够大
            self.setFixedSize(target_size, target_size)
        else:
            self.setFixedSize(80, 80)
        
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setStyleSheet("background: transparent; border: none;")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
    
    def mousePressEvent(self, event):
        """鼠标按下"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_pressed = True
            self.update()
        super().mousePressEvent(event)
    
    def mouseReleaseEvent(self, event):
        """鼠标释放"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_pressed = False
            self.update()
        super().mouseReleaseEvent(event)
    
    def paintEvent(self, event):
        """绘制按钮"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        
        # 选择背景图片
        bg_image = self.clicked_image if self.is_pressed else self.normal_image
        
        if bg_image and not bg_image.isNull():
            # 保持原图比例缩放
            scaled_image = bg_image.scaled(
                self.width(), 
                self.height(), 
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            x = (self.width() - scaled_image.width()) // 2
            y = (self.height() - scaled_image.height()) // 2
            painter.drawPixmap(x, y, scaled_image)


class PictureFrameWidget(QFrame):
    """带 PictureFrame 背景的图片预览组件"""
    close_clicked = pyqtSignal()
    play_clicked = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.background_image = None
        self.current_pixmap = None
        self.load_background()
        self.init_ui()
    
    def load_background(self):
        """加载 PictureFrame 背景"""
        base_path = os.path.abspath(".")
        bg_path = os.path.join(base_path, "web/static/images/PictureFrame.png")
        
        if os.path.exists(bg_path):
            self.background_image = QPixmap(bg_path)
    
    def init_ui(self):
        """初始化UI"""
        self.setMinimumSize(500, 500)
        self.setStyleSheet("background: transparent; border: none;")
        
        # 使用绝对定位的布局
        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # 创建内容容器（用于叠加在背景上）
        content_widget = QWidget()
        content_widget.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(40, 40, 40, 60)  # 为PictureFrame留边距
        content_layout.setSpacing(10)
        
        # 顶部：关闭按钮（右对齐）
        top_layout = QHBoxLayout()
        top_layout.addStretch()
        
        self.close_btn = CloseButton()
        self.close_btn.clicked.connect(self.close_clicked.emit)
        self.close_btn.setVisible(False)  # 初始隐藏
        
        top_layout.addWidget(self.close_btn)
        
        # 中间：图片显示区域
        self.image_label = QLabel("暂无图片")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet("""
            QLabel {
                color: #adb5bd;
                font-size: 16px;
                font-weight: 500;
                background: transparent;
            }
        """)
        self.image_label.setMinimumSize(400, 350)
        
        # 图片信息标签
        self.info_label = QLabel("")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.info_label.setStyleSheet("font-size: 12px; color: #6c757d; background: transparent;")
        self.info_label.setVisible(False)
        
        # 组合布局
        content_layout.addLayout(top_layout)
        content_layout.addWidget(self.image_label, 1)
        content_layout.addWidget(self.info_label)
        
        content_widget.setLayout(content_layout)
        self.main_layout.addWidget(content_widget)
        self.setLayout(self.main_layout)
        
        # 运行按钮 - 使用绝对定位放在中央
        self.play_btn = PlayButton("", self)  # text参数为空字符串，parent为self
        self.play_btn.clicked.connect(self.play_clicked.emit)
        self.play_btn.setVisible(False)  # 初始隐藏
        # 位置会在 resizeEvent 中更新
    
    def set_image(self, pixmap, info_text=""):
        """设置图片"""
        if pixmap and not pixmap.isNull():
            self.current_pixmap = pixmap
            
            # 缩放图片以适应显示区域（保持比例）
            scaled = pixmap.scaled(
                400, 350,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            
            self.image_label.setPixmap(scaled)
            self.image_label.setStyleSheet("background: transparent;")
            
            # 显示控制按钮
            self.close_btn.setVisible(True)
            self.play_btn.setVisible(True)
            
            # 显示图片信息
            if info_text:
                self.info_label.setText(info_text)
                self.info_label.setVisible(True)
    
    def clear_image(self):
        """清空图片"""
        self.current_pixmap = None
        self.image_label.clear()
        self.image_label.setText("暂无图片")
        self.image_label.setStyleSheet("""
            QLabel {
                color: #adb5bd;
                font-size: 16px;
                font-weight: 500;
                background: transparent;
            }
        """)
        
        # 隐藏控制按钮
        self.close_btn.setVisible(False)
        self.play_btn.setVisible(False)
        self.info_label.setVisible(False)
    
    def resizeEvent(self, event):
        """窗口大小改变时更新按钮位置"""
        super().resizeEvent(event)
        # 将运行按钮放在组件中央
        if hasattr(self, 'play_btn'):
            x = (self.width() - self.play_btn.width()) // 2
            y = (self.height() - self.play_btn.height()) // 2
            self.play_btn.move(x, y)
    
    def paintEvent(self, event):
        """绘制背景"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        
        # 绘制 PictureFrame 背景
        if self.background_image and not self.background_image.isNull():
            # 缩放背景以适应组件大小
            scaled_bg = self.background_image.scaled(
                self.size(),
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            painter.drawPixmap(0, 0, scaled_bg)
        
        super().paintEvent(event)