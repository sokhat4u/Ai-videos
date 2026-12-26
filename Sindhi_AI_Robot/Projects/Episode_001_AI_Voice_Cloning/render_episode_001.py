"""
Episode 001 Renderer: "AI Aapki Awaaz Chura Sakta Hai?"
Sindhi AI Robot – Cinematic Tech Video Series

Output:
  1080 x 1920 (9:16 vertical), 30 FPS, EXACTLY 900 frames (30.000 seconds)
  H.264 MP4 (yuv420p) + AAC 48kHz stereo master mix
  Saved to:
    /home/antigravity/sokhat4u/Ai-videos/Sindhi_AI_Robot/Exports/Sindhi_AI_Robot_Episode_001_AI_Voice_Cloning.mp4
"""
import json
import math
import os
import subprocess
import sys
import time
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = "/home/antigravity/sokhat4u/Ai-videos/Sindhi_AI_Robot"
CHAR_DIR = os.path.join(BASE_DIR, "Character")
EP_DIR = os.path.join(BASE_DIR, "Projects", "Episode_001_AI_Voice_Cloning")
EXPORT_DIR = os.path.join(BASE_DIR, "Exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "Animation", "facial_rig"))
from facial_rig import render_visor_face

W, H = 1080, 1920
FPS = 30
DURATION = 30.0
TOTAL_FRAMES = int(FPS * DURATION)  # 900 frames

FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

# Palette
CYAN = (55, 212, 255)
CYAN_BRIGHT = (160, 245, 255)
YELLOW = (255, 224, 66)
PINK = (255, 98, 148)
MAGENTA = (232, 72, 185)
WHITE = (248, 251, 255)
DARK_CARD = (9, 16, 32)

# Pre-load fonts
font_sub = ImageFont.truetype(FONT_BOLD, 54)
font_sub_big = ImageFont.truetype(FONT_BOLD, 58)
font_title = ImageFont.truetype(FONT_BOLD, 42)
font_eyebrow = ImageFont.truetype(FONT_BOLD, 24)
font_hud = ImageFont.truetype(FONT_BOLD, 30)
font_hud_sm = ImageFont.truetype(FONT_BOLD, 23)
font_q = ImageFont.truetype(FONT_BOLD, 118)
font_banner = ImageFont.truetype(FONT_BOLD, 50)
font_banner_sm = ImageFont.truetype(FONT_BOLD, 30)


def ease_out_cubic(x):
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def ease_in_out(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_color(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def get_scene_mood(t):
    """Returns smooth color palette weights for the 5 Episode 001 scenes."""
    if t < 5.0:
        # Scene 1: Bright futuristic AI studio
        return (12, 22, 48), (22, 54, 108), CYAN, 1.0
    elif t < 12.0:
        # Scene 2: Slightly darker moody suspense
        k = ease_in_out(min(1.0, (t - 5.0) / 0.6))
        top = lerp_color((12, 22, 48), (6, 11, 26), k)
        bot = lerp_color((22, 54, 108), (18, 34, 78), k)
        return top, bot, lerp_color(CYAN, (90, 175, 255), k), lerp(1.0, 0.55, k)
    elif t < 20.0:
        # Scene 3: Clean bright AI processing lab
        k = ease_in_out(min(1.0, (t - 12.0) / 0.6))
        top = lerp_color((6, 11, 26), (10, 28, 52), k)
        bot = lerp_color((18, 34, 78), (20, 72, 112), k)
        return top, bot, CYAN, lerp(0.55, 0.85, k)
    elif t < 26.0:
        # Scene 4: Dramatic split revelation
        k = ease_in_out(min(1.0, (t - 20.0) / 0.5))
        top = lerp_color((10, 28, 52), (18, 12, 38), k)
        bot = lerp_color((20, 72, 112), (48, 22, 72), k)
        return top, bot, lerp_color(CYAN, MAGENTA, k * 0.55), 0.70
    else:
        # Scene 5: Warm bright original AI studio return
        k = ease_in_out(min(1.0, (t - 26.0) / 0.6))
        top = lerp_color((18, 12, 38), (14, 26, 54), k)
        bot = lerp_color((48, 22, 72), (24, 64, 122), k)
        return top, bot, lerp_color(MAGENTA, CYAN, k), lerp(0.7, 1.0, k)


def build_background(t, particles):
    """Render atmospheric 3D-perspective futuristic AI studio canvas (1080x1920 RGBA)."""
    top_col, bot_col, accent, warmth = get_scene_mood(t)
    yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None, None]
    top_arr = np.array(top_col, dtype=np.float32)[None, None, :]
    bot_arr = np.array(bot_col, dtype=np.float32)[None, None, :]
    # Subtle vertical gradient
    grad = top_arr * (1.0 - yy) + bot_arr * yy
    bg = np.broadcast_to(grad, (H, W, 3)).copy()

    # Radial ambient studio glow behind robot torso/head
    cy_g = 0.56 * H
    cx_g = 0.50 * W
    y_idx = np.linspace(0, H - 1, H, dtype=np.float32)[:, None]
    x_idx = np.linspace(0, W - 1, W, dtype=np.float32)[None, :]
    r2 = ((x_idx - cx_g) / 560.0) ** 2 + ((y_idx - cy_g) / 620.0) ** 2
    glow = np.exp(-r2 * 1.15)[..., None] * (0.48 + 0.08 * math.sin(t * 2.0))
    bg += glow * np.array(accent, dtype=np.float32) * 0.48

    # Subtle warm bokeh lamp glow on left (echoes master reference studio mood)
    if warmth > 0.1:
        r2_w = ((x_idx - 130.0) / 360.0) ** 2 + ((y_idx - 760.0) / 420.0) ** 2
        w_glow = np.exp(-r2_w * 1.3)[..., None] * warmth * 0.24
        bg += w_glow * np.array([255, 192, 118], dtype=np.float32)

    img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # Futuristic perspective grid floor below robot feet
    horizon_y = 1365
    d.line([(0, horizon_y), (W, horizon_y)], fill=accent + (75,), width=2)
    scroll = (t * 0.85) % 1.0
    for i in range(1, 11):
        p = ((i - 1 + scroll) / 10.0) ** 1.85
        gy = int(horizon_y + p * (H - horizon_y))
        alpha = int(20 + 60 * p)
        d.line([(0, gy), (W, gy)], fill=accent + (alpha,), width=2)
    for k in range(-6, 7):
        x_top = W // 2 + k * 75
        x_bot = W // 2 + k * 235
        d.line([(x_top, horizon_y), (x_bot, H)], fill=accent + (38,), width=2)

    # Subtle architectural studio light panels in background (mirrors master ref monitor vibe)
    panel_a = int(32 + 12 * warmth)
    d.rounded_rectangle([68, 250, 310, 560], radius=18, fill=(20, 40, 78, panel_a), outline=accent + (55,), width=2)
    d.rounded_rectangle([770, 250, 1012, 560], radius=18, fill=(20, 40, 78, panel_a), outline=accent + (55,), width=2)
    # Warm crescent moon accent in upper left studio wall (signature nod to master ref!)
    if warmth > 0.25:
        ma = int(165 * warmth)
        d.ellipse([110, 305, 198, 393], fill=(255, 224, 150, ma))
        d.ellipse([132, 297, 214, 381], fill=top_col + (255,))
    # Subtle AI badge monitor glow on right studio wall
    d.rounded_rectangle([820, 330, 962, 460], radius=14, outline=accent + (int(80 * (0.6 + 0.4 * warmth)),), width=3)
    d.text((891, 395), "AI", font=font_title, fill=accent + (int(95 * (0.6 + 0.4 * warmth)),), anchor="mm")

    # Floating parallax bokeh / energy particles
    for p in particles:
        px = (p["x"] + p["vx"] * t) % W
        py = (p["y"] + p["vy"] * t) % H
        rr = p["r"]
        a = int(p["a"] * (0.65 + 0.35 * math.sin(t * p["freq"] + p["phase"])))
        col = accent if p["col"] == 0 else ((255, 215, 150) if p["col"] == 1 else PINK)
        d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=col + (a,))

    return Image.alpha_composite(img, overlay)


def draw_glow_circle(overlay, cx, cy, r, color, alpha=90):
    d = ImageDraw.Draw(overlay)
    for k in range(3, 0, -1):
        rr = r * (0.6 + k * 0.28)
        aa = int(alpha / (k * 1.15))
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=color + (aa,))


