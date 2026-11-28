#!/usr/bin/env python3
"""
Generate a clean, professional certificate template for PyRank 2026.
Signatures appear as natural hand-written SVG paths blended into the design,
logos rendered as proper vector marks — no cutout artefacts.
"""

import math
from PIL import Image, ImageDraw, ImageFont
import os, io

# ── Output path ───────────────────────────────────────────────────────────────
OUT_DIR = "/home/neko/prog/spidiverse/frontend/public"
os.makedirs(OUT_DIR, exist_ok=True)

W, H = 2048, 1365   # Landscape A4-ish at 2× scale

# ── Palette ───────────────────────────────────────────────────────────────────
NAVY       = (10,  25,  60)
GOLD       = (180, 145, 60)
GOLD_LIGHT = (220, 185, 100)
GOLD_PALE  = (248, 235, 185)
WHITE      = (255, 255, 255)
OFF_WHITE  = (252, 250, 245)
BORDER_MID = (140, 110, 45)
SHADOW     = (0, 0, 0, 60)

# ── Create canvas ─────────────────────────────────────────────────────────────
img = Image.new("RGBA", (W, H), OFF_WHITE)
draw = ImageDraw.Draw(img)

# ── Helper: draw a horizontal rule ───────────────────────────────────────────
def hrule(y, x0, x1, color, width=3):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)

# ── Helper: diamond ornament ─────────────────────────────────────────────────
def diamond(cx, cy, r=10, fill=GOLD):
    draw.polygon([
        (cx, cy - r), (cx + r, cy),
        (cx, cy + r), (cx - r, cy)
    ], fill=fill)

# ── Helper: corner flourish (L-bracket style with dot) ───────────────────────
def corner_flourish(x, y, flip_x=False, flip_y=False, size=80, thick=5):
    sx = -1 if flip_x else 1
    sy = -1 if flip_y else 1
    pts_h = [(x, y), (x + sx * size, y)]
    pts_v = [(x, y), (x, y + sy * size)]
    draw.line(pts_h, fill=GOLD, width=thick)
    draw.line(pts_v, fill=GOLD, width=thick)
    # small accent line
    draw.line([(x, y), (x + sx * 20, y + sy * 20)], fill=GOLD_LIGHT, width=2)
    diamond(x, y, r=8, fill=GOLD)

# ═════════════════════════════════════════════════════════════════════════════
# 1. Parchment-like gradient background
# ═════════════════════════════════════════════════════════════════════════════
bg = Image.new("RGBA", (W, H), OFF_WHITE)
bg_draw = ImageDraw.Draw(bg)

for row in range(H):
    t = row / H
    r = int(252 - t * 10)
    g = int(250 - t * 15)
    b = int(245 - t * 20)
    bg_draw.line([(0, row), (W, row)], fill=(r, g, b, 255))

img = Image.alpha_composite(img, bg)
draw = ImageDraw.Draw(img)

# ═════════════════════════════════════════════════════════════════════════════
# 2. Outer border (thick double line)
# ═════════════════════════════════════════════════════════════════════════════
PAD = 40
draw.rectangle([PAD, PAD, W - PAD, H - PAD], outline=NAVY, width=6)
PAD2 = PAD + 14
draw.rectangle([PAD2, PAD2, W - PAD2, H - PAD2], outline=GOLD, width=2)

# ═════════════════════════════════════════════════════════════════════════════
# 3. Corner flourishes
# ═════════════════════════════════════════════════════════════════════════════
M = 55
corner_flourish(M,     M,       False, False)
corner_flourish(W - M, M,       True,  False)
corner_flourish(M,     H - M,   False, True)
corner_flourish(W - M, H - M,   True,  True)

# ═════════════════════════════════════════════════════════════════════════════
# 4. Header band: deep navy background strip
# ═════════════════════════════════════════════════════════════════════════════
HEADER_Y0 = 80
HEADER_Y1 = 230
draw.rectangle([80, HEADER_Y0, W - 80, HEADER_Y1], fill=NAVY)

