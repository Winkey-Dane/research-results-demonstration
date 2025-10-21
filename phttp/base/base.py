from abc import ABC, abstractmethod

class BaseAIClient(ABC):
    def __init__(self, base_url: str):
        self.base_url = base_url

    @abstractmethod
    async def run(self, *args, **kwargs):
        """所有子类必须实现该方法"""
        pass
