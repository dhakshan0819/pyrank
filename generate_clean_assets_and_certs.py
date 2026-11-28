#!/usr/bin/env python3
"""
1. Remove backgrounds cleanly from all logos and signatures in /home/neko/prog/cert_logo_signs
   and save transparent PNGs back into /home/neko/prog/cert_logo_signs/.
2. Design 4 original, crisp 2048x1364 certificate templates from scratch in
   /home/neko/prog/spidiverse/frontend/public/ aligned with StudentCertificateView.tsx
   and CertificatesDashboard.tsx.
"""

import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = "/home/neko/prog/cert_logo_signs"
OUT_DIR = "/home/neko/prog/spidiverse/frontend/public"

TARGET_W, TARGET_H = 2048, 1364

FONT_SANS_REG  = "/usr/share/fonts/noto/NotoSans-Regular.ttf"
FONT_SANS_BOLD = "/usr/share/fonts/noto/NotoSans-Bold.ttf"
FONT_SERIF_REG = "/usr/share/fonts/noto/NotoSerif-Regular.ttf"
FONT_SERIF_BOLD = "/usr/share/fonts/noto/NotoSerif-Bold.ttf"
FONT_SERIF_BI  = "/usr/share/fonts/noto/NotoSerif-BoldItalic.ttf"