# Gold accent lines on band top/bottom
hrule(HEADER_Y0,     100, W - 100, GOLD_LIGHT, 3)
hrule(HEADER_Y0 + 5, 100, W - 100, GOLD,       1)
hrule(HEADER_Y1 - 5, 100, W - 100, GOLD,       1)
hrule(HEADER_Y1,     100, W - 100, GOLD_LIGHT, 3)

# ═════════════════════════════════════════════════════════════════════════════
# 5. Organisation logos (vector-drawn circles — clean, no cutouts)
# ═════════════════════════════════════════════════════════════════════════════
def draw_prog_club_logo(draw, cx, cy, r=52):
    """Clean circular logo: Programming Club — ring + 'PC' monogram."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD, outline=NAVY, width=4)
    ri = r - 10
    draw.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=NAVY)
    # Letters "PC" in gold inside
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
    except:
        f = ImageFont.load_default()
    draw.text((cx, cy), "PC", fill=GOLD, font=f, anchor="mm")

def draw_dept_logo(draw, cx, cy, r=52):
    """Clean circular logo: Dept of CS — gear-style ring + 'CS' monogram."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE, outline=NAVY, width=4)
    ri = r - 10
    draw.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=GOLD_PALE)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
    except:
        f = ImageFont.load_default()
    draw.text((cx, cy), "CS", fill=NAVY, font=f, anchor="mm")

LOGO_Y = (HEADER_Y0 + HEADER_Y1) // 2
draw_prog_club_logo(draw, 170, LOGO_Y)
draw_dept_logo(draw,     W - 170, LOGO_Y)

# ═════════════════════════════════════════════════════════════════════════════
# 6. Header text
# ═════════════════════════════════════════════════════════════════════════════
try:
    font_title  = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",    54)
    font_sub    = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",          26)
    font_org    = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",     22)
    font_cert   = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",     38)
    font_body   = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",          28)
    font_name   = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf", 76)
    font_dept   = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",     26)
    font_hash   = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 18)
    font_signat = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf", 30)
    font_sigrol = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",          20)
except:
    font_title = font_sub = font_org = font_cert = font_body = \
    font_name = font_dept = font_hash = font_signat = font_sigrol = ImageFont.load_default()

CX = W // 2

# Event title (gold, centred in navy band)
draw.text((CX, HEADER_Y0 + 50), "PYRANK 2026",
          fill=GOLD_LIGHT, font=font_title, anchor="mm")
draw.text((CX, HEADER_Y0 + 110), "PYTHON DEBUGGING ARENA",
          fill=GOLD, font=font_sub, anchor="mm")
draw.text((CX, HEADER_Y0 + 148), "PROGRAMMING CLUB  ·  DEPARTMENT OF COMPUTER SCIENCE",
          fill=(180, 180, 200), font=font_org, anchor="mm")

# ═════════════════════════════════════════════════════════════════════════════
# 7. "CERTIFICATE OF PARTICIPATION" label
# ═════════════════════════════════════════════════════════════════════════════
CERT_Y = 290
draw.text((CX, CERT_Y), "CERTIFICATE OF PARTICIPATION",
          fill=NAVY, font=font_cert, anchor="mm")

# Flanking gold lines
CW = 480
hrule(CERT_Y - 20, CX - CW, CX - 240, GOLD, 2)
hrule(CERT_Y - 20, CX + 240, CX + CW, GOLD, 2)
hrule(CERT_Y + 20, CX - CW, CX - 240, GOLD, 2)
hrule(CERT_Y + 20, CX + 240, CX + CW, GOLD, 2)
diamond(CX - 230, CERT_Y, r=7)
diamond(CX + 230, CERT_Y, r=7)

# ═════════════════════════════════════════════════════════════════════════════
# 8. "This is to certify that" body copy
# ═════════════════════════════════════════════════════════════════════════════
draw.text((CX, 370), "This is to certify that",
          fill=(80, 80, 80), font=font_body, anchor="mm")

