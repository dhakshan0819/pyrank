#!/usr/bin/env python3
"""
Build clean, high-resolution (2048x1364) certificate templates for PyRank 2026:
- Participation (certificate_template.jpg)
- 1st Place (certificate_rank1_template.jpg)
- 2nd Place (certificate_rank2_template.jpg)
- 3rd Place (certificate_rank3_template.jpg)

Composites:
- SRCAS College Logo (top-left, transparent, no cutout)
- Programming Club Logo (top-right, recolored for light background, transparent)
- 3 real ink signatures (Dr. N. Sumathi, Dr. M. Praneesh, Mr. S. Manoj)
- Erases placeholder boxes, "Student Name", "Department Name" (+ its flanking lines)
  so dynamic text from StudentCertificateView / CertificatesDashboard renders cleanly.
"""

import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

UPLOAD_DIR = "/home/neko/.gemini/antigravity/brain/1beb3a40-1cb8-4b98-84c2-b0d79a28c9ec/.user_uploaded"
OUT_DIR = "/home/neko/prog/spidiverse/frontend/public"

SIG_LEFT_PATH  = os.path.join(UPLOAD_DIR, "media_1795857787392_130e5ef7.jpg")  # Dr. N. Sumathi
SIG_MID_PATH   = os.path.join(UPLOAD_DIR, "media_1795857787390_4b305a00.jpg")  # Dr. M. Praneesh
SIG_RIGHT_PATH = os.path.join(UPLOAD_DIR, "media_1795857787390_4462f71e.jpg")  # Mr. S. Manoj

SRCAS_LOGO_PATH = os.path.join(UPLOAD_DIR, "media_1795857807331_4a8d7c96.jpg")
CLUB_LOGO_PATH  = os.path.join(UPLOAD_DIR, "media_1795857872975_1e8c9ddf.jpg")

PART_BASE_PATH  = os.path.join(UPLOAD_DIR, "media_1795857977421_3811c5db.jpg")
RANK1_BASE_PATH = os.path.join(UPLOAD_DIR, "media_1795857997808_a56ebf9a.jpg")

TARGET_W, TARGET_H = 2048, 1364


def inpaint_rect_smooth(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, pad: int = 6):
    """
    Smoothly fill a rectangular region [y0:y1, x0:x1] by bilinearly blending
    from the clean border strips outside the rectangle. Preserves subtle
    diagonal background gradients with zero visible patch seam.
    """
    h, w, _ = arr.shape
    x0 = max(pad, x0); y0 = max(pad, y0)
    x1 = min(w - pad - 1, x1); y1 = min(h - pad - 1, y1)

    top_strip    = arr[y0 - pad : y0, x0 : x1].mean(axis=0)      # (W_box, 3)
    bottom_strip = arr[y1 : y1 + pad, x0 : x1].mean(axis=0)      # (W_box, 3)
    left_strip   = arr[y0 : y1, x0 - pad : x0].mean(axis=1)      # (H_box, 3)
    right_strip  = arr[y0 : y1, x1 : x1 + pad].mean(axis=1)      # (H_box, 3)

    bh = y1 - y0
    bw = x1 - x0
    ty = np.linspace(0, 1, bh)[:, None, None]
    tx = np.linspace(0, 1, bw)[None, :, None]

    vert = (1 - ty) * top_strip[None, :, :] + ty * bottom_strip[None, :, :]
    horiz = (1 - tx) * left_strip[:, None, :] + tx * right_strip[:, None, :]

    blended = 0.5 * vert + 0.5 * horiz
    arr[y0:y1, x0:x1] = np.clip(blended, 0, 255).astype(np.uint8)


def extract_srcas_logo(path: str) -> Image.Image:
    """
    Extract SRCAS logo from black background with clean anti-aliased alpha
    and color decontamination (un-premultiplying black).
    """
    im = Image.open(path).convert("RGB")
    arr = np.array(im, dtype=np.float32)

    # Intensity above black noise floor
    max_c = arr.max(axis=2)
    # Smooth alpha ramp: <=12 -> 0, >=45 -> 1
    alpha = np.clip((max_c - 12.0) / 33.0, 0.0, 1.0)

    # Un-premultiply RGB from black background to eliminate dark halos
    safe_a = np.maximum(alpha, 0.08)[:, :, None]
    clean_rgb = np.where(alpha[:, :, None] > 0.02, arr / safe_a, 0.0)
    clean_rgb = np.clip(clean_rgb, 0, 255)

    rgba = np.dstack([clean_rgb, alpha * 255.0]).astype(np.uint8)
    out = Image.fromarray(rgba, mode="RGBA")
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    return out


