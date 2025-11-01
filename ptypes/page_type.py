from enum import Enum


class PageType(Enum):
    """页面类别"""
    HOME_PAGE = "home_page"
    MODEL_PREVIEW = "model_preview"
    DATASET_PREVIEW = "dataset_preview"
    IMAGE_PROCESS = "image_process"  # 图片处理页面