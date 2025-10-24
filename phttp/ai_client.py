from typing import Dict, Type

from phttp.base.base import BaseAIClient
from phttp.base.image_to_image import ImageToImageClient
from phttp.base.text_to_image import TextToImageClient
from phttp.base.video_to_image import VideoToImageClient
from ptypes.data_type import DataType
from ptypes.model_info import ModelInfo

class AIClient:

    _model_info: ModelInfo = None
    _client_map: Dict[str, Type[BaseAIClient]] = {
        f"{DataType.TEXT.value}_{DataType.IMAGE.value}": TextToImageClient,
        f"{DataType.IMAGE.value}_{DataType.IMAGE.value}": ImageToImageClient,
        f"{DataType.VIDEO.value}_{DataType.IMAGE.value}": VideoToImageClient
    }

    def __init__(self):
        pass

    def set_current_model(self, model_info: ModelInfo):
        """设置当前模型"""
        print(f"set_current_model: {self}")
        self._model_info = model_info

    def client(self) -> BaseAIClient:
        """根据配置动态构造 AI Client"""
        print(f"client: {self}")
        if not self._model_info:
            raise ValueError(f"No Model has selected!")
        key = self._model_info['input_type'].value + '_' + self._model_info['output_type'].value
        client_class = self._client_map.get(key)
        if not client_class:
            raise ValueError(f"Not found the client which type is {key}")
        return client_class(self._model_info['remote_api'])