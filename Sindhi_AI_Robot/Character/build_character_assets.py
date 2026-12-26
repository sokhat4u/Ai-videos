"""
Builds reusable character assets from character_front.png:
- character_front_rgba.png (clean anti-aliased cutout with neutral grey BG removed)
- character_front_blank_visor.png (clean blank glossy black visor ready for animation)
- character_expressions.png (2x2 sheet: Surprised, Curious, Explaining, Confident Wink)
- Animation/visemes/visemes_sheet.png (all 7 mouth visemes)
- Character/character_rig/rig_config.json
"""
import json
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = "/home/antigravity/sokhat4u/Ai-videos/Sindhi_AI_Robot"
CHAR_DIR = os.path.join(BASE_DIR, "Character")
RIG_DIR = os.path.join(CHAR_DIR, "character_rig")
VISEME_DIR = os.path.join(BASE_DIR, "Animation", "visemes")
os.makedirs(RIG_DIR, exist_ok=True)
os.makedirs(VISEME_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "Animation", "facial_rig"))
from facial_rig import render_visor_face

FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def extract_clean_cutout(img_bgr):
    """
    Clean studio matte from uniform light-grey background.
    Uses border-connected flood-fill with adaptive Lab color distance (handles
    soft studio shadows cleanly without eating white ceramic armor).
    """
    h, w = img_bgr.shape[:2]
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)

    # Smooth background gradient model fitted to the outer 24px frame on left, right, and top
    # (character never touches left/right edges or top 40px)
    bg_l = img_bgr[:, 0:24].mean(axis=1)     # (h, 3)
    bg_r = img_bgr[:, w-24:w].mean(axis=1)   # (h, 3)
    t_x = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :, None]
    bg_model = bg_l[:, None, :] * (1.0 - t_x) + bg_r[:, None, :] * t_x  # (h, w, 3)

    # Color difference from row-interpolated studio background
    diff = np.linalg.norm(img_bgr.astype(np.float32) - bg_model, axis=2)

    # Candidate background pixels: very close to the smooth studio backdrop gradient
    cand_bg = (diff < 17.0).astype(np.uint8) * 255
    # Only keep background patches connected to the outer border (so interior white armor is NEVER touched!)
    inv_mask = np.zeros((h + 2, w + 2), dtype=np.uint8)
    seed_pts = [(2, y) for y in range(10, h - 10, 40)] + [(w - 3, y) for y in range(10, h - 10, 40)] + [(x, 2) for x in range(10, w - 10, 40)]
    work = cand_bg.copy()
    for sx, sy in seed_pts:
        if work[sy, sx] == 255:
            cv2.floodFill(work, inv_mask, (sx, sy), 128)
    is_bg = (work == 128).astype(np.uint8)

    # Foreground is everything not connected to outer studio backdrop
    fg = ((1 - is_bg) * 255).astype(np.uint8)

    # Keep only the main robot component
    num_l, labels, stats, _ = cv2.connectedComponentsWithStats(fg)
    best = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    fg = (labels == best).astype(np.uint8) * 255

    # Clean tiny shadow gap strictly between legs (bottom center)
    leg_roi = np.zeros((h, w), dtype=np.uint8)
    leg_roi[int(0.75*h):, int(0.45*w):int(0.55*w)] = 1
    fg[(diff < 24.0) & (leg_roi == 1)] = 0

    # Remove light-grey studio floor cast shadow beneath & beside the robot's shoes
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    floor_zone = np.zeros((h, w), dtype=np.uint8)
    floor_zone[870:, :] = 1
    is_floor_shadow = (floor_zone == 1) & (hsv[:, :, 1] < 24) & (diff < 65.0)
    fg[is_floor_shadow] = 0
    # Also remove any flat studio floor strip below the actual rubber soles
    fg[966:, :] = 0

    # Keep only the main robot component after removing floor shadow
    num_l2, labels2, stats2, _ = cv2.connectedComponentsWithStats(fg)
    best2 = 1 + np.argmax(stats2[1:, cv2.CC_STAT_AREA])
    fg = (labels2 == best2).astype(np.uint8) * 255

    # Fill any tiny interior pinholes inside armor
    contours, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    fg_solid = np.zeros_like(fg)
    cv2.drawContours(fg_solid, contours, -1, 255, thickness=cv2.FILLED)

    # Slight 1px erode + soft alpha feather for zero grey fringe
    fg_solid = cv2.erode(fg_solid, np.ones((3, 3), np.uint8), iterations=1)
    fg_solid = cv2.GaussianBlur(fg_solid, (3, 3), 0.75)

    rgba = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2BGRA)
    rgba[:, :, 3] = fg_solid
    return rgba


