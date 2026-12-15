"""
Cloud Storage Adapter (Milestone 2 — Task ii).
Supports AWS S3 (or any S3-compatible store such as MinIO, Cloudflare R2, Backblaze B2)
when STORAGE_BACKEND=s3, while keeping Milestone 1's Local Vault as the default.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

from app.core.config import get_settings


def _s3_client() -> Any:
    import boto3

    settings = get_settings()
    kwargs: dict[str, Any] = {"region_name": settings.AWS_REGION}
    if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
        kwargs["aws_access_key_id"] = settings.AWS_ACCESS_KEY_ID
        kwargs["aws_secret_access_key"] = settings.AWS_SECRET_ACCESS_KEY
    return boto3.client("s3", **kwargs)


def upload_encrypted_object(object_key: str, local_ciphertext_path: Path) -> str:
    """
    If STORAGE_BACKEND == 's3', upload the already-encrypted ciphertext file to S3
    and remove the temporary local file. Otherwise keep it in local vault.
    Returns the storage backend identifier ('s3' or 'local').
    """
    settings = get_settings()
    if settings.STORAGE_BACKEND.lower() != "s3":
        return "local"

    client = _s3_client()
    client.upload_file(
        str(local_ciphertext_path),
        settings.AWS_S3_BUCKET,
        object_key,
        ExtraArgs={"ServerSideEncryption": "AES256"},
    )
    local_ciphertext_path.unlink(missing_ok=True)
    return "s3"


def stream_encrypted_object(object_key: str, local_path: Path) -> Iterator[bytes]:
    """Yield encrypted ciphertext chunks from S3 or local vault."""
    settings = get_settings()
    if settings.STORAGE_BACKEND.lower() == "s3" and not local_path.exists():
        client = _s3_client()
        obj = client.get_object(Bucket=settings.AWS_S3_BUCKET, Key=object_key)
        body = obj["Body"]
        while True:
            chunk = body.read(65536)
            if not chunk:
                break
            yield chunk
        return

    with local_path.open("rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            yield chunk


def delete_encrypted_object(object_key: str, local_path: Path) -> None:
    """Delete ciphertext object from S3 (if configured) and local vault."""
    settings = get_settings()
    if settings.STORAGE_BACKEND.lower() == "s3":
        try:
            _s3_client().delete_object(Bucket=settings.AWS_S3_BUCKET, Key=object_key)
        except Exception:
            pass
    local_path.unlink(missing_ok=True)