def draw_phone_hologram(overlay, cx, cy, pw, ph, t, label, wave_color, phase=0.0, shake=0.0, ringing=False, clone_badge=None):
    """Draw a sleek floating futuristic holographic smartphone with live voice waveform."""
    d = ImageDraw.Draw(overlay)
    sx = math.sin(t * 42.0) * shake
    sy = math.cos(t * 36.0) * shake * 0.5
    cx += sx
    cy += sy
    x0, y0 = int(cx - pw / 2), int(cy - ph / 2)
    x1, y1 = int(cx + pw / 2), int(cy + ph / 2)

    # Outer pulsing ring if ringing
    if ringing:
        for i in range(3):
            prog = (t * 1.4 + i * 0.33) % 1.0
            rr = pw * (0.62 + prog * 0.55)
            aa = int((1.0 - prog) * 140)
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=wave_color + (aa,), width=4)

    # Phone glass body
    d.rounded_rectangle([x0, y0, x1, y1], radius=34, fill=(10, 22, 46, 222), outline=wave_color + (235,), width=4)
    # Inner screen glow border
    d.rounded_rectangle([x0 + 10, y0 + 10, x1 - 10, y1 - 10], radius=26, outline=wave_color + (70,), width=2)
    # Top speaker notch
    d.rounded_rectangle([cx - 34, y0 + 18, cx + 34, y0 + 26], radius=4, fill=wave_color + (140,))

    # Label badge
    d.text((cx, y0 + 62), label, font=font_hud_sm, fill=WHITE + (245,), anchor="mm")

    # Live animated sound waveform inside screen
    wy = y0 + ph * 0.48
    n_bars = 15
    bar_span = pw - 48
    for i in range(n_bars):
        u = i / max(1, n_bars - 1)
        envelope = math.sin(math.pi * u) ** 0.7
        amp = (18 + 52 * abs(math.sin(t * 7.5 + phase + i * 0.58))) * envelope
        bx = x0 + 24 + u * bar_span
        d.line([(bx, wy - amp), (bx, wy + amp)], fill=wave_color + (245,), width=6)

    # Call icon button or clone badge at bottom
    by = y1 - 68
    if ringing:
        d.ellipse((cx - 32, by - 32, cx + 32, by + 32), fill=(36, 214, 130, 235))
        d.text((cx, by), "CALL", font=ImageFont.truetype(FONT_BOLD, 16), fill=(6, 18, 12, 255), anchor="mm")
    elif clone_badge:
        bc = (36, 214, 130) if "REAL" in clone_badge else PINK
        d.rounded_rectangle([cx - 72, by - 22, cx + 72, by + 22], radius=12, fill=bc + (235,))
        d.text((cx, by), clone_badge, font=ImageFont.truetype(FONT_BOLD, 18), fill=(10, 14, 24, 255), anchor="mm")


