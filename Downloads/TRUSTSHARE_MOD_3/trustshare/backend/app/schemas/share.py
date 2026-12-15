"""Pydantic schemas for Milestone 2: Secure Sharing, ACLs, and Key Management."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class ShareLinkCreate(BaseModel):
    file_id: str
    permission: Literal["view", "download"] = "download"
    expires_in_hours: int | None = Field(default=24, ge=1, le=24 * 90)
    max_downloads: int | None = Field(default=None, ge=1, le=1000)
    password: str | None = Field(default=None, min_length=4, max_length=128)


class ShareLinkOut(BaseModel):
    id: str
    file_id: str
    file_name: str
    permission: str
    has_password: bool
    max_downloads: int | None
    download_count: int
    expires_at: datetime | None
    is_revoked: bool
    created_at: datetime
    share_token: str | None = None  # Returned only once on creation


class PublicShareMeta(BaseModel):
    file_name: str
    mime_type: str
    size_bytes: int
    permission: str
    has_password: bool
    max_downloads: int | None
    download_count: int
    expires_at: datetime | None
    is_expired: bool


class FilePermissionCreate(BaseModel):
    file_id: str
    grantee_email: EmailStr
    permission: Literal["view", "download", "edit"] = "download"
    expires_in_hours: int | None = Field(default=None, ge=1, le=24 * 365)


class FilePermissionOut(BaseModel):
    id: str
    file_id: str
    grantee_user_id: str
    grantee_email: str
    grantee_name: str
    permission: str
    expires_at: datetime | None
    created_at: datetime


class KeyStatusOut(BaseModel):
    encryption_enabled: bool
    algorithm: str
    active_kek_version: int
    total_wrapped_deks: int
    storage_backend: str


class KeyRotateRequest(BaseModel):
    new_kek_b64: str | None = Field(
        default=None,
        description="Optional base64-encoded 32-byte key. If omitted, generates a fresh 256-bit key.",
    )


class KeyRotateOut(BaseModel):
    previous_kek_version: int
    new_kek_version: int
    rewrapped_deks: int
    new_kek_b64: str