def clean_visor_plate(rgba_bgra, visor_bbox):
    """Cleanly erase static eyes, pink cheeks, and mouth while keeping glossy black visor & sheen."""
    x, y, bw, bh = visor_bbox
    out = rgba_bgra.copy()
    roi = out[y:y+bh, x:x+bw, :3].copy()
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

    # Identify glowing cyan/pink/bright pixels inside the inner visor screen area
    # Exclude the outermost border (frame) so we keep the glossy bezel edge crisp
    inner = np.zeros((bh, bw), dtype=np.uint8)
    cv2.ellipse(inner, (bw // 2, int(bh * 0.50)), (int(bw * 0.46), int(bh * 0.46)), 0, 0, 360, 255, -1)

    glow_mask = ((hsv[:, :, 1] > 45) | (hsv[:, :, 2] > 58)) & (inner == 255)
    # Dilate slightly so colored halo is completely wiped
    glow_mask_u8 = cv2.dilate(glow_mask.astype(np.uint8) * 255, np.ones((11, 11), np.uint8))

    # Build smooth dark glossy visor gradient with subtle top specular reflection
    yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    ny = yy / max(1.0, bh - 1.0)
    nx = (xx / max(1.0, bw - 1.0)) - 0.5
    base_val = 8.0 + 10.0 * (1.0 - ny) + 7.0 * np.exp(-((ny - 0.14) ** 2) / 0.015) * (1.0 - np.clip(abs(nx) * 1.4, 0, 1))
    clean_dark = np.zeros_like(roi)
    clean_dark[:, :, 0] = np.clip(base_val + 4.0, 0, 255)  # slight cool blue glass tint
    clean_dark[:, :, 1] = np.clip(base_val + 1.5, 0, 255)
    clean_dark[:, :, 2] = np.clip(base_val, 0, 255)

    alpha_blend = cv2.GaussianBlur(glow_mask_u8, (9, 9), 3.0).astype(np.float32) / 255.0
    roi = (roi.astype(np.float32) * (1.0 - alpha_blend[..., None]) + clean_dark.astype(np.float32) * alpha_blend[..., None]).astype(np.uint8)

    out[y:y+bh, x:x+bw, :3] = roi
    return out


def main():
    src_path = os.path.join(CHAR_DIR, "character_front.png")
    img_bgr = cv2.imread(src_path)
    visor_bbox = (362, 212, 299, 186)

    rgba_bgra = extract_clean_cutout(img_bgr)
    rgba_path = os.path.join(CHAR_DIR, "character_front_rgba.png")
    cv2.imwrite(rgba_path, rgba_bgra)

    blank_bgra = clean_visor_plate(rgba_bgra, visor_bbox)
    blank_path = os.path.join(CHAR_DIR, "character_front_blank_visor.png")
    cv2.imwrite(blank_path, blank_bgra)

    # Save rig config JSON
    rig_cfg = {
        "character_name": "Sindhi AI Robot",
        "source_image": "character_front.png",
        "canvas_size": [1024, 1024],
        "visor_bbox": list(visor_bbox),
        "head_pivot": [512, 415],
        "body_center": [512, 540],
        "chest_ai_heart": [512, 535],
        "brand_colors": {
            "cyan_glow": "#37D4FF",
            "pink_glow": "#FF6294",
            "ajrak_red": "#8F1422",
            "topi_gold": "#E6B422",
            "visor_black": "#080B10",
            "armor_white": "#F4F6F9",
        },
        "expressions": ["happy", "surprised", "curious", "explaining", "wink", "warning"],
        "visemes": ["REST", "M_B_P", "AA", "AH", "E_I", "O_U", "S_Z"],
    }
    with open(os.path.join(RIG_DIR, "rig_config.json"), "w") as f:
        json.dump(rig_cfg, f, indent=2)

    # Build 2x2 character_expressions.png sheet
    blank_pil = Image.fromarray(cv2.cvtColor(blank_bgra, cv2.COLOR_BGRA2RGBA), "RGBA")
    x, y, bw, bh = visor_bbox
    exprs = [
        ("SURPRISED", "surprised", "O_U", 0.55, 0.52),
        ("CURIOUS", "curious", "REST", 0.0, 0.65),
        ("EXPLAINING", "explaining", "AA", 0.85, 0.84),
        ("CONFIDENT WINK", "wink", "REST", 0.0, 0.72),
    ]
    sheet = Image.new("RGBA", (1080, 1080), (14, 20, 34, 255))
    draw_s = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(FONT_BOLD, 28)
    except Exception:
        font = ImageFont.load_default()

    for idx, (label, emo, vis, mo, mw) in enumerate(exprs):
        col = idx % 2
        row = idx // 2
        px = col * 540 + 18
        py = row * 540 + 18
        # Card background
        draw_s.rounded_rectangle([px, py, px + 504, py + 504], radius=24, fill=(22, 32, 54, 255), outline=(55, 212, 255, 130), width=2)
        robot_expr = blank_pil.copy()
        face = render_visor_face((bw, bh), emotion=emo, viseme=vis, mouth_open=mo, mouth_width=mw)
        robot_expr.alpha_composite(face, (x, y))
        # Crop head + shoulders cleanly above label pill
        head_crop = robot_expr.crop((215, 35, 809, 595)).resize((436, 412), Image.Resampling.LANCZOS)
        sheet.alpha_composite(head_crop, (px + 34, py + 16))
        draw_s.rounded_rectangle([px + 72, py + 436, px + 432, py + 486], radius=14, fill=(10, 16, 28, 235), outline=(55, 212, 255, 160), width=2)
        draw_s.text((px + 252, py + 461), label, font=font, fill=(215, 245, 255, 255), anchor="mm")

    sheet.convert("RGB").save(os.path.join(CHAR_DIR, "character_expressions.png"))

    # Build reusable viseme sheet
    vis_list = [
        ("REST", "REST", 0.0, 0.68),
        ("M / B / P", "M_B_P", 0.10, 0.62),
        ("AA", "AA", 0.92, 0.84),
        ("AH", "AH", 0.56, 0.72),
        ("E / I", "E_I", 0.38, 0.98),
        ("O / U", "O_U", 0.75, 0.46),
        ("S / Z", "S_Z", 0.25, 0.92),
    ]
    vsheet = Image.new("RGBA", (1400, 300), (10, 15, 28, 255))
    vd = ImageDraw.Draw(vsheet)
    for i, (lbl, vis, mo, mw) in enumerate(vis_list):
        vx = i * 196 + 18
        vy = 32
        vd.rounded_rectangle([vx, vy, vx + 180, vy + 205], radius=16, fill=(10, 14, 22, 255), outline=(55, 212, 255, 110), width=2)
        face = render_visor_face((170, 110), emotion="explaining", viseme=vis, mouth_open=mo, mouth_width=mw)
        vsheet.alpha_composite(face, (vx + 5, vy + 40))
        vd.text((vx + 90, vy + 228), lbl, font=font, fill=(255, 215, 230, 255), anchor="mm")
    vsheet.convert("RGB").save(os.path.join(VISEME_DIR, "visemes_sheet.png"))

    print("Built character_front_rgba.png, character_front_blank_visor.png, character_expressions.png, visemes_sheet.png, rig_config.json!")


if __name__ == "__main__":
    main()