def draw_question_hologram(overlay, cx, cy, t, scale=1.0, color=YELLOW):
    d = ImageDraw.Draw(overlay)
    pulse = 1.0 + 0.08 * math.sin(t * 6.5)
    r = 66 * scale * pulse
    d.ellipse((cx - r * 1.35, cy - r * 1.35, cx + r * 1.35, cy + r * 1.35), fill=color + (32,))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(16, 26, 48, 215), outline=color + (235,), width=5)
    d.text((cx, cy + 4), "?", font=ImageFont.truetype(FONT_BOLD, int(105 * scale * pulse)), fill=color + (255,), anchor="mm")


def draw_scene_hud(overlay, t, energy):
    """Render scene-specific futuristic holographic props & motion graphics."""
    d = ImageDraw.Draw(overlay)

    # SCENE 1 (00:00 – 00:05): Incoming call smartphone + pulsing ? hologram
    if t < 5.0:
        entry = ease_out_cubic(min(1.0, t / 0.55))
        exit_a = 1.0 - ease_in_out(max(0.0, (t - 4.55) / 0.45))
        alpha_k = entry * exit_a
        if alpha_k > 0.02:
            tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            phone_x = int(lerp(W + 160, 860, entry))
            phone_y = int(478 + math.sin(t * 3.5) * 12)
            is_ringing = 1.4 < t < 4.5
            draw_phone_hologram(
                tmp, phone_x, phone_y, 232, 370, t,
                label="INCOMING...", wave_color=CYAN,
                shake=7.0 if is_ringing else 0.0, ringing=is_ringing
            )
            # Question mark hologram on upper-left
            q_scale = ease_out_cubic(min(1.0, max(0.0, (t - 0.35) / 0.4)))
            if q_scale > 0.05:
                draw_question_hologram(tmp, 200, int(455 + math.sin(t * 4.2 + 1.0) * 12), t, scale=q_scale * 0.96, color=YELLOW)
            if alpha_k < 0.99:
                arr = np.array(tmp, dtype=np.float32)
                arr[..., 3] *= alpha_k
                tmp = Image.fromarray(arr.astype(np.uint8), "RGBA")
            overlay.alpha_composite(tmp)

    # SCENE 2 (00:05 – 00:12): Morphing Blue AI Sound Waveform HUD
    elif t < 12.0:
        local = t - 5.0
        entry = ease_out_cubic(min(1.0, local / 0.55))
        exit_a = 1.0 - ease_in_out(max(0.0, (t - 11.45) / 0.55))
        alpha_k = entry * exit_a
        tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        card_y0 = int(lerp(220, 290, entry))
        td.rounded_rectangle([85, card_y0, 995, card_y0 + 330], radius=28, fill=(8, 18, 40, 215), outline=CYAN + (210,), width=3)
        td.text((540, card_y0 + 44), "AI VOICE MORPHING ENGINE", font=font_hud, fill=CYAN_BRIGHT + (255,), anchor="mm")

        # Left waveform (original cyan) -> center AI core -> right waveform (cloned magenta/cyan)
        wy = card_y0 + 185
        morph_t = ease_in_out(min(1.0, max(0.0, (local - 1.5) / 3.0)))
        for i in range(44):
            u = i / 43.0
            bx = 128 + u * 824
            env = math.sin(math.pi * u) ** 0.55
            if u < 0.45:
                col = CYAN
                amp = (22 + 56 * abs(math.sin(t * 7.2 + i * 0.45))) * env
            elif u > 0.55:
                col = lerp_color(CYAN, MAGENTA, morph_t)
                amp = (22 + 56 * abs(math.sin(t * 7.2 + (43 - i) * 0.45))) * env
            else:
                continue
            td.line([(bx, wy - amp), (bx, wy + amp)], fill=col + (245,), width=7)

        # Center glowing AI chip node
        node_r = 46 + int(8 * math.sin(t * 6.0))
        draw_glow_circle(tmp, 540, wy, node_r * 1.1, lerp_color(CYAN, MAGENTA, morph_t), alpha=95)
        td.ellipse((540 - node_r, wy - node_r, 540 + node_r, wy + node_r), fill=(10, 20, 44, 240), outline=CYAN_BRIGHT + (255,), width=4)
        td.text((540, wy), "AI", font=font_hud, fill=YELLOW + (255,), anchor="mm")

        td.text((285, card_y0 + 286), "ORIGINAL VOICE", font=font_hud_sm, fill=CYAN + (240,), anchor="mm")
        td.text((795, card_y0 + 286), "AI CLONED VOICE", font=font_hud_sm, fill=lerp_color(CYAN, PINK, morph_t) + (240,), anchor="mm")

        if alpha_k < 0.99:
            arr = np.array(tmp, dtype=np.float32)
            arr[..., 3] *= alpha_k
            tmp = Image.fromarray(arr.astype(np.uint8), "RGBA")
        overlay.alpha_composite(tmp)

    # SCENE 3 (00:12 – 00:20): Short Recording -> AI Processing -> Voice Generation
    elif t < 20.0:
        local = t - 12.0
        entry = ease_out_cubic(min(1.0, local / 0.55))
        exit_a = 1.0 - ease_in_out(max(0.0, (t - 19.45) / 0.55))
        alpha_k = entry * exit_a
        tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        y0 = 285
        td.rounded_rectangle([85, y0, 995, y0 + 340], radius=28, fill=(8, 22, 44, 215), outline=CYAN + (210,), width=3)
        td.text((540, y0 + 44), "VOICE CLONING PIPELINE", font=font_hud, fill=YELLOW + (255,), anchor="mm")

        # 1) Mic icon card on left
        mx, my = 240, y0 + 185
        td.ellipse((mx - 62, my - 62, mx + 62, my + 62), fill=(18, 44, 82, 230), outline=CYAN + (240,), width=4)
        # Draw crisp vector microphone
        td.rounded_rectangle([mx - 18, my - 38, mx + 18, my + 8], radius=18, fill=CYAN_BRIGHT + (255,))
        td.arc([mx - 30, my - 22, mx + 30, my + 24], start=0, end=180, fill=CYAN_BRIGHT + (255,), width=5)
        td.line([(mx, my + 24), (mx, my + 40)], fill=CYAN_BRIGHT + (255,), width=5)
        td.line([(mx - 18, my + 40), (mx + 18, my + 40)], fill=CYAN_BRIGHT + (255,), width=5)
        td.text((mx, y0 + 288), "1. 3s RECORD", font=font_hud_sm, fill=WHITE + (240,), anchor="mm")

        # 2) Rotating concentric AI neural ring in center
        cx, cy = 540, y0 + 185
        for ri, rad, sp in [(0, 68, 95), (1, 52, -135)]:
            a0 = (t * sp) % 360
            td.arc([cx - rad, cy - rad, cx + rad, cy + rad], start=a0, end=a0 + 240, fill=(YELLOW if ri else CYAN) + (245,), width=6)
        td.text((cx, cy), "AI", font=font_title, fill=WHITE + (255,), anchor="mm")
        td.text((cx, y0 + 288), "2. ANALYZE", font=font_hud_sm, fill=WHITE + (240,), anchor="mm")

        # 3) Voice generation equalizer on right
        gx, gy = 840, y0 + 185
        td.rounded_rectangle([gx - 78, gy - 62, gx + 78, gy + 62], radius=18, fill=(18, 44, 82, 230), outline=PINK + (240,), width=4)
        for i in range(9):
            bx = gx - 56 + i * 14
            bh = 14 + 36 * abs(math.sin(t * 9.0 + i * 0.7)) * (0.65 + 0.35 * energy)
            td.line([(bx, gy - bh), (bx, gy + bh)], fill=(PINK if i % 2 else CYAN_BRIGHT) + (255,), width=7)
        td.text((gx, y0 + 288), "3. GENERATE", font=font_hud_sm, fill=WHITE + (240,), anchor="mm")

        # Animated connecting dots between steps
        for start_x in (315, 622):
            for k in range(3):
                dx = start_x + k * 28 + ((t * 50) % 24)
                td.ellipse((dx - 5, my - 5, dx + 5, my + 5), fill=YELLOW + (220,))

        # Progress bar
        prog = min(1.0, local / 6.2)
        td.rounded_rectangle([140, y0 + 312, 940, y0 + 324], radius=6, fill=(24, 48, 86, 220))
        td.rounded_rectangle([140, y0 + 312, int(140 + 800 * prog), y0 + 324], radius=6, fill=CYAN + (255,))

        if alpha_k < 0.99:
            arr = np.array(tmp, dtype=np.float32)
            arr[..., 3] *= alpha_k
            tmp = Image.fromarray(arr.astype(np.uint8), "RGBA")
        overlay.alpha_composite(tmp)

    # SCENE 4 (00:20 – 00:26): Two identical smartphones + dramatic "?" before "lekin"
    elif t < 26.0:
        local = t - 20.0
        entry = ease_out_cubic(min(1.0, local / 0.45))
        exit_a = 1.0 - ease_in_out(max(0.0, (t - 25.45) / 0.55))
        alpha_k = entry * exit_a
        tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))

        lx = int(lerp(-180, 215, entry))
        rx = int(lerp(W + 180, 865, entry))
        py = int(455 + math.sin(t * 3.0) * 10)
        draw_phone_hologram(tmp, lx, py, 235, 360, t, label="PHONE 1", wave_color=CYAN, phase=0.0, clone_badge="REAL?")
        draw_phone_hologram(tmp, rx, py, 235, 360, t, label="PHONE 2", wave_color=PINK, phase=0.0, clone_badge="AI CLONE")

        # Matching laser line + central question mark hologram
        td = ImageDraw.Draw(tmp)
        td.line([(lx + 125, py), (rx - 125, py)], fill=YELLOW + (180,), width=4)
        q_scale = ease_out_cubic(min(1.0, max(0.0, (local - 1.2) / 0.45)))
        if q_scale > 0.05:
            draw_question_hologram(tmp, 540, py, t, scale=q_scale * 0.92, color=YELLOW)

        if alpha_k < 0.99:
            arr = np.array(tmp, dtype=np.float32)
            arr[..., 3] *= alpha_k
            tmp = Image.fromarray(arr.astype(np.uint8), "RGBA")
        overlay.alpha_composite(tmp)

    # SCENE 5 (00:26 – 00:30): Verify shield badge + Final bold banner
    else:
        local = t - 26.0
        entry = ease_out_cubic(min(1.0, local / 0.50))
        tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)

        # Glowing golden/cyan Verify Shield on upper center
        sx, sy = 540, int(lerp(180, 290, entry))
        pulse = 1.0 + 0.05 * math.sin(t * 7.0)
        sr = int(68 * pulse)
        draw_glow_circle(tmp, sx, sy, sr * 1.4, YELLOW, alpha=70)
        pts = [
            (sx, sy - sr),
            (sx + sr * 0.85, sy - sr * 0.48),
            (sx + sr * 0.72, sy + sr * 0.38),
            (sx, sy + sr * 0.98),
            (sx - sr * 0.72, sy + sr * 0.38),
            (sx - sr * 0.85, sy - sr * 0.48),
        ]
        td.polygon(pts, fill=(14, 34, 64, 240), outline=YELLOW + (255,), width=5)
        # Checkmark
        td.line([(sx - 28, sy + 2), (sx - 6, sy + 26), (sx + 34, sy - 24)], fill=(70, 255, 165, 255), width=10, joint="curve")

        # Final animated headline banner: "SOCHO • SAMAJHO • VERIFY KARO!"
        b_entry = ease_out_cubic(min(1.0, max(0.0, (local - 0.35) / 0.5)))
        if b_entry > 0.02:
            by = int(lerp(410, 445, b_entry))
            td.rounded_rectangle([72, by - 52, 1008, by + 56], radius=24, fill=(8, 16, 36, 235), outline=YELLOW + (245,), width=4)
            td.text((540, by + 2), "SOCHO • SAMAJHO • VERIFY KARO!", font=font_banner, fill=YELLOW + (255,), anchor="mm")

        overlay.alpha_composite(tmp)


