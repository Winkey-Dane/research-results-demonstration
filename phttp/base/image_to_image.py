import aiohttp
from .base import BaseAIClient

class ImageToImageClient(BaseAIClient):
    async def run(self, image_path: str, prompt: str = "", **kwargs):
        async with aiohttp.ClientSession() as session:
            with open(image_path, "rb") as f:
                form = aiohttp.FormData()
                form.add_field("image", f)
                # form.add_field("prompt", prompt)
                async with session.post(self.base_url, data=form) as resp:
                    print(f"状态码：{resp.status}")
                    if resp.status != 200:
                        return []
                    data = await resp.json()
                    return data.get("output", [])