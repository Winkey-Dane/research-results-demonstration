from PyQt6.QtWidgets import (QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, 
                            QFrame)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from core.signal_bus import SignalBus
from widgets.custom_widgets import ModelSelector, ImageButton


class ModelDemoView(QWidget):
    """模型演示视图 - 展示模型选择器"""
    def __init__(self, router):
        super().__init__()
        self.router = router
        self.init_ui()

    def init_ui(self):
        self.setObjectName("page-model-demo")
        self.setStyleSheet("""
            QWidget#page-model-demo {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f7fafc, stop:1 #ffffff);
            }
        """)
        
        # 主布局
        main_layout = QVBoxLayout()
        main_layout.setSpacing(25)
        main_layout.setContentsMargins(40, 40, 40, 40)
        
        # 标题区域
        title = QLabel("⚡ 模型演示")
        title.setStyleSheet("""
            font-size: 28px;
            font-weight: 700;
            color: #1a202c;
            background: transparent;
        """)
        
        main_layout.addWidget(title)
        
        # 内容区域
        content_layout = QHBoxLayout()
        
        # 左侧：模型选择器
        self.model_selector = ModelSelector()
        self.model_selector.setFixedWidth(280)
        self.model_selector.setMinimumHeight(400)
        
        # 添加一些示例模型
        self.model_selector.add_model("GPT-4", "最强大的语言模型，适合复杂任务")
        self.model_selector.add_model("GPT-3.5 Turbo", "快速响应，性价比高")
        self.model_selector.add_model("Claude 3", "擅长长文本处理和分析")
        self.model_selector.add_model("DALL-E 3", "AI图像生成模型")
        self.model_selector.add_model("Stable Diffusion", "开源图像生成模型")
        self.model_selector.add_model("LLaMA 2", "Meta开源大语言模型")
        self.model_selector.add_model("Mistral 7B", "高效的小型模型")
        
        # 监听模型改变事件
        self.model_selector.model_changed.connect(self.on_model_changed)
        
        content_layout.addWidget(self.model_selector)
        
        # 右侧：模型信息显示区域
        info_area = QFrame()
        info_area.setStyleSheet("""
            QFrame {
                background: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 12px;
            }
        """)
        
        info_layout = QVBoxLayout()
        info_layout.setContentsMargins(30, 30, 30, 30)
        
        self.current_model_label = QLabel("当前选中模型")
        self.current_model_label.setFont(QFont("文鼎晶栩中黑", 14, QFont.Weight.Bold))
        self.current_model_label.setStyleSheet("color: #2c3e50; background: transparent;")
        
        self.model_name_label = QLabel("GPT-4")
        self.model_name_label.setFont(QFont("文鼎晶栩中黑", 20, QFont.Weight.Bold))
        self.model_name_label.setStyleSheet("color: #3498db; background: transparent;")
        
        self.model_desc_label = QLabel("这里显示模型的详细信息和使用说明...")
        self.model_desc_label.setWordWrap(True)
        self.model_desc_label.setFont(QFont("Arial", 11))
        self.model_desc_label.setStyleSheet("color: #7f8c8d; background: transparent;")
        
        info_layout.addWidget(self.current_model_label)
        info_layout.addSpacing(10)
        info_layout.addWidget(self.model_name_label)
        info_layout.addSpacing(20)
        info_layout.addWidget(self.model_desc_label)
        info_layout.addStretch()
        
        info_area.setLayout(info_layout)
        content_layout.addWidget(info_area, 1)
        
        main_layout.addLayout(content_layout)
        
        self.setLayout(main_layout)
    
    def on_model_changed(self, model_name):
        """模型改变时的回调"""
        self.model_name_label.setText(model_name)
        
        # 根据不同模型显示不同信息
        descriptions = {
            "GPT-4": "GPT-4是OpenAI最先进的语言模型，具有更强的推理能力和更广泛的知识储备。适合处理复杂的任务、创意写作和深度分析。",
            "GPT-3.5 Turbo": "GPT-3.5 Turbo是一个经过优化的模型，响应速度快，成本低。适合日常对话、文本生成和简单的问答任务。",
            "Claude 3": "Claude 3由Anthropic开发，特别擅长处理长文本内容，具有出色的分析能力和安全性。适合文档分析、总结和深度对话。",
            "DALL-E 3": "DALL-E 3是OpenAI的图像生成模型，可以根据文字描述创建高质量的图像。适合艺术创作、设计辅助和视觉内容生成。",
            "Stable Diffusion": "Stable Diffusion是开源的图像生成模型，可本地部署。适合需要定制化图像生成的场景。",
            "LLaMA 2": "LLaMA 2是Meta开源的大语言模型，可以本地部署。适合研究用途和需要隐私保护的应用。",
            "Mistral 7B": "Mistral 7B是一个高效的小型模型，在保持良好性能的同时大大降低了计算资源需求。适合资源受限的环境。"
        }
        
        self.model_desc_label.setText(descriptions.get(model_name, "模型信息加载中..."))