def draw_header(overlay, t):
    """Subtle clean episode header in upper safe area."""
    fade = 1.0 - ease_in_out(max(0.0, (t - 4.4) / 0.6)) if t < 5.0 else 0.0
    if fade <= 0.02:
        return
    tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    d.rounded_rectangle([120, 74, 960, 198], radius=26, fill=(8, 16, 34, int(218 * fade)), outline=CYAN + (int(200 * fade),), width=3)
    d.text((540, 106), "SINDHI AI ROBOT  •  EPISODE 001", font=font_eyebrow, fill=CYAN + (int(245 * fade),), anchor="mm")
    d.text((540, 156), "AI Aapki Awaaz Chura Sakta Hai?", font=font_title, fill=WHITE + (int(255 * fade),), anchor="mm")
    overlay.alpha_composite(tmp)


HIGHLIGHT_CYAN = {"awaaz", "artificial", "intelligence"}
HIGHLIGHT_YELLOW = {"ai", "verify", "verify!"}


def get_word_color(word):
    clean = word.lower().strip(".,!?…•\"'")
    if clean in HIGHLIGHT_YELLOW:
        return YELLOW
    if clean in HIGHLIGHT_CYAN:
        return CYAN_BRIGHT
    return WHITE


def draw_subtitles(overlay, t, segments):
    """
    Professional Roman Urdu word-by-word animated captions inside safe area
    (below robot torso so it NEVER covers the robot's face!).
    """
    active_seg = None
    for s in segments:
        if s["start"] - 0.12 <= t <= s["end"] + 0.35:
            active_seg = s
            break
    if not active_seg:
        return

    words = active_seg["words"]
    # Break into readable mobile chunks of 4 words max
    chunk_size = 4
    chunks = [words[i:i + chunk_size] for i in range(0, len(words), chunk_size)]
    cur_chunk = chunks[-1]
    for ch in chunks:
        if ch[0]["start"] - 0.12 <= t <= ch[-1]["end"] + 0.30:
            cur_chunk = ch
            break

    # Fade in/out nicely
    c_start = cur_chunk[0]["start"] - 0.10
    c_end = cur_chunk[-1]["end"] + 0.30
    alpha_k = min(1.0, (t - c_start) / 0.12) * min(1.0, (c_end - t) / 0.15)
    alpha_k = max(0.0, min(1.0, alpha_k))
    if alpha_k <= 0.02:
        return

    tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)

    # Measure line width
    gap = 24
    widths = []
    for w_obj in cur_chunk:
        bb = d.textbbox((0, 0), w_obj["word"], font=font_sub)
        widths.append(bb[2] - bb[0])
    total_w = sum(widths) + gap * (len(cur_chunk) - 1)

    # Wrap gracefully to 2 lines if wider than safe margin (880px)
    if total_w <= 880:
        lines = [cur_chunk]
    else:
        mid = len(cur_chunk) // 2
        lines = [cur_chunk[:mid], cur_chunk[mid:]]

    line_h = 74
    box_h = 54 + len(lines) * line_h
    box_y1 = 1715
    box_y0 = box_y1 - box_h
    d.rounded_rectangle([68, box_y0, W - 68, box_y1], radius=28, fill=DARK_CARD + (int(228 * alpha_k),), outline=CYAN + (int(190 * alpha_k),), width=3)

    for li, ln in enumerate(lines):
        ly = box_y0 + 27 + li * line_h + line_h // 2
        l_widths = [d.textbbox((0, 0), w["word"], font=font_sub)[2] - d.textbbox((0, 0), w["word"], font=font_sub)[0] for w in ln]
        lw_tot = sum(l_widths) + gap * (len(ln) - 1)
        x_cur = (W - lw_tot) / 2.0
        for w_obj, ww in zip(ln, l_widths):
            txt = w_obj["word"]
            is_active = (w_obj["start"] <= t < w_obj["end"] + 0.02)
            base_col = get_word_color(txt)
            # Active word pops in yellow/cyan brightness with subtle pill highlight
            if is_active:
                pill_pad_x, pill_pad_y = 10, 6
                pill_col = YELLOW if base_col == YELLOW else CYAN
                d.rounded_rectangle(
                    [x_cur - pill_pad_x, ly - 32 - pill_pad_y, x_cur + ww + pill_pad_x, ly + 32 + pill_pad_y],
                    radius=12,
                    fill=pill_col + (int(58 * alpha_k),),
                )
                use_font = font_sub_big if len(txt) < 12 else font_sub
                d.text((x_cur + ww / 2.0 + 2, ly + 3), txt, font=use_font, fill=(0, 0, 0, int(190 * alpha_k)), anchor="mm")
                d.text((x_cur + ww / 2.0, ly), txt, font=use_font, fill=(YELLOW if base_col == WHITE else base_col) + (int(255 * alpha_k),), anchor="mm")
            else:
                d.text((x_cur + ww / 2.0 + 2, ly + 3), txt, font=font_sub, fill=(0, 0, 0, int(165 * alpha_k)), anchor="mm")
                d.text((x_cur + ww / 2.0, ly), txt, font=font_sub, fill=base_col + (int(238 * alpha_k),), anchor="mm")
            x_cur += ww + gap

    overlay.alpha_composite(tmp)


