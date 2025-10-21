import aiohttp
from .base import BaseAIClient

class VideoToImageClient(BaseAIClient):
    async def run(self, video_path: str, **kwargs):
        async with aiohttp.ClientSession() as session:
            with open(video_path, "rb") as f:
                form = aiohttp.FormData()
                form.add_field("video", f, filename="input.mp4", content_type="video/mp4")
                async with session.post(self.base_url, data=form) as resp:
                    return await resp.json()
