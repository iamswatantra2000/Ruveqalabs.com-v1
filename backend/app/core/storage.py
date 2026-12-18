"""Object storage for uploaded files (ADR-007): S3 in every environment, memory in tests.

Blocking boto3 calls run in a worker thread so the event loop keeps serving requests.
"""

from typing import Annotated, Protocol

import anyio
import boto3
from fastapi import Depends, Request

from app.core.config import Settings


class ObjectMissing(Exception):
    """Nothing is stored under that key."""


class ObjectStore(Protocol):
    async def put(self, key: str, data: bytes, content_type: str) -> None: ...
    async def get(self, key: str) -> bytes: ...  # raises ObjectMissing
    async def delete(self, key: str) -> None: ...


class S3Store:
    def __init__(self, settings: Settings) -> None:
        self._bucket = settings.s3_bucket
        self._client = boto3.client(
            "s3",
            endpoint_url=settings.s3_endpoint_url,
            region_name=settings.s3_region,
            aws_access_key_id=settings.s3_access_key_id,
            aws_secret_access_key=settings.s3_secret_access_key,
        )

    async def put(self, key: str, data: bytes, content_type: str) -> None:
        await anyio.to_thread.run_sync(
            lambda: self._client.put_object(
                Bucket=self._bucket,
                Key=key,
                Body=data,
                ContentType=content_type,
                ServerSideEncryption="AES256",
            )
        )

    async def get(self, key: str) -> bytes:
        def _read() -> bytes:
            try:
                found = self._client.get_object(Bucket=self._bucket, Key=key)
            except self._client.exceptions.NoSuchKey as exc:
                raise ObjectMissing(key) from exc
            body: bytes = found["Body"].read()
            return body

        return await anyio.to_thread.run_sync(_read)

    async def delete(self, key: str) -> None:
        await anyio.to_thread.run_sync(
            lambda: self._client.delete_object(Bucket=self._bucket, Key=key)
        )


class MemoryStore:
    """In-process store for tests and CI (no S3 service there)."""

    def __init__(self) -> None:
        self.objects: dict[str, bytes] = {}

    async def put(self, key: str, data: bytes, content_type: str) -> None:
        self.objects[key] = data

    async def get(self, key: str) -> bytes:
        if key not in self.objects:
            raise ObjectMissing(key)
        return self.objects[key]

    async def delete(self, key: str) -> None:
        self.objects.pop(key, None)


def make_store(settings: Settings) -> ObjectStore:
    return MemoryStore() if settings.storage_backend == "memory" else S3Store(settings)


def get_store(request: Request) -> ObjectStore:
    store: ObjectStore = request.app.state.store
    return store


StoreDep = Annotated[ObjectStore, Depends(get_store)]
