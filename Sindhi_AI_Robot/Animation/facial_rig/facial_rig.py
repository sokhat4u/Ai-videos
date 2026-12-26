"""
Reusable Digital Face Rig for Sindhi AI Robot.
Renders expressive glowing cyan eyes, blinking, pupil tracking,
cute pink diagonal cheek blushes, and phoneme-mapped pink digital mouth visemes
with authentic soft neon bloom onto the glossy black visor screen.
"""
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

# Exact brand colors sampled from master reference
CYAN_CORE = (205, 252, 255, 255)      # Hot bright center
CYAN_MID = (55, 212, 255, 255)        # Signature glowing blue
CYAN_GLOW = (15, 145, 255, 180)       # Wide outer bloom

PINK_CORE = (255, 165, 200, 255)      # Bright inner blush/mouth
PINK_MID = (255, 98, 148, 255)        # Signature pink mouth/cheeks
PINK_GLOW = (255, 55, 120, 170)       # Soft cheek/mouth glow

# Normalized visor geometry relative to visor bbox (x, y, w, h)
# Tuned for character_front.png (visor bbox ~ x=362, y=212, w=299, h=186)
RIG_CONFIG = {
    "eye_left_norm": (0.295, 0.42),
    "eye_right_norm": (0.705, 0.42),
    "cheek_left_norm": (0.195, 0.635),
    "cheek_right_norm": (0.805, 0.635),
    "mouth_norm": (0.50, 0.70),
    "eye_span_norm": 0.22,
}


def _apply_bloom(overlay_rgba, blur_r1=4, blur_r2=11, strength=0.85):
    g1 = overlay_rgba.filter(ImageFilter.GaussianBlur(blur_r1))
    g2 = overlay_rgba.filter(ImageFilter.GaussianBlur(blur_r2))
    out = Image.new("RGBA", overlay_rgba.size, (0, 0, 0, 0))
    # Stack outer glow -> inner glow -> sharp core
    out = Image.alpha_composite(out, g2)
    if strength < 1.0:
        arr = np.array(out, dtype=np.float32)
        arr[..., 3] *= strength
        out = Image.fromarray(arr.astype(np.uint8), "RGBA")
    out = Image.alpha_composite(out, g1)
    out = Image.alpha_composite(out, overlay_rgba)
    return out


def _draw_arc_eye(draw, cx, cy, rx, ry, thickness, color, flip=False, tilt_deg=0):
    pts = []
    steps = 28
    for i in range(steps + 1):
        ang = math.pi * (i / steps)
        x = -rx * math.cos(ang)
        y = -ry * math.sin(ang) if not flip else ry * math.sin(ang)
        rad = math.radians(tilt_deg)
        xr = x * math.cos(rad) - y * math.sin(rad)
        yr = x * math.sin(rad) + y * math.cos(rad)
        pts.append((cx + xr, cy + yr))
    draw.line(pts, fill=color, width=int(thickness), joint="curve")
    # Rounded endcaps
    r = thickness * 0.48
    for px, py in (pts[0], pts[-1]):
        draw.ellipse((px - r, py - r, px + r, py + r), fill=color)


def _draw_round_eye(draw, cx, cy, r_x, r_y, color, inner_cut_xy=None, sparkle=True):
    draw.ellipse((cx - r_x, cy - r_y, cx + r_x, cy + r_y), fill=color)
    if sparkle:
        sx = cx - r_x * 0.28
        sy = cy - r_y * 0.30
        sr = max(2, r_x * 0.24)
        draw.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(255, 255, 255, 255))
        sx2 = cx + r_x * 0.24
        sy2 = cy + r_y * 0.26
        sr2 = max(1.5, r_x * 0.12)
        draw.ellipse((sx2 - sr2, sy2 - sr2, sx2 + sr2, sy2 + sr2), fill=(235, 255, 255, 230))


def _draw_cheek_blush(draw, cx, cy, scale, color, pulse=1.0):
    lw = max(2, int(4.5 * scale))
    length = 11.5 * scale * (0.95 + 0.1 * pulse)
    spacing = 10.5 * scale
    for k in (-1, 0, 1):
        ox = cx + k * spacing
        oy = cy
        p0 = (ox - length * 0.42, oy + length * 0.50)
        p1 = (ox + length * 0.42, oy - length * 0.50)
        draw.line([p0, p1], fill=color, width=lw)
        r = lw * 0.46
        draw.ellipse((p0[0]-r, p0[1]-r, p0[0]+r, p0[1]+r), fill=color)
        draw.ellipse((p1[0]-r, p1[1]-r, p1[0]+r, p1[1]+r), fill=color)


