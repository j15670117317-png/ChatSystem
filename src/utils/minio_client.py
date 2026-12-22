import asyncio
import io
from datetime import timedelta

from minio import Minio

from config.config import settings

_client = Minio(
    settings.minio_endpoint,
    access_key=settings.minio_access_key,
    secret_key=settings.minio_secret_key,
    secure=settings.minio_secure,
)

_EXT = {'image/jpeg': 'jpg', 'image/png': 'png', 'image/webp': 'webp'}


async def upload_image(data: bytes, sender_id: str, message_id: str, mime: str) -> str:
    key = f'chat/{sender_id}/{message_id}.{_EXT.get(mime, "jpg")}'

    def _put() -> str:
        if not _client.bucket_exists(settings.minio_bucket_name):
            _client.make_bucket(settings.minio_bucket_name)
        _client.put_object(
            settings.minio_bucket_name, key, io.BytesIO(data),
            length=len(data), content_type=mime,
        )
        return key

    return await asyncio.to_thread(_put)  # minio SDK 是同步的，别阻塞事件循环