def extract_club_logo_for_light_bg(path: str) -> Image.Image:
    """
    Extract Programming Club logo from black background.
    Recolors white/neutral-gray text ('PROGRAMMING', 'CODE TO INNOVATE')
    to deep navy (#0A1931) so it reads crisply on a white certificate,
    while keeping the yellow lightning bolt and green 'CLUB' intact.
    """
    im = Image.open(path).convert("RGB")
    arr = np.array(im, dtype=np.float32)

    max_c = arr.max(axis=2)
    min_c = arr.min(axis=2)
    chroma = max_c - min_c  # low for white/gray, high for yellow/green

    alpha = np.clip((max_c - 14.0) / 40.0, 0.0, 1.0)
    safe_a = np.maximum(alpha, 0.1)[:, :, None]
    decontam = np.clip(arr / safe_a, 0, 255)

    # Identify neutral (white/gray) pixels vs colored (yellow bolt / green CLUB)
    is_neutral = chroma < 38.0
    navy = np.array([10.0, 25.0, 58.0], dtype=np.float32)

    out_rgb = decontam.copy()
    out_rgb[is_neutral] = navy

    rgba = np.dstack([out_rgb, alpha * 255.0]).astype(np.uint8)
    out = Image.fromarray(rgba, mode="RGBA")
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    return out


def extract_signature(path: str, ink_color=(14, 36, 118)) -> Image.Image:
    """
    Extract blue-ink signature from pure black background.
    Returns crisp, semi-transparent natural fountain-pen ink RGBA image.
    """
    im = Image.open(path).convert("RGB")
    arr = np.array(im, dtype=np.float32)

    # Blue channel holds the ink signal on black background
    sig_strength = np.maximum(arr[:, :, 2], arr.max(axis=2))
    # Normalize against peak intensity in image (typically ~80-110 for dark blue on black)
    peak = max(float(np.percentile(sig_strength, 99.8)), 40.0)
    alpha = np.clip((sig_strength - 8.0) / (peak * 0.72), 0.0, 1.0)
    # Slight gamma to make strokes crisp and natural
    alpha = np.power(alpha, 0.85)

    rgb = np.zeros_like(arr)
    rgb[:, :, 0] = ink_color[0]
    rgb[:, :, 1] = ink_color[1]
    rgb[:, :, 2] = ink_color[2]

    rgba = np.dstack([rgb, alpha * 255.0]).astype(np.uint8)
    out = Image.fromarray(rgba, mode="RGBA")
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    return out


def paste_centered(canvas: Image.Image, overlay: Image.Image, cx: int, cy: int, max_w: int, max_h: int):
    """Resize overlay preserving aspect ratio to fit (max_w, max_h) and paste centered at (cx, cy)."""
    ow, oh = overlay.size
    scale = min(max_w / ow, max_h / oh)
    nw, nh = max(1, int(round(ow * scale))), max(1, int(round(oh * scale)))
    resized = overlay.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(resized, (cx - nw // 2, cy - nh // 2), resized)


def load_font(size: int, bold: bool = False):
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def load_serif_font(size: int, bold: bool = False):
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        ]
    )
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return load_font(size, bold)


