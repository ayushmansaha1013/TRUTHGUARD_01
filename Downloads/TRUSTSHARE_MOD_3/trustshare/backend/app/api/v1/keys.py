"""
Milestone 2 — Encryption Key Management & KEK Rotation (Task vii).
"""

from __future__ import annotations

import base64
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.config import get_settings
from app.core.security import unwrap_key
from app.db.postgres import get_db
from app.models.file import FileVersion
from app.models.user import User
from app.schemas.share import KeyRotateOut, KeyRotateRequest, KeyStatusOut
from app.services.audit import record_audit_event

router = APIRouter(prefix="/keys", tags=["Encryption Key Management (M2)"])


def _wrap_with_kek(dek: bytes, kek: bytes) -> str:
    nonce = os.urandom(12)
    ct = AESGCM(kek).encrypt(nonce, dek, b"trustshare-dek-wrap-v1")
    return base64.b64encode(nonce + ct).decode("ascii")


@router.get("/status", response_model=KeyStatusOut)
def get_key_status(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin", "manager")),
):
    settings = get_settings()
    total_deks = db.query(FileVersion).count()
    return KeyStatusOut(
        encryption_enabled=settings.ENCRYPTION_ENABLED,
        algorithm="AES-256-GCM (64 KiB chunked envelope)",
        active_kek_version=settings.MASTER_KEK_VERSION,
        total_wrapped_deks=total_deks,
        storage_backend=settings.STORAGE_BACKEND,
    )


@router.post("/rotate", response_model=KeyRotateOut)
def rotate_master_kek(
    payload: KeyRotateRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    """
    Rotate the Master KEK by re-wrapping all 32-byte FileVersion DEKs in the database.
    Encrypted file blobs on disk / S3 do NOT need to be re-encrypted.
    """
    settings = get_settings()
    if payload.new_kek_b64:
        try:
            new_kek = base64.b64decode(payload.new_kek_b64)
            if len(new_kek) != 32:
                raise ValueError("KEK must decode to exactly 32 bytes")
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Invalid new_kek_b64: {exc}") from exc
        new_kek_b64 = payload.new_kek_b64
    else:
        new_kek = os.urandom(32)
        new_kek_b64 = base64.b64encode(new_kek).decode("ascii")

    versions = db.query(FileVersion).all()
    rewrapped = 0
    for ver in versions:
        plaintext_dek = unwrap_key(ver.wrapped_dek_b64)
        ver.wrapped_dek_b64 = _wrap_with_kek(plaintext_dek, new_kek)
        rewrapped += 1

    prev_ver = settings.MASTER_KEK_VERSION
    new_ver = prev_ver + 1
    db.commit()

    record_audit_event(
        action="keys.kek_rotated",
        actor_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        resource_type="encryption_key",
        resource_id=f"kek-v{new_ver}",
        ip_address=request.client.host if request.client else None,
        details={"previous_version": prev_ver, "new_version": new_ver, "rewrapped_deks": rewrapped},
    )

    return KeyRotateOut(
        previous_kek_version=prev_ver,
        new_kek_version=new_ver,
        rewrapped_deks=rewrapped,
        new_kek_b64=new_kek_b64,
    )
