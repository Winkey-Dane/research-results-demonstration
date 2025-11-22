import json
import asyncio
import threading
from typing import Dict, Type

import aiohttp
from PyQt6.QtGui import QPixmap

from phttp.ai_client import AIClient
from phttp.base.base import BaseAIClient
from phttp.base.image_to_image import ImageToImageClient
from phttp.base.text_to_image import TextToImageClient
from phttp.base.video_to_image import VideoToImageClient
from ptypes.data_type import DataType
from ptypes.dataset_info import DatasetInfo
from ptypes.model_info import ModelInfo
from utils.enum_decoder import json_model_info_loads, json_dataset_info_loads


class DataHub:
    _instance = None
    _instance_lock = threading.Lock()

    _model_info_list: list[ModelInfo] = []

    _ai_client: AIClient = None

    _dataset_info_list: list[DatasetInfo] = []

    _remote_api: str = "http://10.4.163.113:5000"


    def __new__(cls):
        """
        使用 __new__ 实现线程安全的单例模式

        Returns:
            DataHub: 单例实例
        """
        if cls._instance is None:
            with cls._instance_lock:
                # 双重检查锁定
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    # 初始化标记，用于 __init__ 控制
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._ai_client = AIClient()

    def set_current_model(self, model_id: int) -> bool:
        """设置当前模型"""
        for model_info in self._model_info_list:
            if model_info['id'] == model_id:
                self._ai_client.set_current_model(model_info)
                return True
        return  False

    def ai_client(self) -> BaseAIClient:
        """获取当前模型客户端"""
        return self._ai_client.client()

    async def get_pixmap(self, url: str) -> QPixmap:
        """获取图片"""
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                data = await resp.read()
                pixmap = QPixmap()
                pixmap.loadFromData(data)
                return pixmap

    async def get_model_info_list(self) -> list[ModelInfo]:
        """获取模型列表"""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{self._remote_api}/api/models") as resp:
                res = await resp.json(loads=json_model_info_loads)
                if resp.status == 200:
                    self._model_info_list = res['data']
        return self._model_info_list

    def get_model_info(self, model_id: int) -> ModelInfo | None:
        """获取模型信息"""
        for model_info in self._model_info_list:
            if model_info['id'] == model_id:
                return model_info
        return None

    async def get_dataset_info_list(self) -> list[DatasetInfo]:
        """获取数据集列表"""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{self._remote_api}/datasets") as resp:
                res = await resp.json(loads=json_dataset_info_loads)
                if res['code'] == 200:
                    self._dataset_info_list = res['data']
        return self._dataset_info_list