def process_template(base_path: str, is_rank: bool) -> Image.Image:
    """Clean placeholders, add logos and 3 real signatures, scale to 2048x1364."""
    base = Image.open(base_path).convert("RGB")
    # Upscale base to 2048x1364 first so all added logos/signatures/text are razor sharp 2x!
    base_2x = base.resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS)
    arr = np.array(base_2x)

    sx = TARGET_W / base.width
    sy = TARGET_H / base.height

    def sc(x0, y0, x1, y1):
        return (int(x0 * sx), int(y0 * sy), int(x1 * sx), int(y1 * sy))

    # 1. Erase "YOUR COLLEGE LOGO HERE" & "CLUB LOGO HERE" dashed boxes
    inpaint_rect_smooth(arr, *sc(112, 38, 266, 134), pad=10)
    inpaint_rect_smooth(arr, *sc(768, 38, 922, 134), pad=10)

    # 2. Erase "Student Name" (keep the underline below y=318!)
    if is_rank:
        inpaint_rect_smooth(arr, *sc(330, 256, 750, 320), pad=8)
    else:
        inpaint_rect_smooth(arr, *sc(310, 250, 725, 314), pad=8)

    # 3. Erase "Department Name" AND its static flanking lines
    #    (Frontend draws dynamic flanking lines around the actual department name!)
    if is_rank:
        inpaint_rect_smooth(arr, *sc(260, 344, 815, 388), pad=8)
    else:
        inpaint_rect_smooth(arr, *sc(220, 336, 805, 378), pad=8)

    # 4. Erase bottom 3 signature zones (signatures + horizontal lines + labels)
    #    and redraw crisp signature lines + real Staff Coordinator names
    inpaint_rect_smooth(arr, *sc(110, 514, 332, 632), pad=8)
    inpaint_rect_smooth(arr, *sc(398, 514, 624, 632), pad=8)
    inpaint_rect_smooth(arr, *sc(686, 514, 912, 632), pad=8)

    canvas = Image.fromarray(arr).convert("RGBA")
    draw = ImageDraw.Draw(canvas)

    # 5. Composite SRCAS College Logo (top-left) and Programming Club Logo (top-right)
    srcas_logo = extract_srcas_logo(SRCAS_LOGO_PATH)
    club_logo  = extract_club_logo_for_light_bg(CLUB_LOGO_PATH)

    # Top-left SRCAS logo
    paste_centered(canvas, srcas_logo, cx=425, cy=178, max_w=460, max_h=140)
    # Top-right Programming Club logo
    paste_centered(canvas, club_logo, cx=1685, cy=178, max_w=360, max_h=155)

    # 6. Composite the 3 real signatures + crisp lines + names
    sig_left  = extract_signature(SIG_LEFT_PATH)   # Dr. N. Sumathi
    sig_mid   = extract_signature(SIG_MID_PATH)    # Dr. M. Praneesh
    sig_right = extract_signature(SIG_RIGHT_PATH)  # Mr. S. Manoj

    line_y = 1176
    name_y = 1206
    role_y = 1240

    font_name = load_font(28, bold=True)
    font_role = load_font(23, bold=False)
    navy_text = (15, 28, 60, 255)
    role_text = (45, 55, 80, 255)

    sigs = [
        (442,  sig_left,  "Dr. N. Sumathi",  "Staff Coordinator", 230, 110),
        (1024, sig_mid,   "Dr. M. Praneesh", "Staff Coordinator", 250, 125),
        (1606, sig_right, "Mr. S. Manoj",    "Staff Coordinator", 260, 105),
    ]

    for cx, sig_img, name_str, role_str, mw, mh in sigs:
        # Paste signature slightly overlapping above the line for authentic look
        paste_centered(canvas, sig_img, cx=cx, cy=line_y - 52, max_w=mw, max_h=mh)
        # Crisp signature line
        draw.line([(cx - 175, line_y), (cx + 175, line_y)], fill=(25, 38, 72, 255), width=3)
        # Name & Title
        draw.text((cx, name_y), name_str, fill=navy_text, font=font_name, anchor="mm")
        draw.text((cx, role_y), role_str, fill=role_text, font=font_role, anchor="mm")

    return canvas


