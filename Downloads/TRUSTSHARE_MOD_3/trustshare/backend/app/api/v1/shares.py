"""
Milestone 2 — Secure Sharing, Temporary Expiring Links & Per-File ACLs.
Covers tasks (iv) Build secure sharing system, (v) Access permissions & access control,
and (vi) Temporary link expiration workflows.
"""

from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import hash_password, verify_password
from app.db.postgres import get_db
from app.models.file import FileRecord, FileVersion
from app.models.share import FilePermission, ShareLink
from app.models.user import User
from app.schemas.share import (
    FilePermissionCreate,
    FilePermissionOut,
    PublicShareMeta,
    ShareLinkCreate,
    ShareLinkOut,
)
from app.services.audit import record_audit_event
from app.services.storage import decrypt_file_stream

router = APIRouter(prefix="/shares", tags=["Sharing & ACLs (M2)"])


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _ensure_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


def _hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def _require_file_owner_or_admin(db: Session, file_id: str, user: User) -> FileRecord:
    rec = db.query(FileRecord).filter(FileRecord.id == file_id, FileRecord.is_deleted == False).first()  # noqa: E712
    if not rec:
        raise HTTPException(status_code=404, detail="File not found")
    if rec.owner_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Only the file owner or an admin can manage sharing")
    return rec


# ---------------------------------------------------------------------------
# Temporary Expiring Share Links
# ---------------------------------------------------------------------------