def get_character_state(t, frame_idx):
    """Choreograph emotion, gaze, blinking, camera zoom, and robot scale/position per scene."""
    # Natural blink schedule (~every 2.8s, lasting ~0.16s)
    blink_times = [1.85, 4.70, 7.60, 10.90, 14.30, 17.50, 20.90, 24.40, 27.60]
    blink = 0.0
    for bt in blink_times:
        dt = abs(t - bt)
        if dt < 0.11:
            blink = max(blink, 1.0 - dt / 0.11)

    if t < 5.0:
        # Scene 1: quick camera push-in to surprised wide eyes!
        push = ease_out_cubic(min(1.0, t / 0.9))
        emotion = "surprised" if (t < 2.2 or t > 3.6) else "explaining"
        gaze = (0.35 if 1.4 < t < 2.8 else 0.0, -0.1)
        scale = lerp(0.84, 0.98, push) + 0.03 * math.sin(t * 2.5)
        y_off = lerp(65, 22, push)
        tilt = 1.8 * math.sin(t * 2.8)
    elif t < 12.0:
        local = t - 5.0
        emotion = "curious" if local < 2.6 else "explaining"
        gaze = (0.0, -0.55) if local < 3.2 else (0.15 * math.sin(t * 1.5), -0.35)
        scale = 0.87 + 0.015 * math.sin(t * 2.0)
        y_off = 120
        tilt = 2.0 * math.sin(t * 1.8)
    elif t < 20.0:
        local = t - 12.0
        emotion = "explaining"
        gaze = (0.28 * math.sin(local * 1.3), -0.25)
        scale = 0.89 + 0.018 * math.sin(t * 2.4)
        y_off = 115
        tilt = 2.4 * math.sin(t * 2.2)
    elif t < 26.0:
        local = t - 20.0
        # Shocked right before "lekin" (~22.8s)!
        emotion = "curious" if local < 2.4 else "surprised"
        gaze = (-0.45 if local < 1.3 else (0.45 if local < 2.4 else 0.0), -0.15)
        zoom = ease_out_cubic(min(1.0, max(0.0, (local - 2.4) / 0.35)))
        scale = lerp(0.86, 0.99, zoom)
        y_off = lerp(115, 45, zoom)
        tilt = -2.2 if local < 1.3 else (2.2 if local < 2.4 else 0.0)
    else:
        local = t - 26.0
        emotion = "warning" if local < 2.35 else "wink"
        gaze = (0.0, 0.0)
        scale = 0.94 + 0.02 * math.sin(t * 3.0)
        y_off = 52
        tilt = 1.6 * math.sin(t * 2.6)

    return emotion, gaze, blink, scale, y_off, tilt