def draw_medal_badge(canvas: Image.Image, rank_num: str, suffix: str,
                     rim_colors: tuple, face_colors: tuple):
    """
    Replace the left-side 1st place gold medal with a clean Silver (2nd) or Bronze (3rd) medal.
    In 2048x1364 coordinates, the medal center on RANK1_BASE is roughly (252, 622), radius ~ 165.
    """
    draw = ImageDraw.Draw(canvas)
    cx, cy = 252, 622
    r_outer = 162

    # Outer scalloped/beveled ring
    draw.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer],
                 fill=rim_colors[0], outline=rim_colors[1], width=8)
    draw.ellipse([cx - r_outer + 14, cy - r_outer + 14, cx + r_outer - 14, cy + r_outer - 14],
                 fill=rim_colors[2], outline=rim_colors[1], width=4)

    # Dark inner face
    r_inner = 122
    draw.ellipse([cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner],
                 fill=face_colors[0], outline=rim_colors[0], width=4)

    # Laurel dots/leaves arc around inner edge
    for deg in range(-55, 60, 12):
        for side in (-1, 1):
            ang = math.radians(deg)
            lx = cx + side * int(96 * math.cos(ang))
            ly = cy + int(96 * math.sin(ang))
            draw.ellipse([lx - 5, ly - 8, lx + 5, ly + 8], fill=rim_colors[0])

    # Small crown / star at top of inner circle
    draw.polygon([
        (cx - 22, cy - 72), (cx - 14, cy - 92), (cx, cy - 78),
        (cx + 14, cy - 92), (cx + 22, cy - 72)
    ], fill=rim_colors[0])

    # Rank text ("2nd" / "3rd") and "PLACE"
    font_big = load_serif_font(96, bold=True)
    font_suf = load_serif_font(38, bold=True)
    font_plc = load_font(28, bold=True)

    draw.text((cx - 24, cy - 4), rank_num, fill=rim_colors[0], font=font_big, anchor="mm")
    draw.text((cx + 38, cy - 26), suffix,   fill=rim_colors[0], font=font_suf, anchor="mm")
    draw.text((cx, cy + 66), "PLACE",       fill=rim_colors[0], font=font_plc, anchor="mm")


def make_rank_variant(rank1_rgba: Image.Image, rank_num: str, suffix: str,
                      text_color: tuple, rim_colors: tuple, face_colors: tuple) -> Image.Image:
    """Create 2nd or 3rd place variant from cleaned 1st place template."""
    im = rank1_rgba.copy()
    arr = np.array(im.convert("RGB"))

    # Erase "1st Place" in "has secured the 1st Place in PYRANK,"
    # In 2048x1364, "1st Place" is around x=[985..1185], y=[795..855]
    inpaint_rect_smooth(arr, 988, 795, 1185, 855, pad=6)

    out = Image.fromarray(arr).convert("RGBA")
    draw = ImageDraw.Draw(out)

    # Redraw "2nd Place" or "3rd Place"
    font_place = load_font(36, bold=True)
    draw.text((1086, 825), f"{rank_num}{suffix} Place", fill=text_color, font=font_place, anchor="mm")

    # Replace medal on the left
    draw_medal_badge(out, rank_num, suffix, rim_colors, face_colors)
    return out


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # 1. Participation Certificate
    part_rgba = process_template(PART_BASE_PATH, is_rank=False)
    part_path = os.path.join(OUT_DIR, "certificate_template.jpg")
    part_rgba.convert("RGB").save(part_path, "JPEG", quality=97)
    print(f"✓ Saved {part_path} ({part_rgba.size})")

    # 2. 1st Place Achievement Certificate
    rank1_rgba = process_template(RANK1_BASE_PATH, is_rank=True)
    rank1_path = os.path.join(OUT_DIR, "certificate_rank1_template.jpg")
    rank1_rgba.convert("RGB").save(rank1_path, "JPEG", quality=97)
    print(f"✓ Saved {rank1_path} ({rank1_rgba.size})")

    # 3. 2nd Place (Silver)
    rank2_rgba = make_rank_variant(
        rank1_rgba, "2", "nd",
        text_color=(110, 122, 140, 255),
        rim_colors=((212, 218, 226, 255), (120, 130, 145, 255), (175, 184, 196, 255)),
        face_colors=((22, 30, 46, 255),)
    )
    rank2_path = os.path.join(OUT_DIR, "certificate_rank2_template.jpg")
    rank2_rgba.convert("RGB").save(rank2_path, "JPEG", quality=97)
    print(f"✓ Saved {rank2_path} ({rank2_rgba.size})")

    # 4. 3rd Place (Bronze)
    rank3_rgba = make_rank_variant(
        rank1_rgba, "3", "rd",
        text_color=(168, 102, 48, 255),
        rim_colors=((214, 146, 86, 255), (125, 72, 32, 255), (182, 114, 58, 255)),
        face_colors=((34, 24, 18, 255),)
    )
    rank3_path = os.path.join(OUT_DIR, "certificate_rank3_template.jpg")
    rank3_rgba.convert("RGB").save(rank3_path, "JPEG", quality=97)
    print(f"✓ Saved {rank3_path} ({rank3_rgba.size})")


if __name__ == "__main__":
    main()
