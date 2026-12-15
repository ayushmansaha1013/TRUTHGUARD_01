#!/usr/bin/env python3
"""Generate TrustShare Milestone 2 presentation (PPTX)."""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

NAVY  = RGBColor(0x0B, 0x1D, 0x3A)
NAVY2 = RGBColor(0x10, 0x2A, 0x52)
CYAN  = RGBColor(0x22, 0xD3, 0xEE)
TEAL  = RGBColor(0x2D, 0xD4, 0xBF)
WHITE = RGBColor(0xF1, 0xF5, 0xF9)
MUTED = RGBColor(0x94, 0xA3, 0xB8)
CARD  = RGBColor(0x13, 0x2F, 0x5C)
GOLD  = RGBColor(0xFB, 0xBF, 0x24)
GREEN = RGBColor(0x34, 0xD3, 0x99)

prs = Presentation()
prs.slide_width  = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = 13.333, 7.5
TOTAL = 12

def bg(slide, color=NAVY):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color

def rect(slide, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = color
    s.line.fill.background()
    s.shadow.inherit = False
    return s

def text(slide, x, y, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, space_after=6, line_spacing=1.05):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    for i, para in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.space_after = Pt(space_after); p.line_spacing = line_spacing
        for txt, size, color, bold in para:
            r = p.add_run(); r.text = txt
            r.font.size = Pt(size); r.font.color.rgb = color; r.font.bold = bold; r.font.name = "Calibri"
    return tb

def header(slide, kicker, title, subtitle=None):
    rect(slide, 0, 0, SW, 0.12, CYAN)
    text(slide, 0.7, 0.35, 11.9, 0.4, [[(kicker.upper(), 13, CYAN, True)]])
    text(slide, 0.7, 0.72, 11.9, 0.8, [[(title, 34, WHITE, True)]])
    if subtitle:
        text(slide, 0.7, 1.42, 11.9, 0.5, [[(subtitle, 15, MUTED, False)]])
    rect(slide, 0.7, 1.95 if subtitle else 1.5, 1.6, 0.045, TEAL)

def footer(slide, n):
    text(slide, 0.7, 7.08, 8, 0.3, [[("TrustShare — Encryption & Secure Sharing  •  Milestone 2 (Weeks 3–4)", 10, MUTED, False)]])
    text(slide, 11.9, 7.08, 0.75, 0.3, [[(f"{n:02d} / {TOTAL:02d}", 10, MUTED, False)]], align=PP_ALIGN.RIGHT)

def card(slide, x, y, w, h, title, body_lines, accent=CYAN, title_size=16, body_size=12.5):
    rect(slide, x, y, w, h, CARD); rect(slide, x, y, 0.07, h, accent)
    paras = [[(title, title_size, WHITE, True)]]
    for ln in body_lines:
        paras.append([("•  ", body_size, accent, True), (ln, body_size, MUTED, False)])
    text(slide, x + 0.25, y + 0.16, w - 0.45, h - 0.3, paras, space_after=4)

def chip(slide, x, y, w, label, value, accent=CYAN):
    rect(slide, x, y, w, 1.05, CARD); rect(slide, x, y, w, 0.06, accent)
    text(slide, x, y + 0.18, w, 0.35, [[(label, 11, MUTED, True)]], align=PP_ALIGN.CENTER)
    text(slide, x, y + 0.5, w, 0.45, [[(value, 19, WHITE, True)]], align=PP_ALIGN.CENTER)

def add_table(slide, x, y, w, rows, col_widths, font=12, header_font=12.5):
    nrows, ncols = len(rows), len(rows[0])
    tbl = slide.shapes.add_table(nrows, ncols, Inches(x), Inches(y), Inches(w), Inches(0.44 * nrows)).table
    for j, cw in enumerate(col_widths):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = tbl.cell(i, j); cell.text = ""
            cell.margin_left = Inches(0.12); cell.margin_right = Inches(0.08)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            r = cell.text_frame.paragraphs[0].add_run(); r.text = str(val); r.font.name = "Calibri"
            cell.fill.solid()
            if i == 0:
                cell.fill.fore_color.rgb = NAVY2; r.font.size = Pt(header_font); r.font.bold = True; r.font.color.rgb = CYAN
            else:
                cell.fill.fore_color.rgb = CARD if i % 2 else NAVY2; r.font.size = Pt(font); r.font.color.rgb = WHITE

# 1. Title
s = prs.slides.add_slide(BLANK); bg(s)
rect(s, 0, 0, SW, 0.12, CYAN); rect(s, 0, 7.38, SW, 0.12, TEAL)
text(s, 0.9, 1.45, 10.5, 0.5, [[("MILESTONE 2 • WEEKS 3–4", 14, CYAN, True)]])
text(s, 0.9, 1.95, 11.0, 1.5, [[("TrustShare", 70, WHITE, True)]])
text(s, 0.9, 3.25, 11.0, 0.8, [[("Encryption, Cloud Storage & Secure Sharing", 24, TEAL, False)]])
rect(s, 0.9, 4.25, 2.2, 0.05, CYAN)
text(s, 0.9, 4.5, 11.0, 0.9, [[("Live cloud-backed encrypted file vault with AWS S3, temporary expiring share links, per-file ACLs, and zero-reencryption Master Key rotation.", 15, MUTED, False)]])
chip(s, 0.9, 5.65, 2.6, "TASKS COMPLETED", "8 / 8  (i)–(viii)", CYAN)
chip(s, 3.75, 5.65, 2.6, "CLOUD BACKEND", "Render + PostgreSQL", TEAL)
chip(s, 6.6, 5.65, 2.6, "CLOUD STORAGE", "AWS S3 (boto3)", GOLD)
chip(s, 9.45, 5.65, 2.6, "ENCRYPTION", "AES-256-GCM", GREEN)

# 2. Milestone 2 Overview
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Scope", "Milestone 2: All 8 Tasks Delivered", "Building cloud storage, sharing, and key management on top of Milestone 1")
rows = [
    ["Task", "Deliverable", "Status"],
    ["(i) AES-256 server-side encryption", "64 KiB chunked AES-256-GCM envelope encryption", "✅ Complete"],
    ["(ii) Integrate secure cloud storage", "AWS S3 adapter (boto3) + Render live backend", "✅ Complete"],
    ["(iii) Encrypted file retrieval", "Streaming ciphertext fetch from S3 / local vault", "✅ Complete"],
    ["(iv) Build secure sharing system", "High-entropy token links + /share/[token] page", "✅ Complete"],
    ["(v) Access permissions & ACLs", "Per-user view / download / edit grants", "✅ Complete"],
    ["(vi) Temporary link expiration", "expires_in_hours, max_downloads, password, revoke", "✅ Complete"],
    ["(vii) Encryption key management", "KEK status + zero-reencryption KEK rotation", "✅ Complete"],
    ["(viii) Secure file decryption", "GCM auth tag verification + SHA-256 integrity", "✅ Complete"],
]
add_table(s, 0.7, 2.25, 11.93, rows, [4.2, 5.93, 1.8], font=12)
footer(s, 2)

# 3. Cloud Architecture
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Task (ii) — Cloud Architecture", "Live Cloud Deployment Architecture", "Frontend + Render Cloud Backend + PostgreSQL + AWS S3")
boxes = [
    ("🌐  Frontend", "Next.js 15 + TypeScript\nlocalhost:3000\nProxies /api/* to Render", CYAN),
    ("⚙  Render Backend", "FastAPI (Python)\ntrustshare-api-304i.onrender.com\nJWT + RBAC + AES-256-GCM", TEAL),
    ("🗄  Render PostgreSQL", "Users, File Metadata\nWrapped DEKs, ShareLinks\nFilePermissions (ACLs)", GOLD),
    ("☁  AWS S3 Bucket", "ap-southeast-1\nEncrypted Ciphertext Blobs\nZero Plaintext in Cloud", GREEN),
]
for i, (t, d, c) in enumerate(boxes):
    x = 0.7 + i * 3.1
    rect(s, x, 2.6, 2.8, 2.3, CARD); rect(s, x, 2.6, 2.8, 0.07, c)
    text(s, x + 0.2, 2.85, 2.4, 0.45, [[(t, 15, WHITE, True)]])
    text(s, x + 0.2, 3.4, 2.4, 1.3, [[(d, 12, MUTED, False)]])
    if i < 3:
        text(s, x + 2.8, 3.55, 0.3, 0.4, [[("▶", 18, CYAN, True)]], align=PP_ALIGN.CENTER)
card(s, 0.7, 5.2, 11.93, 1.5, "Why This Matters", [
    "Pluggable storage adapter: switch between STORAGE_BACKEND=local and STORAGE_BACKEND=s3 via .env",
    "Even if an S3 bucket is compromised, attackers only see AES-256-GCM ciphertext without the wrapped DEKs",
], accent=CYAN)
footer(s, 3)

# 4. Tasks (i), (iii), (viii) — Encryption & Decryption
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Tasks (i), (iii), (viii)", "AES-256-GCM Encryption, Retrieval & Decryption", "End-to-end streaming pipeline with zero plaintext on disk or S3")
steps = [
    ("1. Upload & Validate", "Sanitize filename, check extension & magic bytes, enforce quota"),
    ("2. Envelope Encrypt", "Generate unique 256-bit DEK; encrypt in 64 KiB AES-256-GCM chunks"),
    ("3. Store in AWS S3", "Upload ciphertext blob to S3; store wrapped DEK + SHA-256 in DB"),
    ("4. Retrieve & Decrypt", "Stream chunks from S3, unwrap DEK, verify GCM tag & decrypt on the fly"),
]
for i, (t, d) in enumerate(steps):
    x = 0.7 + i * 3.08
    rect(s, x, 2.4, 2.88, 2.2, CARD); rect(s, x, 2.4, 2.88, 0.06, CYAN if i % 2 == 0 else TEAL)
    text(s, x + 0.2, 2.65, 2.48, 0.45, [[(t, 15, WHITE, True)]])
    text(s, x + 0.2, 3.2, 2.48, 1.2, [[(d, 12, MUTED, False)]])
card(s, 0.7, 4.9, 5.8, 1.8, "🔐  Security Guarantees", [
    "Per-chunk nonce + AAD prevents chunk reordering/truncation",
    "GCM authentication tag detects any ciphertext tampering",
    "Constant 64 KiB memory footprint for large files",
], accent=GREEN)
card(s, 6.8, 4.9, 5.83, 1.8, "☁  Cloud Storage Integration", [
    "boto3 S3 client with ServerSideEncryption=AES256",
    "Supports AWS S3, MinIO, Cloudflare R2, Backblaze B2",
    "Clean fallback to Local Vault when STORAGE_BACKEND=local",
], accent=GOLD)
footer(s, 4)

# 5. Task (iv) & (vi) — Secure Sharing & Temporary Link Expiration
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Tasks (iv) & (vi)", "Secure Sharing & Temporary Link Expiration", "Controlled external sharing with token hashing, expiry, and password gates")
card(s, 0.7, 2.35, 5.8, 2.3, "🔗  High-Entropy Share Links", [
    "POST /api/v1/shares/links generates 256-bit URL-safe token",
    "Raw token is NEVER stored — only its SHA-256 hash in DB",
    "Public /share/[token] page requires no login",
    "Instant revocation via DELETE /api/v1/shares/links/{id}",
], accent=CYAN)
card(s, 6.8, 2.35, 5.83, 2.3, "⏳  Expiration & Access Controls", [
    "expires_in_hours: automatic HTTP 410 Gone after expiry",
    "max_downloads: enforces strict download count cap",
    "Optional password: bcrypt-hashed, checked before decryption",
    "download_count tracked in real time on every retrieval",
], accent=TEAL)
card(s, 0.7, 4.9, 11.93, 1.75, "Public Share Flow (/share/[token])", [
    "1. User opens link → GET /api/v1/shares/public/{token} checks revoked / expired / download limit",
    "2. If password-protected, prompts user → GET /api/v1/shares/public/{token}/download verifies password & streams decrypted file",
], accent=GOLD)
footer(s, 5)

# 6. Task (v) — Access Permissions & ACLs
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Task (v) — Access Control", "Per-File Access Permissions (ACLs)", "Fine-grained authorization beyond global RBAC roles")
rows = [
    ["Permission Level", "Who Can Grant", "Allowed Actions"],
    ["view", "File Owner or Admin", "View file metadata & version history"],
    ["download", "File Owner or Admin", "View metadata + stream-decrypt & download file"],
    ["edit", "File Owner or Admin", "View, download, and upload new file versions"],
]
add_table(s, 0.7, 2.4, 11.93, rows, [2.5, 3.0, 6.43], font=13)
card(s, 0.7, 4.55, 11.93, 2.0, "ACL Endpoints Implemented", [
    "POST /api/v1/shares/permissions — Grant or update permission for a target user by email (with optional expiry)",
    "GET /api/v1/shares/permissions/{file_id} — List all active user grants on a file",
    "DELETE /api/v1/shares/permissions/{permission_id} — Revoke access immediately",
], accent=CYAN)
footer(s, 6)

# 7. Task (vii) — Encryption Key Management
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Task (vii) — Key Management", "Encryption Key Management & KEK Rotation", "Zero-reencryption Master Key rotation via envelope encryption")
card(s, 0.7, 2.35, 5.8, 2.5, "🗝  Envelope Key Hierarchy", [
    "Master KEK (256-bit) wraps every File Version's DEK",
    "Each File Version has its own unique 256-bit DEK",
    "Wrapped DEKs stored in PostgreSQL; blobs stay in S3",
    "GET /api/v1/keys/status shows algorithm, KEK version, DEK count, backend",
], accent=CYAN)
card(s, 6.8, 2.35, 5.83, 2.5, "🔄  Zero-Reencryption KEK Rotation", [
    "POST /api/v1/keys/rotate (Admin only)",
    "Unwraps each 32-byte DEK with old KEK → re-wraps with new KEK",
    "Completes in milliseconds — S3 blobs are NOT touched",
    "Dashboard UI: /dashboard/keys with 1-click rotation",
], accent=GREEN)
chip(s, 0.7, 5.2, 3.8, "ACTIVE ALGORITHM", "AES-256-GCM", CYAN)
chip(s, 4.75, 5.2, 3.8, "KEY ROTATION TIME", "< 100 ms (DB only)", TEAL)
chip(s, 8.8, 5.2, 3.83, "S3 RE-ENCRYPTION", "0 Bytes Needed", GOLD)
footer(s, 7)

# 8. Live Demo Plan
s = prs.slides.add_slide(BLANK); bg(s)
header(s, "Live Demo", "What We Will Show Live Today", "End-to-end verification on Render + AWS S3 + Local Frontend")
rows = [
    ["Step", "Where", "What It Proves"],
    ["1. Upload encrypted file", "localhost:3000/dashboard", "Task (i): AES-256-GCM server-side encryption"],
    ["2. Inspect S3 bucket", "AWS S3 Console", "Task (ii): Cloud storage with unreadable ciphertext"],
    ["3. Download file", "localhost:3000/dashboard", "Tasks (iii) & (viii): S3 retrieval + GCM decryption"],
    ["4. Share & ACLs", "trustshare-api-304i.onrender.com/docs", "Tasks (iv), (v), (vi): Links, ACLs, expiry, password"],
    ["5. Rotate Master KEK", "localhost:3000/dashboard/keys", "Task (vii): Key management & KEK rotation"],
]
add_table(s, 0.7, 2.35, 11.93, rows, [2.8, 4.3, 4.83], font=12.5)
footer(s, 8)

# 9. Thank You
s = prs.slides.add_slide(BLANK); bg(s)
rect(s, 0, 0, SW, 0.12, CYAN); rect(s, 0, 7.38, SW, 0.12, TEAL)
text(s, 0.9, 2.2, 11.5, 1.2, [[("Thank You!", 60, WHITE, True)]], align=PP_ALIGN.CENTER)
text(s, 0.9, 3.5, 11.5, 0.6, [[("Questions & Live Demo", 24, TEAL, False)]], align=PP_ALIGN.CENTER)
rect(s, 5.9, 4.4, 1.5, 0.05, CYAN)
text(s, 0.9, 4.7, 11.5, 0.5, [[("TrustShare — Milestone 2: Encryption, Cloud Storage & Secure Sharing", 15, MUTED, False)]], align=PP_ALIGN.CENTER)
text(s, 0.9, 5.3, 11.5, 0.4, [[("Live API: https://trustshare-api-304i.onrender.com/docs", 13, CYAN, True)]], align=PP_ALIGN.CENTER)

out = "/home/user/trustshare/TrustShare-Milestone2-Presentation.pptx"
prs.save(out)
print(f"Saved: {out} ({len(prs.slides)} slides)")