def fnt(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


# ── Background Removal Helpers ────────────────────────────────────────────────

def extract_srcas_logo(path: str) -> Image.Image:
    """Remove black background from SRCAS_full_Logo.jpeg with color decontamination."""
    arr = np.array(Image.open(path).convert("RGB"), dtype=np.float32)
    max_c = arr.max(axis=2)
    alpha = np.clip((max_c - 12.0) / 34.0, 0.0, 1.0)
    safe_a = np.maximum(alpha, 0.08)[:, :, None]
    clean_rgb = np.where(alpha[:, :, None] > 0.02, arr / safe_a, 0.0)
    clean_rgb = np.clip(clean_rgb, 0, 255)
    rgba = np.dstack([clean_rgb, alpha * 255.0]).astype(np.uint8)
    out = Image.fromarray(rgba, mode="RGBA")
    bbox = out.getbbox()
    return out.crop(bbox) if bbox else out


def extract_club_logo(path: str, recolor_white_to=None) -> Image.Image:
    """
    Remove black background from Prog_club_logo.jpeg.
    Optionally recolor white/gray text to dark navy for light backgrounds.
    """
    arr = np.array(Image.open(path).convert("RGB"), dtype=np.float32)
    max_c = arr.max(axis=2)
    min_c = arr.min(axis=2)
    chroma = max_c - min_c

    alpha = np.clip((max_c - 14.0) / 40.0, 0.0, 1.0)
    safe_a = np.maximum(alpha, 0.1)[:, :, None]
    decontam = np.clip(arr / safe_a, 0, 255)

    if recolor_white_to is not None:
        is_neutral = chroma < 38.0
        decontam[is_neutral] = np.array(recolor_white_to, dtype=np.float32)

    rgba = np.dstack([decontam, alpha * 255.0]).astype(np.uint8)
    out = Image.fromarray(rgba, mode="RGBA")
    bbox = out.getbbox()
    return out.crop(bbox) if bbox else out


def extract_signature(path: str, ink_color=(14, 38, 122)) -> Image.Image:
    """Remove black background from blue-ink signature JPEG -> crisp ink RGBA."""
    arr = np.array(Image.open(path).convert("RGB"), dtype=np.float32)
    sig_strength = np.maximum(arr[:, :, 2], arr.max(axis=2))
    peak = max(float(np.percentile(sig_strength, 99.8)), 40.0)
    alpha = np.clip((sig_strength - 8.0) / (peak * 0.72), 0.0, 1.0)
    alpha = np.power(alpha, 0.85)

    rgb = np.zeros_like(arr)
    rgb[:, :, 0] = ink_color[0]
    rgb[:, :, 1] = ink_color[1]
    rgb[:, :, 2] = ink_color[2]

    rgba = np.dstack([rgb, alpha * 255.0]).astype(np.uint8)
    out = Image.fromarray(rgba, mode="RGBA")
    bbox = out.getbbox()
    return out.crop(bbox) if bbox else out


def paste_centered(canvas: Image.Image, overlay: Image.Image, cx: int, cy: int, max_w: int, max_h: int):
    ow, oh = overlay.size
    scale = min(max_w / ow, max_h / oh)
    nw, nh = max(1, int(round(ow * scale))), max(1, int(round(oh * scale)))
    resized = overlay.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(resized, (cx - nw // 2, cy - nh // 2), resized)


# ── Original Certificate Design Renderer ──────────────────────────────────────

def draw_background_and_frame(accent_primary, accent_secondary, accent_line):
    """
    Create an original, clean institutional certificate canvas (2048x1364)
    with subtle paper shading, geometric corner accents, and crisp double borders.
    """
    # Subtle off-white / cool-ivory gradient background
    y_grid = np.linspace(0, 1, TARGET_H)[:, None]
    x_grid = np.linspace(0, 1, TARGET_W)[None, :]
    # Gentle diagonal sheen
    t = 0.5 * x_grid + 0.5 * y_grid
    r = (252 - t * 6).astype(np.uint8)
    g = (253 - t * 5).astype(np.uint8)
    b = (255 - t * 2).astype(np.uint8)
    bg_arr = np.dstack([r, g, b])
    canvas = Image.fromarray(bg_arr, mode="RGB").convert("RGBA")

    # Subtle geometric watermark bands (very low alpha)
    wm = Image.new("RGBA", (TARGET_W, TARGET_H), (0, 0, 0, 0))
    wm_d = ImageDraw.Draw(wm)
    # Soft diagonal light-blue geometric ribbons
    wm_d.polygon([(0, 0), (620, 0), (0, 460)], fill=(*accent_secondary[:3], 10))
    wm_d.polygon([(TARGET_W, TARGET_H), (TARGET_W - 680, TARGET_H), (TARGET_W, TARGET_H - 500)],
                 fill=(*accent_secondary[:3], 12))
    wm_d.polygon([(TARGET_W, 0), (TARGET_W - 420, 0), (TARGET_W, 340)],
                 fill=(*accent_primary[:3], 8))
    # Subtle center rosette rings
    cx, cy = TARGET_W // 2, 710
    for rad in (220, 310, 400):
        wm_d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad],
                     outline=(*accent_secondary[:3], 14), width=2)
    canvas = Image.alpha_composite(canvas, wm)

    draw = ImageDraw.Draw(canvas)

    NAVY = (11, 27, 68, 255)

    # Outer architectural corner ribbons (deep navy + accent)
    # Top-left corner
    draw.polygon([(0, 0), (340, 0), (0, 260)], fill=NAVY)
    draw.polygon([(0, 260), (340, 0), (385, 0), (0, 295)], fill=accent_secondary)
    draw.polygon([(0, 295), (385, 0), (402, 0), (0, 308)], fill=accent_primary)

    # Bottom-right corner
    draw.polygon([(TARGET_W, TARGET_H), (TARGET_W - 340, TARGET_H), (TARGET_W, TARGET_H - 260)], fill=NAVY)
    draw.polygon([(TARGET_W, TARGET_H - 260), (TARGET_W - 340, TARGET_H),
                  (TARGET_W - 385, TARGET_H), (TARGET_W, TARGET_H - 295)], fill=accent_secondary)
    draw.polygon([(TARGET_W, TARGET_H - 295), (TARGET_W - 385, TARGET_H),
                  (TARGET_W - 402, TARGET_H), (TARGET_W, TARGET_H - 308)], fill=accent_primary)

    # Top-right & bottom-left subtle accents
    draw.polygon([(TARGET_W, 0), (TARGET_W - 190, 0), (TARGET_W, 145)], fill=NAVY)
    draw.polygon([(TARGET_W - 190, 0), (TARGET_W - 215, 0), (TARGET_W, 165), (TARGET_W, 145)], fill=accent_primary)

    draw.polygon([(0, TARGET_H), (190, TARGET_H), (0, TARGET_H - 145)], fill=NAVY)
    draw.polygon([(190, TARGET_H), (215, TARGET_H), (0, TARGET_H - 165), (0, TARGET_H - 145)], fill=accent_primary)

    # Clean double border frame
    draw.rectangle([48, 48, TARGET_W - 48, TARGET_H - 48], outline=NAVY, width=5)
    draw.rectangle([64, 64, TARGET_W - 64, TARGET_H - 64], outline=accent_line, width=2)

    return canvas


def draw_rank_medal(canvas: Image.Image, rank_num: str, suffix: str,
                    metal_outer, metal_mid, metal_dark, ribbon_color):
    """Draw a crisp, layered 3D-style award ribbon & medallion on the left side."""
    draw = ImageDraw.Draw(canvas)
    cx, cy = 250, 585

    # Vertical ribbon tails behind medal
    draw.polygon([(cx - 72, cy + 80), (cx - 12, cy + 80), (cx - 28, cy + 285), (cx - 60, cy + 245), (cx - 96, cy + 275)],
                 fill=ribbon_color)
    draw.polygon([(cx + 12, cy + 80), (cx + 72, cy + 80), (cx + 96, cy + 275), (cx + 60, cy + 245), (cx + 28, cy + 285)],
                 fill=ribbon_color)
    # Top ribbon strip up to frame
    draw.rectangle([cx - 68, 290, cx + 68, cy], fill=ribbon_color)
    draw.line([(cx - 54, 290), (cx - 54, cy)], fill=metal_outer, width=3)
    draw.line([(cx + 54, 290), (cx + 54, cy)], fill=metal_outer, width=3)

    # Outer scalloped ring (24 points)
    pts = []
    for i in range(48):
        ang = math.radians(i * 7.5)
        r = 158 if i % 2 == 0 else 146
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(pts, fill=metal_dark)

    # Beveled metallic rings
    draw.ellipse([cx - 144, cy - 144, cx + 144, cy + 144], fill=metal_outer, outline=metal_dark, width=3)
    draw.ellipse([cx - 130, cy - 130, cx + 130, cy + 130], fill=metal_mid)
    draw.ellipse([cx - 114, cy - 114, cx + 114, cy + 114], fill=(15, 24, 46, 255), outline=metal_outer, width=4)

    # Laurel wreath dots on left and right inside dark face
    for deg in range(-52, 58, 13):
        ang = math.radians(deg)
        for s in (-1, 1):
            lx = cx + s * int(92 * math.cos(ang))
            ly = cy + int(92 * math.sin(ang))
            draw.ellipse([lx - 5, ly - 7, lx + 5, ly + 7], fill=metal_outer)

    # Crown icon above rank number
    draw.polygon([
        (cx - 22, cy - 66), (cx - 26, cy - 88), (cx - 10, cy - 75),
        (cx, cy - 92), (cx + 10, cy - 75), (cx + 26, cy - 88), (cx + 22, cy - 66)
    ], fill=metal_outer)

    # Rank number + suffix + PLACE
    draw.text((cx - 18, cy - 4), rank_num, fill=metal_outer, font=fnt(FONT_SERIF_BOLD, 88), anchor="mm")
    draw.text((cx + 36, cy - 26), suffix, fill=metal_outer, font=fnt(FONT_SERIF_BOLD, 34), anchor="mm")
    draw.text((cx, cy + 62), "PLACE", fill=metal_outer, font=fnt(FONT_SANS_BOLD, 25), anchor="mm")


def build_certificate(
    out_filename: str,
    srcas_logo: Image.Image,
    club_logo: Image.Image,
    sigs: list,
    is_rank: bool = False,
    rank_info: dict = None,
):
    if is_rank and rank_info:
        accent_primary   = rank_info["accent_primary"]
        accent_secondary = rank_info["accent_secondary"]
        accent_line      = rank_info["accent_line"]
    else:
        accent_primary   = (14, 108, 224, 255)   # Cobalt Blue
        accent_secondary = (36, 148, 248, 255)   # Sky Blue
        accent_line      = (14, 108, 224, 255)

    canvas = draw_background_and_frame(accent_primary, accent_secondary, accent_line)
    draw = ImageDraw.Draw(canvas)

    NAVY = (11, 27, 68, 255)
    SLATE = (45, 58, 86, 255)

    # 1. Logos at top (well inside the white area, away from corner triangles)
    paste_centered(canvas, srcas_logo, cx=455, cy=178, max_w=500, max_h=140)
    paste_centered(canvas, club_logo,  cx=1675, cy=178, max_w=360, max_h=145)

    # Thin divider below header logos
    draw.line([(210, 268), (TARGET_W - 210, 268)], fill=(215, 224, 238, 255), width=2)

    # 2. Text center & y-coordinates (exact match to StudentCertificateView / CertificatesDashboard)
    cx = 1080 if is_rank else 1024
    name_underline_y = 682 if is_rank else 652
    of_y = 708 if is_rank else 678
    # Note: deptY in frontend is 748 (rank) / 720 (part) — we leave that row clean!

    # 3. Title & Subtitle
    title_y = 350
    sub_y = 425
    certify_y = 512

    draw.text((cx, title_y), "CERTIFICATE", fill=NAVY, font=fnt(FONT_SANS_BOLD, 82), anchor="mm")

    sub_text = "OF ACHIEVEMENT" if is_rank else "OF PARTICIPATION"
    draw.text((cx, sub_y), sub_text, fill=accent_primary, font=fnt(FONT_SANS_BOLD, 34), anchor="mm")
    # Flanking lines around subtitle
    sub_half_w = 215
    draw.line([(cx - 490, sub_y), (cx - sub_half_w, sub_y)], fill=accent_primary, width=3)
    draw.line([(cx + sub_half_w, sub_y), (cx + 490, sub_y)], fill=accent_primary, width=3)

    draw.text((cx, certify_y), "This is to proudly certify that", fill=SLATE, font=fnt(FONT_SERIF_REG, 30), anchor="mm")

    # 4. Student Name Underline (dynamic name renders just above this line)
    line_half = 470 if is_rank else 510
    draw.line([(cx - line_half, name_underline_y), (cx + line_half, name_underline_y)], fill=NAVY, width=3)

    # 5. "of" above Department Name row
    draw.text((cx, of_y), "of", fill=SLATE, font=fnt(FONT_SERIF_REG, 24), anchor="mm")

    # 6. Body text below Department Name row (deptY is ~720/748, so start body at 825 / 845)
    body_y1 = 838 if is_rank else 815
    body_y2 = body_y1 + 52
    body_y3 = body_y2 + 58
    motto_y = body_y3 + 56

    if is_rank and rank_info:
        # Draw "has secured the  [1st Place]  in PYRANK,"
        line1_prefix = "has secured the "
        place_str = f"{rank_info['num']}{rank_info['suffix']} Place"
        line1_mid = " in "
        pyrank_str = "PYRANK 2026,"

        f_body = fnt(FONT_SERIF_REG, 30)
        f_bold = fnt(FONT_SANS_BOLD, 32)

        # Measure total width to center cleanly
        w1 = draw.textlength(line1_prefix, font=f_body)
        w2 = draw.textlength(place_str, font=f_bold)
        w3 = draw.textlength(line1_mid, font=f_body)
        w4 = draw.textlength(pyrank_str, font=f_bold)
        total_w = w1 + w2 + w3 + w4
        x_cur = cx - total_w / 2

        draw.text((x_cur, body_y1), line1_prefix, fill=SLATE, font=f_body, anchor="lm")
        x_cur += w1
        draw.text((x_cur, body_y1), place_str, fill=accent_primary, font=f_bold, anchor="lm")
        x_cur += w2
        draw.text((x_cur, body_y1), line1_mid, fill=SLATE, font=f_body, anchor="lm")
        x_cur += w3
        draw.text((x_cur, body_y1), pyrank_str, fill=(14, 108, 224, 255), font=f_bold, anchor="lm")

        draw.text((cx, body_y2),
                  "a Python Debugging Competition, organized by the Programming Club of SRCAS.",
                  fill=SLATE, font=f_body, anchor="mm")
        draw.text((cx, body_y3),
                  "Your exceptional analytical skill and debugging mastery set a remarkable standard.",
                  fill=SLATE, font=fnt(FONT_SERIF_REG, 26), anchor="mm")
    else:
        f_body = fnt(FONT_SERIF_REG, 30)
        f_bold = fnt(FONT_SANS_BOLD, 32)
        p1 = "has actively participated in "
        p2 = "PYRANK 2026,"
        w1 = draw.textlength(p1, font=f_body)
        w2 = draw.textlength(p2, font=f_bold)
        x_cur = cx - (w1 + w2) / 2
        draw.text((x_cur, body_y1), p1, fill=SLATE, font=f_body, anchor="lm")
        draw.text((x_cur + w1, body_y1), p2, fill=(14, 108, 224, 255), font=f_bold, anchor="lm")

        draw.text((cx, body_y2),
                  "a Python Debugging Competition, organized by the Programming Club of SRCAS.",
                  fill=SLATE, font=f_body, anchor="mm")
        draw.text((cx, body_y3),
                  "Your enthusiasm, logical thinking, and technical effort are greatly appreciated.",
                  fill=SLATE, font=fnt(FONT_SERIF_REG, 26), anchor="mm")

    # Motto
    draw.text((cx, motto_y), "Keep Coding. Keep Conquering.",
              fill=NAVY, font=fnt(FONT_SERIF_BI, 26), anchor="mm")
    draw.line([(cx - 380, motto_y), (cx - 245, motto_y)], fill=accent_primary, width=2)
    draw.line([(cx + 245, motto_y), (cx + 380, motto_y)], fill=accent_primary, width=2)

    # 7. Left-side Medal for Rank Certificates
    if is_rank and rank_info:
        draw_rank_medal(
            canvas,
            rank_info["num"],
            rank_info["suffix"],
            rank_info["metal_outer"],
            rank_info["metal_mid"],
            rank_info["metal_dark"],
            rank_info["ribbon"],
        )

    # 8. Bottom 3 Real Signatures + Names + Titles
    sig_line_y = 1175
    sig_name_y = 1208
    sig_role_y = 1242
    sig_positions = [455, 1024, 1593]

    f_sig_name = fnt(FONT_SANS_BOLD, 28)
    f_sig_role = fnt(FONT_SANS_REG, 23)

    for (sx, (sig_img, s_name, s_role, mw, mh)) in zip(sig_positions, sigs):
        paste_centered(canvas, sig_img, cx=sx, cy=sig_line_y - 48, max_w=mw, max_h=mh)
        draw.line([(sx - 175, sig_line_y), (sx + 175, sig_line_y)], fill=NAVY, width=3)
        draw.text((sx, sig_name_y), s_name, fill=NAVY, font=f_sig_name, anchor="mm")
        draw.text((sx, sig_role_y), s_role, fill=SLATE, font=f_sig_role, anchor="mm")

    # Save final RGB JPEG
    out_path = os.path.join(OUT_DIR, out_filename)
    canvas.convert("RGB").save(out_path, "JPEG", quality=97)
    print(f"✓ Saved certificate: {out_path}")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # 1. Extract and save transparent PNGs into /home/neko/prog/cert_logo_signs/
    srcas_logo = extract_srcas_logo(os.path.join(ASSETS_DIR, "SRCAS_full_Logo.jpeg"))
    srcas_logo.save(os.path.join(ASSETS_DIR, "SRCAS_full_Logo_transparent.png"))

    club_logo_orig = extract_club_logo(os.path.join(ASSETS_DIR, "Prog_club_logo.jpeg"), recolor_white_to=None)
    club_logo_orig.save(os.path.join(ASSETS_DIR, "Prog_club_logo_transparent.png"))

    club_logo_light = extract_club_logo(os.path.join(ASSETS_DIR, "Prog_club_logo.jpeg"), recolor_white_to=(11, 27, 68))
    club_logo_light.save(os.path.join(ASSETS_DIR, "Prog_club_logo_light_bg.png"))

    sig_sumathi = extract_signature(os.path.join(ASSETS_DIR, "Dr.N.Sumathi.jpeg"))
    sig_sumathi.save(os.path.join(ASSETS_DIR, "Dr.N.Sumathi_transparent.png"))

    sig_praneesh = extract_signature(os.path.join(ASSETS_DIR, "Dr.M.Praneesh.jpeg"))
    sig_praneesh.save(os.path.join(ASSETS_DIR, "Dr.M.Praneesh_transparent.png"))

    sig_manoj = extract_signature(os.path.join(ASSETS_DIR, "Mr.S.Manoj.jpeg"))
    sig_manoj.save(os.path.join(ASSETS_DIR, "Mr.S.Manoj_transparent.png"))

    print("✓ Saved all background-removed PNGs in /home/neko/prog/cert_logo_signs/")

    sigs = [
        (sig_sumathi,  "Dr. N. Sumathi",  "Staff Coordinator", 230, 105),
        (sig_praneesh, "Dr. M. Praneesh", "Staff Coordinator", 250, 120),
        (sig_manoj,    "Mr. S. Manoj",    "Staff Coordinator", 260, 100),
    ]

    # 2. Build all 4 original certificate templates
    build_certificate("certificate_template.jpg", srcas_logo, club_logo_light, sigs, is_rank=False)

    build_certificate(
        "certificate_rank1_template.jpg", srcas_logo, club_logo_light, sigs, is_rank=True,
        rank_info={
            "num": "1", "suffix": "st",
            "accent_primary": (196, 146, 28, 255),
            "accent_secondary": (14, 108, 224, 255),
            "accent_line": (196, 146, 28, 255),
            "metal_outer": (235, 190, 72, 255),
            "metal_mid": (196, 146, 28, 255),
            "metal_dark": (132, 92, 12, 255),
            "ribbon": (16, 68, 158, 255),
        }
    )

    build_certificate(
        "certificate_rank2_template.jpg", srcas_logo, club_logo_light, sigs, is_rank=True,
        rank_info={
            "num": "2", "suffix": "nd",
            "accent_primary": (108, 122, 144, 255),
            "accent_secondary": (14, 108, 224, 255),
            "accent_line": (130, 144, 165, 255),
            "metal_outer": (222, 228, 236, 255),
            "metal_mid": (172, 182, 196, 255),
            "metal_dark": (105, 115, 130, 255),
            "ribbon": (16, 68, 158, 255),
        }
    )

    build_certificate(
        "certificate_rank3_template.jpg", srcas_logo, club_logo_light, sigs, is_rank=True,
        rank_info={
            "num": "3", "suffix": "rd",
            "accent_primary": (168, 102, 46, 255),
            "accent_secondary": (14, 108, 224, 255),
            "accent_line": (168, 102, 46, 255),
            "metal_outer": (224, 156, 94, 255),
            "metal_mid": (180, 110, 52, 255),
            "metal_dark": (118, 66, 26, 255),
            "ribbon": (16, 68, 158, 255),
        }
    )


if __name__ == "__main__":
    main()
