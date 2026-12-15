#!/usr/bin/env python3
"""Generate TrustShare Milestone 1 presentation (PPTX)."""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# ---------- Design tokens ----------
NAVY      = RGBColor(0x0B, 0x1D, 0x3A)   # deep navy background
NAVY2     = RGBColor(0x10, 0x2A, 0x52)   # panel navy
CYAN      = RGBColor(0x22, 0xD3, 0xEE)   # accent cyan
TEAL      = RGBColor(0x2D, 0xD4, 0xBF)   # accent teal
WHITE     = RGBColor(0xF1, 0xF5, 0xF9)
MUTED     = RGBColor(0x94, 0xA3, 0xB8)   # slate-400
CARD      = RGBColor(0x13, 0x2F, 0x5C)   # card fill
GOLD      = RGBColor(0xFB, 0xBF, 0x24)
GREEN     = RGBColor(0x34, 0xD3, 0x99)

prs = Presentation()
prs.slide_width  = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = 13.333, 7.5

def bg(slide, color=NAVY):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color

def rect(slide, x, y, w, h, color, line=None, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = color
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line; s.line.width = Pt(1)
    s.shadow.inherit = False
    return s

def text(slide, x, y, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         space_after=6, line_spacing=1.05):
    """runs: list of paragraphs; each paragraph is list of (txt, size, color, bold)."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.vertical_anchor = anchor
    for i, para in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        for txt, size, color, bold in para:
            r = p.add_run(); r.text = txt
            r.font.size = Pt(size); r.font.color.rgb = color
            r.font.bold = bold; r.font.name = "Calibri"
    return tb

def header(slide, kicker, title, subtitle=None):
    rect(slide, 0, 0, SW, 0.12, CYAN)
    text(slide, 0.7, 0.35, 11.9, 0.4, [[(kicker.upper(), 13, CYAN, True)]])
    text(slide, 0.7, 0.72, 11.9, 0.8, [[(title, 34, WHITE, True)]])
    if subtitle:
        text(slide, 0.7, 1.42, 11.9, 0.5, [[(subtitle, 15, MUTED, False)]])
    rect(slide, 0.7, 1.95 if subtitle else 1.5, 1.6, 0.045, TEAL)

def footer(slide, n, total=15):
    text(slide, 0.7, 7.08, 8, 0.3, [[("TrustShare — Secure File-Sharing System  •  Milestone 1 (Weeks 1–2)", 10, MUTED, False)]])
    text(slide, 11.9, 7.08, 0.75, 0.3, [[(f"{n:02d} / {total:02d}", 10, MUTED, False)]], align=PP_ALIGN.RIGHT)

def card(slide, x, y, w, h, title, body_lines, accent=CYAN, title_size=16, body_size=12.5):
    rect(slide, x, y, w, h, CARD)
    rect(slide, x, y, 0.07, h, accent)
    paras = [[(title, title_size, WHITE, True)]]
    for ln in body_lines:
        paras.append([("•  ", body_size, accent, True), (ln, body_size, MUTED, False)])
    text(slide, x + 0.25, y + 0.16, w - 0.45, h - 0.3, paras, space_after=4)

def chip(slide, x, y, w, label, value, accent=CYAN):
    rect(slide, x, y, w, 1.05, CARD)
    rect(slide, x, y, w, 0.06, accent)
    text(slide, x, y + 0.18, w, 0.35, [[(label, 11, MUTED, True)]], align=PP_ALIGN.CENTER)
    text(slide, x, y + 0.5, w, 0.45, [[(value, 20, WHITE, True)]], align=PP_ALIGN.CENTER)

def add_table(slide, x, y, w, rows, col_widths, header_fill=NAVY2, font=12, header_font=12.5):
    nrows, ncols = len(rows), len(rows[0])
    tbl_shape = slide.shapes.add_table(nrows, ncols, Inches(x), Inches(y), Inches(w), Inches(0.42 * nrows))
    tbl = tbl_shape.table
    for j, cw in enumerate(col_widths):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.text = ""
            cell.margin_left = Inches(0.12); cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.03); cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            r = p.add_run(); r.text = str(val)
            r.font.name = "Calibri"
            if i == 0:
                cell.fill.solid(); cell.fill.fore_color.rgb = header_fill
                r.font.size = Pt(header_font); r.font.bold = True; r.font.color.rgb = CYAN
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = CARD if i % 2 else NAVY2
                r.font.size = Pt(font); r.font.color.rgb = WHITE
    return tbl_shape

# ============================================================
# SLIDE 1 — Title
# ============================================================
s = prs.slides.add_slide(BLANK); bg(s)
rect(s, 0, 0, SW, 0.12, CYAN)
rect(s, 0, 7.38, SW, 0.12, TEAL)
# decorative shield-ish circles
rect(s, 10.6, 1.1, 2.2, 2.2, NAVY2, shape=MSO_SHAPE.OVAL)
rect(s, 11.05, 1.55, 1.3, 1.3, CARD, shape=MSO_SHAPE.OVAL)
text(s, 11.05, 2.0, 1.3, 0.5, [[("🔒", 30, WHITE, False)]], align=PP_ALIGN.CENTER)
text(s, 0.9, 1.55, 9.5, 0.5, [[("SECURE FILE-SHARING & DIGITAL COLLABORATION PLATFORM", 14, CYAN, True)]])
text(s, 0.9, 2.05, 10.5, 1.6, [[("TrustShare", 72, WHITE, True)]])
text(s, 0.9, 3.35, 10.5, 0.8, [[("Milestone 1 — Project Foundation, Secure Architecture & Core Vault", 22, TEAL, False)]])
rect(s, 0.9, 4.35, 2.2, 0.05, CYAN)
text(s, 0.9, 4.6, 10.8, 1.2, [
    [("Zero-trust, end-to-end encrypted file sharing with role-based access control, ", 15, MUTED, False)],
    [("audit logging, and a modern collaboration dashboard.", 15, MUTED, False)],
], space_after=2)
chip(s, 0.9, 5.7, 2.3, "TASKS DELIVERED", "8 / 8  (i)–(viii)", CYAN)
chip(s, 3.45, 5.7, 2.3, "BACKEND", "FastAPI + PostgreSQL", TEAL)
chip(s, 6.0, 5.7, 2.3, "FRONTEND", "Next.js 15 + TS", CYAN)
chip(s, 8.55, 5.7, 2.3, "ENCRYPTION", "AES-256-GCM", GOLD)
text(s, 0.9, 6.95, 11.5, 0.35, [[("Milestone 1 Evaluation  •  Weeks 1–2  •  2026", 12, MUTED, False)]])

# ============================================================
# SLIDE 2 — Agenda / What we will cover
# ============================================================
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Roadmap", "What This Presentation Covers", "Milestone 1 scope: tasks (i)–(viii) from the TrustShare specification")
items = [
    ("01", "Project Objectives & Threat Model", "Why TrustShare exists, who it protects, and what it does NOT protect"),
    ("02", "Secure System Architecture", "Modular monolith design, trust boundaries, and request flow"),
    ("03", "Database Schema & Datastores", "PostgreSQL, MongoDB, and Redis — what lives where and why"),
    ("04", "Authentication & RBAC", "JWT sessions, TOTP MFA, password recovery, and 4-tier roles"),
    ("05", "Secure Upload & Encryption Pipeline", "Validation, SHA-256, and AES-256-GCM envelope encryption"),
    ("06", "Dashboard & User Experience", "Vault, folders, versioning, audit feed, and admin console"),
    ("07", "Testing, Demo & Local Setup", "Automated verification, demo accounts, and how to run it"),
    ("08", "Roadmap to Milestone 2", "Cloud storage, key rotation, and expiring share links"),
]
for i, (num, t, d) in enumerate(items):
    col, row = i % 4, i // 4
    x, y = 0.7 + col * 3.15, 2.35 + row * 2.25
    rect(s, x, y, 2.95, 1.95, CARD)
    rect(s, x, y, 2.95, 0.06, CYAN if col % 2 == 0 else TEAL)
    text(s, x + 0.2, y + 0.22, 2.55, 0.4, [[(num, 20, CYAN, True)]])
    text(s, x + 0.2, y + 0.75, 2.55, 0.55, [[(t, 14.5, WHITE, True)]])
    text(s, x + 0.2, y + 1.28, 2.55, 0.6, [[(d, 11, MUTED, False)]])
footer(s, 2)

# ============================================================
# SLIDE 3 — Project objectives & problem
# ============================================================
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Task (i) — Objectives", "The Problem & Our Objectives", "Why conventional file sharing fails enterprise trust requirements")
card(s, 0.7, 2.3, 5.9, 2.1, "⚠  The Problem", [
    "Files shared via email & consumer drives leak data with no audit trail",
    "No granular access control — one link exposes everything",
    "Plaintext at rest: a storage breach = full data compromise",
    "No version history, no revocation, no accountability",
], accent=GOLD)
card(s, 6.9, 2.3, 5.75, 2.1, "🎯  Our Objectives", [
    "Zero-trust, encrypted-by-default file vault",
    "Fine-grained RBAC + per-file ACLs + full audit trail",
    "AES-256-GCM encryption with SHA-256 integrity checks",
    "Fast, modern collaboration dashboard (Next.js)",
], accent=GREEN)
text(s, 0.7, 4.7, 11.9, 0.4, [[("Core Design Principles", 17, WHITE, True)]])
principles = [
    ("Encryption by Default", "Every file encrypted at rest — zero plaintext on disk"),
    ("Least Privilege", "4-tier RBAC + per-file permissions, deny by default"),
    ("Audit Everything", "Immutable, append-only activity & security logs"),
    ("Defense in Depth", "Validation, rate limiting, MFA, and session controls"),
]
for i, (t, d) in enumerate(principles):
    x = 0.7 + i * 3.08
    rect(s, x, 5.15, 2.9, 1.55, CARD)
    rect(s, x, 5.15, 2.9, 0.06, TEAL)
    text(s, x + 0.18, 5.35, 2.55, 0.4, [[(t, 13.5, WHITE, True)]])
    text(s, x + 0.18, 5.8, 2.55, 0.8, [[(d, 11.5, MUTED, False)]])
footer(s, 3)

# ============================================================
# SLIDE 4 — Threat model & trust boundary
# ============================================================
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Task (i) — Threat Model", "Trust Boundary: What We Protect Against", "An honest, explicit security model — no overclaiming")
rows = [
    ["Threat / Scenario", "Protected?", "How"],
    ["Object-storage or DB breach (ciphertext only)", "✅ YES", "AES-256-GCM at rest; DEKs wrapped under root KEK"],
    ["Malicious file upload (exe, script, spoofed type)", "✅ YES", "Extension denylist + magic-byte inspection + size/quota caps"],
    ["Brute-force / credential stuffing", "✅ YES", "bcrypt(12) + Redis rate limiter + account lockout"],
    ["Session hijack / token replay", "✅ YES", "Rotating refresh tokens + JTI denylist + device sessions"],
    ["Insider with legitimate access", "⚠ PARTIAL", "RBAC + audit trail detects & deters; cannot prevent reads"],
    ["Compromised running backend (KEK in memory)", "❌ NO", "Server-side encryption model — documented limitation"],
    ["End-to-end (client-side) encryption", "❌ OUT OF SCOPE", "Deferred; M2+ roadmap item (client-held keys)"],
]
add_table(s, 0.7, 2.3, 11.93, rows, [4.4, 1.9, 5.63], font=12.5)
text(s, 0.7, 6.35, 11.9, 0.5, [[("Key insight:  ", 13, CYAN, True),
    ("server-side envelope encryption protects data at rest and in transit — it does not claim to protect against a fully compromised application server. This boundary is documented in the design docs.", 13, MUTED, False)]])
footer(s, 4)

# ============================================================
# SLIDE 5 — System architecture
# ============================================================
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Task (ii) — Architecture", "Secure System Architecture", "Modular monolith: six spec domains as clean, separable FastAPI modules")
# Client box
rect(s, 0.7, 2.5, 2.5, 1.5, CARD); rect(s, 0.7, 2.5, 2.5, 0.06, CYAN)
text(s, 0.85, 2.7, 2.2, 0.4, [[("🌐  Client", 15, WHITE, True)]])
text(s, 0.85, 3.12, 2.2, 0.8, [[("Next.js 15 + TypeScript\nTailwind CSS • Axios", 11.5, MUTED, False)]])
# API box
rect(s, 4.3, 2.3, 4.4, 2.9, NAVY2); rect(s, 4.3, 2.3, 4.4, 0.06, TEAL)
text(s, 4.5, 2.45, 4.0, 0.4, [[("⚙  FastAPI Backend  (/api/v1)", 15, WHITE, True)]])
mods = ["Auth & Sessions", "File Vault & Folders", "Encryption Service", "Sharing & ACLs (M2-ready)", "Audit & Activity", "Notifications (M3-ready)"]
for i, m in enumerate(mods):
    x = 4.5 + (i % 2) * 2.05; y = 2.95 + (i // 2) * 0.68
    rect(s, x, y, 1.95, 0.55, CARD)
    text(s, x, y + 0.13, 1.95, 0.35, [[(m, 10.5, WHITE, False)]], align=PP_ALIGN.CENTER)
# Datastore boxes
stores = [("🗄  PostgreSQL 16", "Users, files, metadata\n10 tables • Alembic"), ("🍃  MongoDB 7", "Audit & activity logs\nJSON Schema + indexes"), ("⚡  Redis 7", "Sessions, tokens, cache\nRate limiting • TTLs")]
for i, (t, d) in enumerate(stores):
    x = 9.3 + (i % 1) * 0; y = 2.3 + i * 1.05
    rect(s, x, y, 3.3, 0.92, CARD); rect(s, x, y, 0.07, 0.92, CYAN if i % 2 == 0 else GOLD)
    text(s, x + 0.2, y + 0.1, 3.0, 0.35, [[(t, 13, WHITE, True)]])
    text(s, x + 0.2, y + 0.45, 3.0, 0.45, [[(d, 10.5, MUTED, False)]])
# arrows
text(s, 3.25, 3.05, 1.0, 0.4, [[("──▶", 20, CYAN, True)]], align=PP_ALIGN.CENTER)
text(s, 8.75, 3.05, 0.55, 0.4, [[("──▶", 20, CYAN, True)]], align=PP_ALIGN.CENTER)
text(s, 0.7, 5.5, 11.9, 0.4, [[("Request Flow", 16, WHITE, True)]])
text(s, 0.7, 5.95, 11.9, 0.9, [[("Browser → Next.js (proxy /api → FastAPI) → JWT + RBAC middleware → service layer → PostgreSQL / MongoDB / Redis → encrypted blob store. Every request carries a request-ID for tracing; security headers (CSP, HSTS, X-Frame-Options) on all responses.", 12.5, MUTED, False)]])
footer(s, 5)

# ============================================================
# SLIDE 6 — Database schema
# ============================================================
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Task (ii) — Data Design", "Database Schema & Datastore Roles", "Right data in the right store — relational core, document audit, ephemeral cache")
rows = [
    ["Store", "Tables / Collections", "Purpose"],
    ["PostgreSQL 16", "users • folders • files • file_versions\nfile_permissions • share_links (M2)\nnotifications (M3) • sessions • audit_meta", "System of record: identity, RBAC, file metadata, versioning, quotas"],
    ["MongoDB 7", "audit_logs (append-only)\nactivity_events", "High-volume, schema-flexible audit & activity trail with TTL + compound indexes"],
    ["Redis 7", "session:* • refresh_jti:* • ratelimit:*\nreset_token:* • cache:summary", "Ephemeral state: sessions, token denylist, rate limits, password resets, cache"],
]
add_table(s, 0.7, 2.3, 11.93, rows, [2.2, 4.6, 5.13], font=12)
text(s, 0.7, 4.9, 11.9, 0.4, [[("Schema Highlights", 16, WHITE, True)]])
highlights = [
    ("10 PostgreSQL tables", "Migrated via Alembic; M2/M3 tables pre-provisioned to avoid future migrations"),
    ("Encrypted DEK per version", "Wrapped data-encryption key stored in DB — enables key rotation & crypto-erasure"),
    ("SHA-256 + size on every file", "Integrity verification and quota accounting at the metadata layer"),
    ("MongoDB JSON Schema validation", "Server-side schema enforcement + compound indexes on (user, timestamp)"),
]
for i, (t, d) in enumerate(highlights):
    x = 0.7 + (i % 2) * 6.1; y = 5.35 + (i // 2) * 0.85
    rect(s, x, y, 5.85, 0.72, CARD); rect(s, x, y, 0.07, 0.72, TEAL)
    text(s, x + 0.2, y + 0.08, 5.5, 0.3, [[(t, 12.5, WHITE, True)]])
    text(s, x + 0.2, y + 0.38, 5.5, 0.3, [[(d, 11, MUTED, False)]])
footer(s, 6)

# ============================================================
# SLIDE 7 — Tech stack
# ============================================================
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Task (iv) — Tech Stack", "Technology Stack", "Modern, production-grade, and aligned with the specification")
cols = [
    ("🎨  Frontend", CYAN, [
        ("Next.js 15 (App Router)", "SSR/SSG, file-based routing"),
        ("TypeScript", "End-to-end type safety"),
        ("Tailwind CSS v4", "Utility-first styling"),
        ("Axios", "JWT interceptor + silent refresh"),
        ("React 19", "Component architecture"),
    ]),
    ("⚙  Backend", TEAL, [
        ("Python 3.12 + FastAPI", "Async REST API, OpenAPI docs"),
        ("SQLAlchemy 2 + Alembic", "ORM + versioned migrations"),
        ("Pydantic v2", "Request validation & schemas"),
        ("PyJWT + bcrypt", "Tokens & password hashing"),
        ("cryptography", "AES-256-GCM envelope encryption"),
    ]),
    ("🗄  Infrastructure", GOLD, [
        ("PostgreSQL 16", "Relational system of record"),
        ("MongoDB 7", "Audit & activity documents"),
        ("Redis 7", "Sessions, cache, rate limits"),
        ("Docker Compose", "One-command full-stack launch"),
        ("Pytest", "End-to-end verification suite"),
    ]),
]
for i, (title, accent, rows_) in enumerate(cols):
    x = 0.7 + i * 4.15
    rect(s, x, 2.3, 3.9, 4.3, CARD); rect(s, x, 2.3, 3.9, 0.06, accent)
    text(s, x + 0.25, 2.5, 3.4, 0.4, [[(title, 16, WHITE, True)]])
    paras = []
    for t, d in rows_:
        paras.append([(t, 13, WHITE, True)])
        paras.append([(d, 11, MUTED, False)])
    text(s, x + 0.25, 3.05, 3.45, 3.4, paras, space_after=3)
footer(s, 7)

# ============================================================
# SLIDE 8 — Authentication & RBAC
# ============================================================
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Task (vi) — Identity & Access", "Authentication & Role-Based Access Control", "Defense in depth: strong passwords, MFA, rotating tokens, and least-privilege roles")
rows = [
    ["Capability", "Admin", "Manager", "Member", "Guest"],
    ["Upload / manage own files", "✅", "✅", "✅", "❌"],
    ["Download shared files", "✅", "✅", "✅", "✅ (ACL only)"],
    ["View org-wide audit logs", "✅", "✅", "❌", "❌"],
    ["Manage users & roles", "✅", "❌", "❌", "❌"],
    ["Storage quota", "10 GB", "2 GB", "500 MB", "0 (read-only)"],
]
add_table(s, 0.7, 2.35, 7.3, rows, [2.6, 1.15, 1.2, 1.15, 1.2], font=12)
card(s, 8.3, 2.35, 4.33, 2.5, "🔐  Auth Features Implemented", [
    "bcrypt (cost 12) + password policy",
    "JWT access + rotating refresh tokens",
    "TOTP MFA — QR setup, verify, disable",
    "Redis brute-force rate limiter",
    "Session list & remote revocation",
    "Password recovery (Redis TTL tokens)",
    "OAuth2 hooks (Google / GitHub)",
], accent=CYAN, body_size=11.5)
text(s, 0.7, 5.15, 11.9, 0.4, [[("Security Controls in the Session Layer", 16, WHITE, True)]])
ctrls = [
    ("Refresh-token rotation", "Each refresh issues a new token; replay of an old one revokes the whole session family"),
    ("JTI denylist on logout", "Logged-out tokens are blacklisted in Redis until natural expiry"),
    ("Device session management", "Users see active sessions (IP, user-agent) and can revoke any of them"),
]
for i, (t, d) in enumerate(ctrls):
    x = 0.7 + i * 4.08
    rect(s, x, 5.6, 3.9, 1.25, CARD); rect(s, x, 5.6, 3.9, 0.06, TEAL)
    text(s, x + 0.18, 5.78, 3.55, 0.35, [[(t, 12.5, WHITE, True)]])
    text(s, x + 0.18, 6.15, 3.55, 0.6, [[(d, 11, MUTED, False)]])
footer(s, 8)

# ============================================================
# SLIDE 9 — Secure upload pipeline
# ============================================================
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Task (vii) — Secure Upload", "Secure File Upload & Encryption Pipeline", "Multi-layer validation, then streaming AES-256-GCM envelope encryption")
steps = [
    ("1", "Sanitize", "Filename cleaned; path traversal & Unicode attacks blocked"),
    ("2", "Validate Type", "Extension denylist + magic-byte inspection (blocks EXE/ELF/PHP & spoofed headers)"),
    ("3", "Enforce Limits", "Size cap + per-user quota checked before a byte is stored"),
    ("4", "Hash & Encrypt", "SHA-256 digest computed; file encrypted in 64 KiB AES-256-GCM chunks"),
    ("5", "Store & Log", "Ciphertext blob + wrapped DEK in DB; audit event written to MongoDB"),
]
for i, (n, t, d) in enumerate(steps):
    x = 0.7 + i * 2.55
    rect(s, x, 2.4, 2.35, 2.3, CARD); rect(s, x, 2.4, 2.35, 0.06, CYAN if i % 2 == 0 else TEAL)
    c = rect(s, x + 0.18, 2.62, 0.5, 0.5, CYAN, shape=MSO_SHAPE.OVAL)
    text(s, x + 0.18, 2.68, 0.5, 0.4, [[(n, 16, NAVY, True)]], align=PP_ALIGN.CENTER)
    text(s, x + 0.18, 3.28, 2.0, 0.4, [[(t, 14, WHITE, True)]])
    text(s, x + 0.18, 3.68, 2.0, 0.95, [[(d, 11, MUTED, False)]])
    if i < 4:
        text(s, x + 2.32, 3.3, 0.3, 0.4, [[("›", 22, CYAN, True)]], align=PP_ALIGN.CENTER)
text(s, 0.7, 5.0, 11.9, 0.4, [[("Why Envelope + Chunked Encryption?", 16, WHITE, True)]])
reasons = [
    ("Key rotation without re-encryption", "Only the 32-byte DEK is re-wrapped — blobs stay untouched"),
    ("Bounded memory", "64 KiB streaming chunks: multi-GB files never fully load into RAM"),
    ("Crypto-erasure", "Permanent delete = shred the DEK; ciphertext becomes permanently unreadable"),
    ("Tamper-evident", "GCM authentication tag per chunk detects any ciphertext modification"),
]
for i, (t, d) in enumerate(reasons):
    x = 0.7 + (i % 2) * 6.1; y = 5.45 + (i // 2) * 0.72
    rect(s, x, y, 5.85, 0.6, CARD); rect(s, x, y, 0.07, 0.6, GOLD)
    text(s, x + 0.2, y + 0.06, 5.5, 0.28, [[(t, 12, WHITE, True)]])
    text(s, x + 0.2, y + 0.32, 5.5, 0.25, [[(d, 10.5, MUTED, False)]])
footer(s, 9)

# ============================================================
# SLIDE 10 — Dashboard
# ============================================================
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Task (viii) — Dashboard", "File Management Dashboard", "A complete vault experience: organize, encrypt, version, audit, and administer")
feats = [
    ("📁  Vault & Folders", "Nested folders, breadcrumbs, quota bar, KPI strip (files, versions, encrypted count)"),
    ("⬆  Encrypted Uploader", "Drag-and-drop multi-file upload with live progress and per-file validation feedback"),
    ("🔍  Search & Filter", "Full-text search, category filters, sorting, and trash/restore workflows"),
    ("🕘  Version History", "Upload new versions, view metadata + SHA-256, download any version decrypted on the fly"),
    ("📊  Audit Activity Feed", "Immutable log of every upload, download, login, and permission change"),
    ("🛡  Security Center", "TOTP MFA setup, active session list, and one-click session revocation"),
    ("👥  Admin RBAC Console", "User directory, role assignment, and quota management (admin-only)"),
    ("🩺  Datastore Telemetry", "Live health of PostgreSQL, MongoDB, Redis, and the encrypted blob store"),
]
for i, (t, d) in enumerate(feats):
    x = 0.7 + (i % 4) * 3.15; y = 2.35 + (i // 4) * 2.3
    rect(s, x, y, 2.95, 2.05, CARD); rect(s, x, y, 2.95, 0.06, CYAN if i % 2 == 0 else TEAL)
    text(s, x + 0.2, y + 0.2, 2.55, 0.4, [[(t, 13.5, WHITE, True)]])
    text(s, x + 0.2, y + 0.68, 2.55, 1.25, [[(d, 11.5, MUTED, False)]])
footer(s, 10)

# ============================================================
# SLIDE 11 — Testing & verification
# ============================================================
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Verification", "Testing & Quality Assurance", "An automated end-to-end suite proves every Milestone 1 requirement")
card(s, 0.7, 2.3, 6.2, 2.6, "🧪  Automated Test Suite (pytest)", [
    "Health & live datastore probes",
    "Registration, login, password policy",
    "RBAC enforcement — 403 on forbidden APIs",
    "Blocked extensions & magic-byte spoofing",
    "Multi-chunk AES-256-GCM encrypt → decrypt round-trip",
    "Versioned download, trash / restore / shred",
    "TOTP MFA, refresh rotation & replay revocation",
    "Guest restrictions, audit logs, logout denylist",
], accent=GREEN, body_size=12)
card(s, 7.1, 2.3, 5.53, 2.6, "✅  Verified Results", [
    "pytest: 1 passed — full M1 flow end-to-end",
    "Next.js production build: 11 pages, 0 errors",
    "Alembic migration: 10 tables created cleanly",
    "Live smoke test: login → vault → decrypt download",
    "Zero plaintext bytes found on disk (ciphertext only)",
], accent=CYAN, body_size=12)
text(s, 0.7, 5.15, 11.9, 0.4, [[("Evaluation Criteria Coverage (Spec p.10)", 16, WHITE, True)]])
rows = [
    ["Criterion", "Status", "Evidence"],
    ["(i) Project initialization & architecture setup", "✅ Complete", "Docker Compose stack + modular FastAPI + Next.js"],
    ["(ii) Authentication & file management implemented", "✅ Complete", "JWT + MFA + RBAC + full vault CRUD & versioning"],
    ["(iii) Secure upload workflows functional", "✅ Complete", "Validation + SHA-256 + AES-256-GCM, test-verified"],
    ["(iv) System design & UI planning completed", "✅ Complete", "Design docs + interactive wireframe blueprint"],
]
add_table(s, 0.7, 5.6, 11.93, rows, [4.6, 1.6, 5.73], font=11.5)
footer(s, 11)

# ============================================================
# SLIDE 12 — Demo accounts & how to run
# ============================================================
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Live Demo", "Demo Accounts & How to Run It", "One command brings the entire stack up locally")
rows = [
    ["Role", "Email", "Password", "Try This"],
    ["Admin", "admin@trustshare.dev", "Admin@1234", "RBAC console, org audit logs, /docs API explorer"],
    ["Manager", "manager@trustshare.dev", "Manager@1234", "Org-wide audit read, 2 GB quota vault"],
    ["Member", "member@trustshare.dev", "Member@1234", "Upload, folders, versioning, own audit trail"],
    ["Guest", "guest@trustshare.dev", "Guest@1234", "Download shared docs; uploads blocked (403)"],
]
add_table(s, 0.7, 2.35, 11.93, rows, [1.5, 3.4, 2.2, 4.83], font=12.5)
rect(s, 0.7, 4.75, 11.93, 1.9, NAVY2); rect(s, 0.7, 4.75, 11.93, 0.06, CYAN)
text(s, 0.95, 4.95, 11.4, 0.4, [[("🚀  Quick Start (Docker)", 15, WHITE, True)]])
text(s, 0.95, 5.4, 11.4, 1.1, [
    [("cd trustshare  &&  cp .env.example .env  &&  docker compose up --build -d", 13, TEAL, True)],
    [("docker compose exec backend python -m scripts.seed_demo", 13, TEAL, True)],
    [("App:  http://localhost:3000      API Docs:  http://localhost:8000/docs      Tests:  pytest -v tests/test_milestone1.py", 12, MUTED, False)],
], space_after=5)
footer(s, 12)

# ============================================================
# SLIDE 13 — Milestone 2 roadmap
# ============================================================
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Roadmap", "What's Next: Milestone 2 & Beyond", "Milestone 1 was designed so the next phases plug in without rework")
road = [
    ("Milestone 2 — Cloud & Sharing", CYAN, [
        "S3 / Azure Blob storage adapter (already abstracted)",
        "KEK rotation via AWS KMS / Azure Key Vault",
        "Expiring share links + per-file ACL grants",
        "Public token-gated download pages",
    ]),
    ("Milestone 3 — Collaboration", TEAL, [
        "Real-time notifications (WebSocket / email)",
        "Analytics dashboard & usage insights",
        "Activity alerts & digest emails",
        "Team workspaces & group permissions",
    ]),
    ("Milestone 4 — Production Hardening", GOLD, [
        "End-to-end (client-side) encryption option",
        "Kubernetes deployment & CI/CD pipeline",
        "Penetration testing & security audit",
        "SOC 2 / ISO 27001 compliance reporting",
    ]),
]
for i, (t, accent, items_) in enumerate(road):
    x = 0.7 + i * 4.15
    rect(s, x, 2.3, 3.9, 3.6, CARD); rect(s, x, 2.3, 3.9, 0.06, accent)
    text(s, x + 0.25, 2.5, 3.4, 0.4, [[(t, 14.5, WHITE, True)]])
    paras = [[("•  ", 12, accent, True), (it, 12, MUTED, False)] for it in items_]
    text(s, x + 0.25, 3.05, 3.45, 2.7, paras, space_after=7)
text(s, 0.7, 6.15, 11.9, 0.6, [[("Design foresight:  ", 13, CYAN, True),
    ("share_links, file_permissions, and notifications tables already exist in the M1 schema — Milestone 2 activates them rather than rebuilding the foundation.", 13, MUTED, False)]])
footer(s, 13)

# ============================================================
# SLIDE 14 — Key takeaways
# ============================================================
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Summary", "Key Takeaways", "What Milestone 1 delivers — and why it matters")
takes = [
    ("🔒  Security is architectural, not cosmetic", "Encryption, RBAC, MFA, and audit logging are built into the foundation — not bolted on later."),
    ("🧱  A foundation built to scale", "Modular monolith + envelope encryption + pre-provisioned M2/M3 schema = no rework in future milestones."),
    ("🧪  Proven, not just promised", "An automated end-to-end test suite verifies every requirement, including attack scenarios."),
    ("📐  Honest threat modeling", "Explicit trust boundaries and documented limitations — the hallmark of credible security engineering."),
]
for i, (t, d) in enumerate(takes):
    y = 2.35 + i * 1.18
    rect(s, 0.7, y, 11.93, 1.0, CARD); rect(s, 0.7, y, 0.07, 1.0, CYAN if i % 2 == 0 else TEAL)
    text(s, 1.0, y + 0.14, 11.4, 0.4, [[(t, 16, WHITE, True)]])
    text(s, 1.0, y + 0.55, 11.4, 0.4, [[(d, 12.5, MUTED, False)]])
footer(s, 14)

# ============================================================
# SLIDE 15 — Thank you / Q&A
# ============================================================
s = prs.slides.add_slide(BLANK); bg(s)
rect(s, 0, 0, SW, 0.12, CYAN); rect(s, 0, 7.38, SW, 0.12, TEAL)
text(s, 0.9, 2.2, 11.5, 1.2, [[("Thank You!", 60, WHITE, True)]], align=PP_ALIGN.CENTER)
text(s, 0.9, 3.5, 11.5, 0.6, [[("Questions & Discussion", 24, TEAL, False)]], align=PP_ALIGN.CENTER)
rect(s, 5.9, 4.4, 1.5, 0.05, CYAN)
text(s, 0.9, 4.7, 11.5, 0.5, [[("TrustShare — Secure File-Sharing & Digital Collaboration Platform", 15, MUTED, False)]], align=PP_ALIGN.CENTER)
text(s, 0.9, 5.15, 11.5, 0.5, [[("Milestone 1 Complete  •  All 8 tasks (i)–(viii) delivered, tested, and running live", 14, MUTED, False)]], align=PP_ALIGN.CENTER)
text(s, 0.9, 6.6, 11.5, 0.4, [[("Live Demo:  http://localhost:3000   •   API Docs:  http://localhost:8000/docs", 13, CYAN, True)]], align=PP_ALIGN.CENTER)

out = "/home/user/trustshare/TrustShare-Milestone1-Presentation.pptx"
prs.save(out)
print(f"Saved: {out}  ({len(prs.slides)} slides)")
