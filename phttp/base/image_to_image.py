import aiohttp
from .base import BaseAIClient

class ImageToImageClient(BaseAIClient):
    async def run(self, image_path: str, prompt: str, **kwargs):
        async with aiohttp.ClientSession() as session:
            with open(image_path, "rb") as f:
                form = aiohttp.FormData()
                form.add_field("image", f, filename="input.png", content_type="image/png")
                form.add_field("prompt", prompt)
                async with session.post(self.base_url, data=form) as resp:
                    return await resp.json()