@router.post("/links", response_model=ShareLinkOut, status_code=status.HTTP_201_CREATED)
def create_share_link(
    payload: ShareLinkCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role == "guest":
        raise HTTPException(status_code=403, detail="Guests cannot create share links")

    rec = _require_file_owner_or_admin(db, payload.file_id, current_user)
    raw_token = secrets.token_urlsafe(32)
    expires_at = (
        _utcnow() + timedelta(hours=payload.expires_in_hours)
        if payload.expires_in_hours
        else None
    )

    link = ShareLink(
        file_id=rec.id,
        created_by=current_user.id,
        token_hash=_hash_token(raw_token),
        permission=payload.permission,
        password_hash=hash_password(payload.password) if payload.password else None,
        max_downloads=payload.max_downloads,
        expires_at=expires_at,
    )
    db.add(link)
    db.commit()
    db.refresh(link)

    record_audit_event(
        action="share.link_created",
        actor_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        resource_type="file",
        resource_id=rec.id,
        ip_address=request.client.host if request.client else None,
        details={"share_id": link.id, "expires_in_hours": payload.expires_in_hours, "has_password": bool(payload.password)},
    )

    return ShareLinkOut(
        id=link.id,
        file_id=rec.id,
        file_name=rec.name,
        permission=link.permission,
        has_password=bool(link.password_hash),
        max_downloads=link.max_downloads,
        download_count=link.download_count,
        expires_at=link.expires_at,
        is_revoked=link.is_revoked,
        created_at=link.created_at,
        share_token=raw_token,
    )


@router.get("/links", response_model=list[ShareLinkOut])
def list_my_share_links(
    file_id: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(ShareLink, FileRecord).join(FileRecord, ShareLink.file_id == FileRecord.id)
    if current_user.role != "admin":
        q = q.filter(ShareLink.created_by == current_user.id)
    if file_id:
        q = q.filter(ShareLink.file_id == file_id)
    rows = q.order_by(ShareLink.created_at.desc()).all()
    return [
        ShareLinkOut(
            id=link.id,
            file_id=link.file_id,
            file_name=rec.name,
            permission=link.permission,
            has_password=bool(link.password_hash),
            max_downloads=link.max_downloads,
            download_count=link.download_count,
            expires_at=link.expires_at,
            is_revoked=link.is_revoked,
            created_at=link.created_at,
        )
        for link, rec in rows
    ]


@router.delete("/links/{link_id}", status_code=status.HTTP_200_OK)
def revoke_share_link(
    link_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    link = db.query(ShareLink).filter(ShareLink.id == link_id).first()
    if not link:
        raise HTTPException(status_code=404, detail="Share link not found")
    if link.created_by != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to revoke this link")
    link.is_revoked = True
    db.commit()
    return {"status": "revoked", "id": link.id}


# ---------------------------------------------------------------------------
# Public Token-Gated Share Endpoints (no login required)
# ---------------------------------------------------------------------------

def _resolve_active_link(db: Session, token: str) -> tuple[ShareLink, FileRecord]:
    link = db.query(ShareLink).filter(ShareLink.token_hash == _hash_token(token)).first()
    if not link or link.is_revoked:
        raise HTTPException(status_code=404, detail="Share link not found or revoked")
    exp = _ensure_utc(link.expires_at)
    if exp and exp < _utcnow():
        raise HTTPException(status_code=410, detail="This share link has expired")
    if link.max_downloads is not None and link.download_count >= link.max_downloads:
        raise HTTPException(status_code=410, detail="Download limit reached for this share link")
    rec = db.query(FileRecord).filter(FileRecord.id == link.file_id, FileRecord.is_deleted == False).first()  # noqa: E712
    if not rec:
        raise HTTPException(status_code=404, detail="Shared file no longer exists")
    return link, rec


@router.get("/public/{token}", response_model=PublicShareMeta)
def get_public_share_metadata(token: str, db: Session = Depends(get_db)):
    link, rec = _resolve_active_link(db, token)
    exp = _ensure_utc(link.expires_at)
    return PublicShareMeta(
        file_name=rec.name,
        mime_type=rec.mime_type,
        size_bytes=rec.size_bytes,
        permission=link.permission,
        has_password=bool(link.password_hash),
        max_downloads=link.max_downloads,
        download_count=link.download_count,
        expires_at=link.expires_at,
        is_expired=bool(exp and exp < _utcnow()),
    )


@router.get("/public/{token}/download")
def download_public_share(
    token: str,
    request: Request,
    password: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    link, rec = _resolve_active_link(db, token)
    if link.password_hash:
        if not password or not verify_password(password, link.password_hash):
            raise HTTPException(status_code=401, detail="Invalid or missing share password")

    ver = (
        db.query(FileVersion)
        .filter(FileVersion.file_id == rec.id, FileVersion.version_number == rec.current_version)
        .first()
    )
    if not ver:
        raise HTTPException(status_code=404, detail="File version not found")

    link.download_count += 1
    db.commit()

    record_audit_event(
        action="share.public_download",
        actor_id=None,
        actor_email="public-share-link",
        actor_role="public",
        resource_type="file",
        resource_id=rec.id,
        ip_address=request.client.host if request.client else None,
        details={"share_id": link.id, "download_count": link.download_count},
    )

    stream = decrypt_file_stream(ver.storage_key, ver.wrapped_dek_b64)
    headers = {
        "Content-Disposition": f"attachment; filename*=UTF-8''{quote(rec.name)}",
        "X-TrustShare-Encrypted": "AES-256-GCM",
    }
    return StreamingResponse(stream, media_type=rec.mime_type, headers=headers)


# ---------------------------------------------------------------------------
# Per-User File Permissions (ACLs)
# ---------------------------------------------------------------------------

@router.post("/permissions", response_model=FilePermissionOut, status_code=status.HTTP_201_CREATED)
def grant_file_permission(
    payload: FilePermissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rec = _require_file_owner_or_admin(db, payload.file_id, current_user)
    grantee = db.query(User).filter(User.email == payload.grantee_email).first()
    if not grantee:
        raise HTTPException(status_code=404, detail="Target user not found")

    expires_at = (
        _utcnow() + timedelta(hours=payload.expires_in_hours)
        if payload.expires_in_hours
        else None
    )
    existing = (
        db.query(FilePermission)
        .filter(FilePermission.file_id == rec.id, FilePermission.grantee_user_id == grantee.id)
        .first()
    )
    if existing:
        existing.permission = payload.permission
        existing.expires_at = expires_at
        perm = existing
    else:
        perm = FilePermission(
            file_id=rec.id,
            grantee_user_id=grantee.id,
            granted_by=current_user.id,
            permission=payload.permission,
            expires_at=expires_at,
        )
        db.add(perm)
    db.commit()
    db.refresh(perm)

    return FilePermissionOut(
        id=perm.id,
        file_id=rec.id,
        grantee_user_id=grantee.id,
        grantee_email=grantee.email,
        grantee_name=grantee.full_name,
        permission=perm.permission,
        expires_at=perm.expires_at,
        created_at=perm.created_at,
    )


@router.get("/permissions/{file_id}", response_model=list[FilePermissionOut])
def list_file_permissions(
    file_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _require_file_owner_or_admin(db, file_id, current_user)
    rows = (
        db.query(FilePermission, User)
        .join(User, FilePermission.grantee_user_id == User.id)
        .filter(FilePermission.file_id == file_id)
        .all()
    )
    return [
        FilePermissionOut(
            id=p.id,
            file_id=p.file_id,
            grantee_user_id=u.id,
            grantee_email=u.email,
            grantee_name=u.full_name,
            permission=p.permission,
            expires_at=p.expires_at,
            created_at=p.created_at,
        )
        for p, u in rows
    ]


@router.delete("/permissions/{permission_id}", status_code=status.HTTP_200_OK)
def revoke_file_permission(
    permission_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    perm = db.query(FilePermission).filter(FilePermission.id == permission_id).first()
    if not perm:
        raise HTTPException(status_code=404, detail="Permission not found")
    _require_file_owner_or_admin(db, perm.file_id, current_user)
    db.delete(perm)
    db.commit()
    return {"status": "revoked", "id": permission_id}
