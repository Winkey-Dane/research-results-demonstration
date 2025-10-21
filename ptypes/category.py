from enum import Enum


class ModelCategory(Enum):
    """大模型类型"""
    IMAGE_RECOGNITION = "image_recognition" # 图像识别
    IMAGE_CLASSIFICATION = "image_classification" # 图像分类
    IMAGE_DETECTION = "image_detection" # 图像检测