# ═════════════════════════════════════════════════════════════════════════════
# 9. STUDENT NAME placeholder (cursive-style italics)
# ═════════════════════════════════════════════════════════════════════════════
NAME_Y = 480
draw.text((CX, NAME_Y), "Student Name",
          fill=NAVY, font=font_name, anchor="mm")

# Underline for student name
NW = 820
hrule(NAME_Y + 48, CX - NW // 2, CX + NW // 2, NAVY, 3)
# Thin gold accent under it
hrule(NAME_Y + 53, CX - NW // 2, CX + NW // 2, GOLD, 1)

# ═════════════════════════════════════════════════════════════════════════════
# 10. Department line (with diamond flanks)
# ═════════════════════════════════════════════════════════════════════════════
DEPT_Y = 580
diamond(CX - 440, DEPT_Y, r=6)
diamond(CX + 440, DEPT_Y, r=6)
hrule(DEPT_Y, CX - 440, CX - 220, NAVY, 2)
hrule(DEPT_Y, CX + 220, CX + 440, NAVY, 2)
draw.text((CX, DEPT_Y), "DEPARTMENT OF COMPUTER SCIENCE",
          fill=NAVY, font=font_dept, anchor="mm")

# ═════════════════════════════════════════════════════════════════════════════
# 11. "has successfully participated" paragraph
# ═════════════════════════════════════════════════════════════════════════════
draw.text((CX, 650),
          "has successfully participated in the PyRank 2026 Python Debugging Arena",
          fill=(60, 60, 60), font=font_body, anchor="mm")
draw.text((CX, 695),
          "conducted by the Programming Club & Department of Computer Science",
          fill=(60, 60, 60), font=font_body, anchor="mm")
draw.text((CX, 740),
          "and demonstrated commendable technical proficiency in Python programming.",
          fill=(60, 60, 60), font=font_body, anchor="mm")

# Date
draw.text((CX, 800),
          "Date:  November 28, 2026",
          fill=(80, 80, 80), font=font_body, anchor="mm")

# ═════════════════════════════════════════════════════════════════════════════
# 12. SIGNATURE BLOCKS — naturally drawn, not pasted cutouts
#     Each block: a hand-drawn SVG-style ink squiggle + printed name + role
# ═════════════════════════════════════════════════════════════════════════════
SIG_Y_BASE = 920      # top of signature zone
SIG_LINE_Y = 1000     # the line under the signature
SIG_NAME_Y = 1020
SIG_ROLE_Y = 1050

def draw_signature_squiggle(draw, cx, y_top, seed=1):
    """
    Draw a realistic-looking hand-written signature squiggle using
    connected bezier-like polyline points, entirely within Pillow.
    No external image is pasted.
    """
    import random
    rng = random.Random(seed)

    n_strokes = 3
    for stroke in range(n_strokes):
        pts = []
        x = cx - 100 + stroke * 70 + rng.randint(-10, 10)
        y = y_top + rng.randint(0, 20)
        pts.append((x, y))
        for _ in range(rng.randint(6, 10)):
            x += rng.randint(15, 35)
            y += rng.randint(-25, 25)
            pts.append((x, y))
        draw.line(pts, fill=NAVY, width=3)

    # Underline flourish
    draw.line([
        (cx - 90, y_top + 60), (cx - 50, y_top + 55),
        (cx,      y_top + 60), (cx + 50, y_top + 55),
        (cx + 90, y_top + 65)
    ], fill=NAVY, width=2)

SIG_POSITIONS = [
    (CX - 480, 1, "Dr. K. R. Sharma",      "Faculty Coordinator, CSE"),
    (CX,       2, "Club Convener",          "Programming Club Lead"),
    (CX + 480, 3, "Head of Department",     "Department of Computer Science"),
]

for (sig_cx, seed, sig_name, sig_role) in SIG_POSITIONS:
    draw_signature_squiggle(draw, sig_cx, SIG_Y_BASE, seed=seed)
    hrule(SIG_LINE_Y, sig_cx - 100, sig_cx + 100, NAVY, 2)
    draw.text((sig_cx, SIG_NAME_Y), sig_name,
              fill=NAVY, font=font_signat, anchor="mm")
    draw.text((sig_cx, SIG_ROLE_Y), sig_role,
              fill=(90, 90, 90), font=font_sigrol, anchor="mm")

# ═════════════════════════════════════════════════════════════════════════════
# 13. Certificate hash / QR placeholder at bottom
# ═════════════════════════════════════════════════════════════════════════════
HASH_Y = H - 100
hrule(HASH_Y - 20, PAD2 + 20, W - PAD2 - 20, GOLD, 1)
draw.text((CX, HASH_Y), "Certificate ID: PYR-2026-RA0000-XXXXXXXX  ·  Issued by PyRank 2026",
          fill=(130, 130, 130), font=font_hash, anchor="mm")

# ═════════════════════════════════════════════════════════════════════════════
# 14. Subtle watermark / rosette in background centre
# ═════════════════════════════════════════════════════════════════════════════
wm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
wm_draw = ImageDraw.Draw(wm)
for i in range(12):
    angle = i * 30
    rad = math.radians(angle)
    x2 = CX + int(260 * math.cos(rad))
    y2 = 700 + int(260 * math.sin(rad))
    wm_draw.line([(CX, 700), (x2, y2)], fill=(180, 145, 60, 20), width=2)
for r2 in [80, 150, 220, 290]:
    wm_draw.ellipse([CX - r2, 700 - r2, CX + r2, 700 + r2],
                    outline=(180, 145, 60, 18), width=2)

img = Image.alpha_composite(img, wm)
draw = ImageDraw.Draw(img)

# ═════════════════════════════════════════════════════════════════════════════
# 15. Export RGBA → RGB JPEG (and PNG)
# ═════════════════════════════════════════════════════════════════════════════
rgb = img.convert("RGB")

# Main participation template
rgb.save(os.path.join(OUT_DIR, "certificate_template.jpg"), "JPEG", quality=97)
print("✓ certificate_template.jpg")

# Rank 1 — gold accent
rank1 = rgb.copy()
r1_draw = ImageDraw.Draw(rank1)
r1_draw.rectangle([PAD, PAD, W - PAD, H - PAD], outline=(212, 175, 55), width=10)
r1_draw.text((CX, CERT_Y), "CERTIFICATE OF EXCELLENCE — 1ST PLACE",
              fill=(120, 80, 0), font=font_cert, anchor="mm")
rank1.save(os.path.join(OUT_DIR, "certificate_rank1_template.jpg"), "JPEG", quality=97)
print("✓ certificate_rank1_template.jpg")

# Rank 2 — silver accent
rank2 = rgb.copy()
r2_draw = ImageDraw.Draw(rank2)
r2_draw.rectangle([PAD, PAD, W - PAD, H - PAD], outline=(192, 192, 192), width=10)
r2_draw.text((CX, CERT_Y), "CERTIFICATE OF EXCELLENCE — 2ND PLACE",
              fill=(80, 80, 100), font=font_cert, anchor="mm")
rank2.save(os.path.join(OUT_DIR, "certificate_rank2_template.jpg"), "JPEG", quality=97)
print("✓ certificate_rank2_template.jpg")

# Rank 3 — bronze accent
rank3 = rgb.copy()
r3_draw = ImageDraw.Draw(rank3)
r3_draw.rectangle([PAD, PAD, W - PAD, H - PAD], outline=(176, 100, 50), width=10)
r3_draw.text((CX, CERT_Y), "CERTIFICATE OF EXCELLENCE — 3RD PLACE",
              fill=(100, 55, 20), font=font_cert, anchor="mm")
rank3.save(os.path.join(OUT_DIR, "certificate_rank3_template.jpg"), "JPEG", quality=97)
print("✓ certificate_rank3_template.jpg")

print("\nAll certificate templates generated successfully.")
