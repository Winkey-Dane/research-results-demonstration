import aiohttp
from .base import BaseAIClient

class TextToImageClient(BaseAIClient):
    async def run(self, prompt: str, **kwargs):
        data = {"prompt": prompt, **kwargs}
        async with aiohttp.ClientSession() as session:
            async with session.post(self.base_url, json=data) as resp:
                return await resp.json()
