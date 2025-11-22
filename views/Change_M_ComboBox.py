from PyQt6.QtCore import QRectF, QPoint, Qt
from PyQt6.QtGui import QPainter, QAction
from qfluentwidgets import ComboBox, isDarkTheme, MenuAnimationType
from qfluentwidgets import FluentIcon as FIF
from qfluentwidgets.components.widgets.combo_box import ComboBoxBase


class Change_M_ComboBox(ComboBox):

    def __init__(self, parent):
        super(Change_M_ComboBox, self).__init__(parent)


    def _showComboMenu(self):
        # super()._showComboMenu()
        ComboBoxBase._showComboMenu(self)

        if self.dropMenu is None:
            return

        menu = self.dropMenu
        # determine the animation type by choosing the maximum height of view
        x = self.style().pixelMetric(self.style().PixelMetric.PM_ComboBoxFrameWidth)
        pd = self.mapToGlobal(QPoint(x, self.height()))
        hd = menu.view.heightForAnimation(pd, MenuAnimationType.DROP_DOWN)

        pu = self.mapToGlobal(QPoint(x, 0))
        hu = menu.view.heightForAnimation(pu, MenuAnimationType.PULL_UP)

        if hd >= hu:
            menu.view.adjustSize(pd, MenuAnimationType.DROP_DOWN)
            menu.exec(pd, aniType=MenuAnimationType.DROP_DOWN)
        else:
            menu.view.adjustSize(pu, MenuAnimationType.PULL_UP)
            menu.exec(pu, aniType=MenuAnimationType.PULL_UP)

    def paintEvent(self, e):
        painter = QPainter(self)
        painter.setRenderHints(QPainter.RenderHint.Antialiasing)
        if self.isHover:
            painter.setOpacity(0.8)
        elif self.isPressed:
            painter.setOpacity(0.7)

        rect = QRectF(8, self.height() / 2 -10 + self.arrowAni.y, 20, 20)
        if isDarkTheme():
            FIF.ARROW_DOWN.render(painter, rect)
        else:
            FIF.ARROW_DOWN.render(painter, rect, fill="#646464")