def main():
    t0 = time.time()
    print("=== Rendering Sindhi AI Robot – Episode 001 (900 frames @ 1080x1920 30fps) ===")

    # Load locked character assets
    blank_robot = Image.open(os.path.join(CHAR_DIR, "character_front_blank_visor.png")).convert("RGBA")
    with open(os.path.join(CHAR_DIR, "character_rig", "rig_config.json")) as f:
        rig_cfg = json.load(f)
    vx, vy, vw, vh = rig_cfg["visor_bbox"]

    # Load exact narration timings & 30 FPS viseme analysis
    with open(os.path.join(EP_DIR, "narration_timings.json"), encoding="utf-8") as f:
        nar_meta = json.load(f)
    segments = nar_meta["segments"]

    with open(os.path.join(EP_DIR, "viseme_analysis.json")) as f:
        vis_data = json.load(f)["frames"]

    # Deterministic floating studio particles
    rng = np.random.default_rng(77)
    particles = [
        {
            "x": float(rng.uniform(0, W)),
            "y": float(rng.uniform(0, H)),
            "vx": float(rng.uniform(-14, 14)),
            "vy": float(rng.uniform(-32, -10)),
            "r": float(rng.uniform(2.5, 7.5)),
            "a": float(rng.uniform(45, 130)),
            "freq": float(rng.uniform(1.5, 4.0)),
            "phase": float(rng.uniform(0, 6.28)),
            "col": int(rng.integers(0, 3)),
        }
        for _ in range(38)
    ]

    # Output video stream piped directly to ffmpeg (fast, zero temp PNG disk bloat!)
    raw_mp4 = os.path.join(EP_DIR, "episode_001_video_only.mp4")
    final_mp4 = os.path.join(EXPORT_DIR, "Sindhi_AI_Robot_Episode_001_AI_Voice_Cloning.mp4")
    master_wav = os.path.join(EP_DIR, "master_mix_30s.wav")

    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{W}x{H}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-i", master_wav,
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", "48000",
        "-shortest",
        "-movflags", "+faststart",
        final_mp4,
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    for fi in range(TOTAL_FRAMES):
        t = fi / FPS
        vf = vis_data[fi]
        viseme = vf["viseme"]
        mouth_open = vf["mouth_open"]
        mouth_width = vf["mouth_width"]
        energy = vf["energy"]

        emotion, gaze, blink, base_scale, y_off, tilt = get_character_state(t, fi)

        # 1. Atmospheric studio background
        canvas = build_background(t, particles)

        # 2. Compose animated digital face onto locked Sindhi AI Robot body
        robot_frame = blank_robot.copy()
        face = render_visor_face(
            (vw, vh),
            emotion=emotion,
            viseme=viseme,
            mouth_open=mouth_open,
            mouth_width=mouth_width,
            blink=blink,
            gaze=gaze,
            energy=energy,
        )
        robot_frame.alpha_composite(face, (vx, vy))

        # Living motion: gentle float + audio-reactive speaking bounce + head/body tilt
        bounce_y = -math.sin(t * 2.3) * 11.0 - energy * 16.0
        scale = base_scale * (1.0 + energy * 0.025)
        r_size = int(1024 * scale)
        r_resized = robot_frame.resize((r_size, r_size), Image.Resampling.BILINEAR)
        r_rot = r_resized.rotate(tilt, resample=Image.Resampling.BILINEAR, expand=False)

        # Soft cyan ground contact shadow beneath feet
        shadow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow_layer)
        rx_pos = (W - r_size) // 2
        ry_pos = int(575 + y_off + bounce_y)
        foot_y = min(1560, ry_pos + int(r_size * 0.90))
        sd.ellipse((W // 2 - 220, foot_y - 24, W // 2 + 220, foot_y + 26), fill=(0, 8, 22, 130))
        # Subtle cyan backlight rim halo behind robot
        _, _, accent, _ = get_scene_mood(t)
        draw_glow_circle(shadow_layer, W // 2, ry_pos + int(r_size * 0.44), int(r_size * 0.34), accent, alpha=58)
        canvas.alpha_composite(shadow_layer)

        # Paste robot!
        canvas.alpha_composite(r_rot, (rx_pos, ry_pos))

        # 3. Holographic HUD props & effects
        hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_scene_hud(hud, t, energy)
        draw_header(hud, t)
        draw_subtitles(hud, t, segments)
        canvas.alpha_composite(hud)

        # Subtle smooth fade-in on very first 0.25s and gentle fade on final 0.15s
        frame_rgb = canvas.convert("RGB")
        if t < 0.22:
            arr = np.array(frame_rgb, dtype=np.float32) * (t / 0.22)
            frame_bytes = np.clip(arr, 0, 255).astype(np.uint8).tobytes()
        else:
            frame_bytes = frame_rgb.tobytes()

        proc.stdin.write(frame_bytes)
        if (fi + 1) % 150 == 0 or fi == 0:
            print(f"  rendered frame {fi + 1}/{TOTAL_FRAMES} ({t:.1f}s) elapsed={time.time() - t0:.1f}s")

    proc.stdin.close()
    stderr = proc.stderr.read().decode("utf-8", errors="replace")
    ret = proc.wait()
    if ret != 0:
        print("FFMPEG ERROR:", stderr)
        sys.exit(ret)

    size_mb = os.path.getsize(final_mp4) / (1024 * 1024)
    print(f"\nDONE! Exported: {final_mp4} ({size_mb:.2f} MB) in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
