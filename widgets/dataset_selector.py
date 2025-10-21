from PyQt6.QtWidgets import QWidget, QLabel, QComboBox, QHBoxLayout
from PyQt6.QtCore import pyqtSignal, Qt


class DatasetSelector(QWidget):
    """数据集切换下拉列表组件"""
    dataset_changed = pyqtSignal(str)  # 发出数据集类型信号: "SAR" 或 "Visible"
    
    def __init__(self, current_dataset="SAR", parent=None):
        super().__init__(parent)
        self.current_dataset = current_dataset
        self.init_ui()
    
    def init_ui(self):
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        # 标签
        label = QLabel("切换数据集：")
        label.setStyleSheet("""
            QLabel {
                font-size: 13px;
                font-weight: 500;
                color: #495057;
                background: transparent;
            }
        """)
        
        # 下拉列表
        self.combo = QComboBox()
        self.combo.addItems(["SAR数据集", "Visible数据集"])
        self.combo.setCurrentIndex(0 if self.current_dataset == "SAR" else 1)
        self.combo.setMinimumWidth(150)
        self.combo.setStyleSheet("""
            QComboBox {
                padding: 5px 10px;
                border: 1px solid #ced4da;
                border-radius: 4px;
                background: white;
                font-size: 12px;
            }
            QComboBox:hover {
                border-color: #80bdff;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 6px solid #495057;
                margin-right: 5px;
            }
            QComboBox QAbstractItemView {
                border: 1px solid #ced4da;
                background: white;
                selection-background-color: #e9ecef;
                selection-color: #212529;
            }
        """)
        
        # 绑定选择事件
        self.combo.currentIndexChanged.connect(self.on_selection_changed)
        
        layout.addWidget(label)
        layout.addWidget(self.combo)
        layout.addStretch()
        
        self.setLayout(layout)
    
    def on_selection_changed(self, index):
        """选择变化时发出信号"""
        new_dataset = "SAR" if index == 0 else "Visible"
        if new_dataset != self.current_dataset:
            self.current_dataset = new_dataset
            self.dataset_changed.emit(new_dataset)
    
    def set_current_dataset(self, dataset_type):
        """设置当前数据集"""
        self.current_dataset = dataset_type
        self.combo.setCurrentIndex(0 if dataset_type == "SAR" else 1)