def _draw_viseme_mouth(draw, cx, cy, scale, viseme, mouth_open, mouth_width, color_mid, color_core, emotion="happy"):
    """Draw expressive digital pink mouth synchronized to real audio viseme parameters."""
    mo = float(np.clip(mouth_open, 0.0, 1.0))
    mw = float(np.clip(mouth_width, 0.35, 1.15))

    base_w = 24.0 * scale * mw

    if viseme == "REST" or mo < 0.07:
        if emotion == "surprised":
            # Small cute surprised O
            r = 8.0 * scale
            draw.ellipse((cx - r, cy - r * 0.85, cx + r, cy + r * 0.85), outline=color_mid, width=int(4.2 * scale))
        elif emotion == "curious":
            # Playful slight smirk arc
            _draw_arc_eye(draw, cx, cy - 2 * scale, 16 * scale, 7 * scale, 4.5 * scale, color_mid, flip=True, tilt_deg=-10)
        else:
            # Adorable closed smiling mouth matching reference vibe
            _draw_arc_eye(draw, cx, cy - 4 * scale, 19 * scale, 11 * scale, 5.2 * scale, color_mid, flip=True)
        return

    if viseme == "O_U":
        rx = max(9.5, 16.5 * mw) * scale
        ry = max(8.5, (10.0 + 10.5 * mo)) * scale
        draw.ellipse((cx - rx, cy - ry * 0.85, cx + rx, cy + ry * 0.85), fill=color_mid)
        draw.ellipse((cx - rx * 0.55, cy - ry * 0.45, cx + rx * 0.55, cy + ry * 0.45), fill=color_core)
        return

    if viseme == "M_B_P":
        lw = max(3, int(5.2 * scale))
        draw.line([(cx - base_w * 0.72, cy), (cx + base_w * 0.72, cy)], fill=color_mid, width=lw)
        r = lw * 0.48
        for px in (cx - base_w * 0.72, cx + base_w * 0.72):
            draw.ellipse((px - r, cy - r, px + r, cy + r), fill=color_mid)
        return

    # Half-moon / rounded-D speaking mouth (matches the cute pink mouth in master ref!)
    top_y = cy - (6.0 + 5.0 * mo) * scale
    bot_y = cy + (6.0 + 21.0 * mo) * scale
    pts = []
    # Top lip curve (slight smile dip in center)
    for i in range(13):
        u = -1.0 + 2.0 * (i / 12.0)
        x = cx + u * base_w
        y = top_y + (2.5 * scale * (1.0 - u * u))
        pts.append((x, y))
    # Bottom rounded curve
    for i in range(13):
        u = 1.0 - 2.0 * (i / 12.0)
        x = cx + u * base_w
        depth = math.sqrt(max(0.0, 1.0 - u * u))
        y = top_y + (bot_y - top_y) * (0.18 + 0.82 * depth)
        pts.append((x, y))
    draw.polygon(pts, fill=color_mid)

    # Inner brighter tongue/glow accent for open vowels
    if mo > 0.30:
        inner_h = (bot_y - top_y) * 0.42
        iy0 = bot_y - inner_h - 1.5 * scale
        draw.ellipse((cx - base_w * 0.52, iy0, cx + base_w * 0.52, bot_y - 1.5 * scale), fill=color_core)


