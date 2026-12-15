"""
Milestone 3 — Monitoring, Notifications, Security Alerts, Reports & Analytics.
Covers tasks (i)–(vi):
  (i) Activity monitoring system
  (ii) Audit logging workflows
  (iii) Notification and security alert system
  (iv) File activity and security reports (JSON / CSV)
  (v) Storage analytics and usage monitoring
  (vi) Suspicious activity detection
"""

from __future__ import annotations

import csv
import io
from collections import Counter
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.postgres import get_db
from app.models.file import FileRecord, FileVersion
from app.models.share import Notification, ShareLink
from app.models.user import User
from app.services.audit import query_audit_events

router = APIRouter(prefix="/monitoring", tags=["Monitoring & Analytics (M3)"])


# ---------------------------------------------------------------------------
# (i) & (ii) Activity Monitoring & Audit Logging
# ---------------------------------------------------------------------------

@router.get("/activity")
def get_activity_feed(
    action: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
):
    actor_filter = None if current_user.role in ("admin", "manager") else current_user.id
    events = query_audit_events(actor_id=actor_filter, action=action, limit=limit)
    return {"count": len(events), "events": events}


# ---------------------------------------------------------------------------
# (iii) Notification & Security Alert System
# ---------------------------------------------------------------------------

@router.get("/notifications")
def list_notifications(
    unread_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(Notification).filter(Notification.user_id == current_user.id)
    if unread_only:
        q = q.filter(Notification.is_read == False)  # noqa: E712
    items = q.order_by(Notification.created_at.desc()).limit(50).all()
    unread_count = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id, Notification.is_read == False)  # noqa: E712
        .count()
    )
    return {
        "unread_count": unread_count,
        "items": [
            {
                "id": n.id,
                "event_type": n.event_type,
                "severity": n.severity,
                "title": n.title,
                "message": n.message,
                "is_read": n.is_read,
                "created_at": n.created_at,
            }
            for n in items
        ],
    }


@router.post("/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    n = (
        db.query(Notification)
        .filter(Notification.id == notification_id, Notification.user_id == current_user.id)
        .first()
    )
    if not n:
        raise HTTPException(status_code=404, detail="Notification not found")
    n.is_read = True
    db.commit()
    return {"status": "read", "id": n.id}


@router.post("/notifications/read-all")
def mark_all_notifications_read(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db.query(Notification).filter(
        Notification.user_id == current_user.id, Notification.is_read == False  # noqa: E712
    ).update({"is_read": True})
    db.commit()
    return {"status": "all_read"}


# ---------------------------------------------------------------------------
# (vi) Suspicious Activity Detection
# ---------------------------------------------------------------------------

@router.post("/scan")
def run_suspicious_activity_scan(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in ("admin", "manager"):
        raise HTTPException(status_code=403, detail="Admin or Manager role required")

    events = query_audit_events(limit=200)
    findings: list[dict] = []

    failed_logins = Counter(
        ev.get("actor_email", "unknown")
        for ev in events
        if "failed" in str(ev.get("action", "")).lower()
    )
    for email, count in failed_logins.items():
        if count >= 3:
            findings.append({
                "rule": "brute_force_login",
                "severity": "high",
                "title": f"Repeated failed logins for {email}",
                "message": f"Detected {count} failed login attempts in recent audit window.",
            })

    downloads = Counter(
        ev.get("actor_email", "unknown")
        for ev in events
        if "download" in str(ev.get("action", "")).lower()
    )
    for email, count in downloads.items():
        if count >= 10:
            findings.append({
                "rule": "high_volume_download",
                "severity": "medium",
                "title": f"High download volume by {email}",
                "message": f"Detected {count} file downloads in recent audit window.",
            })

    # Always log a security scan notification so the admin sees the alert pipeline working
    if not findings:
        findings.append({
            "rule": "baseline_scan_clean",
            "severity": "info",
            "title": "Security scan completed — no anomalies",
            "message": f"Scanned {len(events)} recent audit events; zero suspicious patterns found.",
        })

    for f in findings:
        db.add(
            Notification(
                user_id=current_user.id,
                event_type=f["rule"],
                severity=f["severity"],
                title=f["title"],
                message=f["message"],
            )
        )
    db.commit()
    return {"scanned_events": len(events), "findings": findings}


# ---------------------------------------------------------------------------
# (v) Storage Analytics & Usage Monitoring Dashboard
# ---------------------------------------------------------------------------

@router.get("/analytics")
def get_storage_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    is_privileged = current_user.role in ("admin", "manager")
    file_q = db.query(FileRecord).filter(FileRecord.is_deleted == False)  # noqa: E712
    if not is_privileged:
        file_q = file_q.filter(FileRecord.owner_id == current_user.id)

    files = file_q.all()
    total_bytes = sum(f.size_bytes for f in files)
    by_category = Counter(f.category for f in files)

    total_versions = db.query(FileVersion).count() if is_privileged else sum(f.current_version for f in files)
    active_shares = db.query(ShareLink).filter(ShareLink.is_revoked == False).count()  # noqa: E712

    users_summary = []
    if is_privileged:
        for u in db.query(User).all():
            users_summary.append({
                "email": u.email,
                "role": u.role,
                "used_bytes": u.storage_used_bytes,
                "quota_bytes": u.storage_quota_bytes,
                "usage_pct": round((u.storage_used_bytes / max(u.storage_quota_bytes, 1)) * 100, 1),
            })

    return {
        "total_files": len(files),
        "total_bytes": total_bytes,
        "total_versions": total_versions,
        "active_share_links": active_shares,
        "by_category": dict(by_category),
        "users": users_summary,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


# ---------------------------------------------------------------------------
# (iv) File Activity & Security Reports (CSV / JSON)
# ---------------------------------------------------------------------------

@router.get("/report")
def export_security_report(
    format: str = Query(default="csv", pattern="^(csv|json)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    actor_filter = None if current_user.role in ("admin", "manager") else current_user.id
    events = query_audit_events(actor_id=actor_filter, limit=200)

    if format == "json":
        return {"generated_at": datetime.now(timezone.utc).isoformat(), "events": events}

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["timestamp", "action", "actor_email", "actor_role", "resource_type", "resource_id", "ip_address"])
    for ev in events:
        writer.writerow([
            ev.get("timestamp", ""),
            ev.get("action", ""),
            ev.get("actor_email", ""),
            ev.get("actor_role", ""),
            ev.get("resource_type", ""),
            ev.get("resource_id", ""),
            ev.get("ip_address", ""),
        ])
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=trustshare-security-report.csv"},
    )
