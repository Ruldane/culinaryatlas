"""Files in an S3-compatible store. The browser never talks to it."""

from collections.abc import Iterator
from typing import Any

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

from app.core.config import Settings


class FileStore:
    """Private files, addressed by a key that the application chooses."""

    def __init__(self, settings: Settings) -> None:
        self._bucket = settings.storage_bucket
        self._client: Any = boto3.client(
            "s3",
            endpoint_url=settings.storage_url,
            aws_access_key_id=settings.storage_access_key.get_secret_value(),
            aws_secret_access_key=settings.storage_secret_key.get_secret_value(),
            region_name="us-east-1",
            config=Config(
                connect_timeout=settings.dependency_timeout_seconds,
                read_timeout=30,
                retries={"max_attempts": 2},
                s3={"addressing_style": "path"},
            ),
        )

    def prepare(self) -> None:
        """Create the bucket when it is not there yet."""
        try:
            self._client.head_bucket(Bucket=self._bucket)
        except ClientError:
            self._client.create_bucket(Bucket=self._bucket)

    def ping(self) -> None:
        """Raise when the store does not answer."""
        self._client.head_bucket(Bucket=self._bucket)

    def put(self, key: str, content: bytes, content_type: str) -> None:
        """Write a file, or replace it."""
        self._client.put_object(
            Bucket=self._bucket, Key=key, Body=content, ContentType=content_type
        )

    def get(self, key: str) -> bytes | None:
        """Read a file. Return nothing when it does not exist."""
        try:
            answer = self._client.get_object(Bucket=self._bucket, Key=key)
        except self._client.exceptions.NoSuchKey:
            return None
        content: bytes = answer["Body"].read()
        return content

    def list(self, prefix: str) -> Iterator[str]:
        """Name every file under a prefix."""
        pages = self._client.get_paginator("list_objects_v2")
        for page in pages.paginate(Bucket=self._bucket, Prefix=prefix):
            for file in page.get("Contents", []):
                yield file["Key"]

    def delete(self, *keys: str) -> None:
        """Remove files. A missing one is not an error."""
        for key in keys:
            self._client.delete_object(Bucket=self._bucket, Key=key)

    def close(self) -> None:
        """Close the connections."""
        self._client.close()