def render_visor_face(
    size,
    emotion="happy",
    viseme="REST",
    mouth_open=0.0,
    mouth_width=0.68,
    blink=0.0,
    gaze=(0.0, 0.0),
    energy=0.0,
):
    """
    Returns an RGBA Pillow image of size=(w, h) containing ONLY the glowing
    digital eyes, cheek blushes, and mouth ready to composite over the clean visor.
    """
    w, h = size
    scale = w / 299.0  # calibrated against 299px visor width in character_front.png
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    core_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    dc = ImageDraw.Draw(core_layer)

    gx = float(gaze[0]) * 10.0 * scale
    gy = float(gaze[1]) * 7.0 * scale

    lx = w * RIG_CONFIG["eye_left_norm"][0] + gx
    ly = h * RIG_CONFIG["eye_left_norm"][1] + gy
    rx = w * RIG_CONFIG["eye_right_norm"][0] + gx
    ry = h * RIG_CONFIG["eye_right_norm"][1] + gy

    eye_r = w * RIG_CONFIG["eye_span_norm"] * 0.5
    thick = 11.5 * scale

    # Handle blinking smoothly
    if blink > 0.65:
        for ex, ey in ((lx, ly), (rx, ry)):
            d.line([(ex - eye_r, ey), (ex + eye_r, ey)], fill=CYAN_MID, width=int(thick * 0.72))
            dc.line([(ex - eye_r * 0.9, ey), (ex + eye_r * 0.9, ey)], fill=CYAN_CORE, width=max(2, int(thick * 0.30)))
    elif emotion == "happy":
        _draw_arc_eye(d, lx, ly + 8 * scale, eye_r, eye_r * 0.72, thick, CYAN_MID)
        _draw_arc_eye(dc, lx, ly + 8 * scale, eye_r * 0.96, eye_r * 0.70, thick * 0.42, CYAN_CORE)
        _draw_arc_eye(d, rx, ry + 8 * scale, eye_r, eye_r * 0.72, thick, CYAN_MID)
        _draw_arc_eye(dc, rx, ry + 8 * scale, eye_r * 0.96, eye_r * 0.70, thick * 0.42, CYAN_CORE)
    elif emotion == "surprised":
        er_x = eye_r * 0.78
        er_y = eye_r * 0.92 * (1.0 - blink * 0.8)
        _draw_round_eye(d, lx, ly, er_x, er_y, CYAN_MID, sparkle=True)
        _draw_round_eye(dc, lx, ly, er_x * 0.72, er_y * 0.72, CYAN_CORE, sparkle=True)
        _draw_round_eye(d, rx, ry, er_x, er_y, CYAN_MID, sparkle=True)
        _draw_round_eye(dc, rx, ry, er_x * 0.72, er_y * 0.72, CYAN_CORE, sparkle=True)
    elif emotion == "curious":
        # Left eye slightly wider/raised arc, right eye sleek inquisitive oval
        _draw_arc_eye(d, lx, ly + 2 * scale, eye_r * 0.95, eye_r * 0.65, thick, CYAN_MID, tilt_deg=-8)
        _draw_arc_eye(dc, lx, ly + 2 * scale, eye_r * 0.90, eye_r * 0.62, thick * 0.40, CYAN_CORE, tilt_deg=-8)
        er_x = eye_r * 0.74
        er_y = eye_r * 0.78 * (1.0 - blink * 0.8)
        _draw_round_eye(d, rx, ry + 3 * scale, er_x, er_y, CYAN_MID, sparkle=True)
        _draw_round_eye(dc, rx, ry + 3 * scale, er_x * 0.68, er_y * 0.68, CYAN_CORE, sparkle=True)
    elif emotion == "explaining":
        er_x = eye_r * 0.72
        er_y = eye_r * 0.82 * (1.0 - blink * 0.8)
        _draw_round_eye(d, lx, ly, er_x, er_y, CYAN_MID, sparkle=True)
        _draw_round_eye(dc, lx, ly, er_x * 0.66, er_y * 0.66, CYAN_CORE, sparkle=True)
        _draw_round_eye(d, rx, ry, er_x, er_y, CYAN_MID, sparkle=True)
        _draw_round_eye(dc, rx, ry, er_x * 0.66, er_y * 0.66, CYAN_CORE, sparkle=True)
    elif emotion == "wink":
        # Left eye joyful sparkling round, right eye cute wink arc
        er_x = eye_r * 0.74
        er_y = eye_r * 0.82
        _draw_round_eye(d, lx, ly, er_x, er_y, CYAN_MID, sparkle=True)
        _draw_round_eye(dc, lx, ly, er_x * 0.66, er_y * 0.66, CYAN_CORE, sparkle=True)
        _draw_arc_eye(d, rx, ry + 10 * scale, eye_r * 0.96, eye_r * 0.60, thick, CYAN_MID)
        _draw_arc_eye(dc, rx, ry + 10 * scale, eye_r * 0.92, eye_r * 0.57, thick * 0.40, CYAN_CORE)
    elif emotion == "warning":
        # Friendly attentive raised eyes
        er_x = eye_r * 0.72
        er_y = eye_r * 0.80 * (1.0 - blink * 0.8)
        _draw_round_eye(d, lx, ly, er_x, er_y, CYAN_MID, sparkle=True)
        _draw_round_eye(dc, lx, ly, er_x * 0.65, er_y * 0.65, CYAN_CORE, sparkle=True)
        _draw_round_eye(d, rx, ry, er_x, er_y, CYAN_MID, sparkle=True)
        _draw_round_eye(dc, rx, ry, er_x * 0.65, er_y * 0.65, CYAN_CORE, sparkle=True)
        # Cute subtle floating exclamation-arc brows
        _draw_arc_eye(d, lx, ly - eye_r * 0.95, eye_r * 0.58, eye_r * 0.20, thick * 0.48, CYAN_MID, tilt_deg=-8)
        _draw_arc_eye(d, rx, ry - eye_r * 0.95, eye_r * 0.58, eye_r * 0.20, thick * 0.48, CYAN_MID, tilt_deg=8)

    # Animated glowing pink diagonal cheek blushes
    pulse = 1.0 + 0.35 * float(energy)
    _draw_cheek_blush(d, w * RIG_CONFIG["cheek_left_norm"][0], h * RIG_CONFIG["cheek_left_norm"][1], scale, PINK_MID, pulse)
    _draw_cheek_blush(d, w * RIG_CONFIG["cheek_right_norm"][0], h * RIG_CONFIG["cheek_right_norm"][1], scale, PINK_MID, pulse)

    # Lip-synced mouth viseme
    _draw_viseme_mouth(
        d,
        w * RIG_CONFIG["mouth_norm"][0],
        h * RIG_CONFIG["mouth_norm"][1],
        scale,
        viseme,
        mouth_open,
        mouth_width,
        PINK_MID,
        PINK_CORE,
        emotion=emotion,
    )

    bloomed = _apply_bloom(layer, blur_r1=max(1, int(3 * scale)), blur_r2=max(2, int(9 * scale)), strength=0.82)
    out = Image.alpha_composite(bloomed, core_layer)
    return out
