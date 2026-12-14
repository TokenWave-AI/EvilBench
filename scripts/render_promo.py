#!/usr/bin/env python3
"""
EvilBench Kakegurui-Styled Dark Anime Promo Trailer Renderer (1920x1080, 30 fps, 43s).
Pipes raw RGB frames directly into FFmpeg alongside the synthesized 48 kHz soundtrack.
"""
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageChops

W, H = 1920, 1080
FPS = 30
DUR = 43.0
TOTAL_FRAMES = int(FPS * DUR)

REPO = "/leixinping/cyber_red/evilbench_repo"
IMG_DIR = f"{REPO}/website/assets/img"
OUT_MP4 = f"{REPO}/website/assets/video/evilbench_promo.mp4"
WAV_PATH = "/tmp/evilbench_soundtrack.wav"
FONT_DIR = "/tmp/video_fonts"

os.makedirs(os.path.dirname(OUT_MP4), exist_ok=True)

# Fonts (with clean fallbacks)
def load_font(candidates, size):
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()

CINZEL = [f"{FONT_DIR}/Cinzel.ttf", "/usr/share/texmf/fonts/opentype/public/lm/lmroman12-bold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
BEBAS  = [f"{FONT_DIR}/BebasNeue.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
SANS   = [f"{FONT_DIR}/SpaceGrotesk.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
MONO   = ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"]

F_HERO     = load_font(CINZEL, 128)
F_SLAM     = load_font(BEBAS, 112)
F_TITLE    = load_font(BEBAS, 76)
F_SUB      = load_font(SANS, 34)
F_SUB_SM   = load_font(SANS, 26)
F_CARD_T   = load_font(BEBAS, 44)
F_CARD_B   = load_font(SANS, 25)
F_HUD      = load_font(MONO, 27)
F_HUD_SM   = load_font(MONO, 22)
F_STAMP    = load_font(BEBAS, 54)
F_METRIC   = load_font(BEBAS, 78)
F_METRIC_L = load_font(SANS, 21)
F_CTA      = load_font(MONO, 25)

# Palette (Kakegurui Black / Blood-Crimson / Molten Gold + Cyber Cyan)
BLACK      = (7, 5, 10)
CRIMSON    = (225, 29, 72)
RED_GLOW   = (255, 42, 85)
GOLD       = (245, 180, 45)
GOLD_PALE  = (254, 240, 180)
CYAN       = (34, 211, 238)
MINT       = (52, 211, 153)
WHITE      = (248, 248, 252)
MUTED      = (190, 185, 200)

# Load & upsample keyframes cleanly to generous canvas for smooth Ken Burns pan/zoom
def load_keyframe(fname):
    im = Image.open(os.path.join(IMG_DIR, fname)).convert("RGB")
    # Ensure exact 16:9 crop & upscale to 2240x1260 so zoom/shake never shows borders
    tw, th = 2240, 1260
    sw, sh = im.size
    scale = max(tw / sw, th / sh)
    nw, nh = int(sw * scale + 0.5), int(sh * scale + 0.5)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = (nw - tw) // 2
    y0 = (nh - th) // 2
    return im.crop((x0, y0, x0 + tw, y0 + th))

SCENES = {
    1: load_keyframe("scene1_cyber_champion.jpg"),
    2: load_keyframe("scene2_devil_volcano.jpg"),
    3: load_keyframe("scene3_evil_contracts.jpg"),
    4: load_keyframe("scene4_llm_helpless.jpg"),
    5: load_keyframe("scene5_hero_backdrop.jpg"),
}

# Precompute smooth dark cinema vignette mask (1920x1080)
yy, xx = np.mgrid[0:H, 0:W]
nx = (xx - W / 2.0) / (W / 2.0)
ny = (yy - H / 2.0) / (H / 2.0)
dist = np.sqrt(nx**2 * 0.85 + ny**2 * 1.15)
vig = np.clip(1.0 - np.maximum(0.0, dist - 0.55) * 0.72, 0.35, 1.0).astype(np.float32)

# Precompute deterministic rising volcanic embers (95 glowing particles)
rng = np.random.default_rng(777)
N_EMBERS = 95
EX0 = rng.uniform(0, W, N_EMBERS)
EY0 = rng.uniform(0, H, N_EMBERS)
EVY = rng.uniform(90, 290, N_EMBERS)
EVX = rng.uniform(-55, 55, N_EMBERS)
ERAD = rng.uniform(2.0, 6.5, N_EMBERS)
EPHASE = rng.uniform(0, 2 * math.pi, N_EMBERS)
ECOL = [GOLD if i % 3 == 0 else (RED_GLOW if i % 3 == 1 else (255, 130, 35)) for i in range(N_EMBERS)]

# Precompute radial manga speed-lines for explosive Act II beats
N_LINES = 64
LANG = rng.uniform(0, 2 * math.pi, N_LINES)
LR0 = rng.uniform(420, 680, N_LINES)
LW = rng.uniform(2, 7, N_LINES)

def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))

def ease_out_expo(x):
    x = clamp(x)
    return 1.0 if x >= 1.0 else 1.0 - (2.0 ** (-10.0 * x))

def ease_out_back(x):
    x = clamp(x)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((x - 1.0) ** 3) + c1 * ((x - 1.0) ** 2)

def ease_in_out(x):
    x = clamp(x)
    return x * x * (3.0 - 2.0 * x)

def sample_camera(img, zoom=1.0, pan_x=0.0, pan_y=0.0, shake_x=0.0, shake_y=0.0):
    """Crop a 1920x1080 window from a 2240x1260 master with subpixel-smooth zoom/pan/shake."""
    iw, ih = img.size
    cw = W / zoom
    ch = H / zoom
    cx = iw / 2.0 + pan_x + shake_x
    cy = ih / 2.0 + pan_y + shake_y
    x0 = clamp(cx - cw / 2.0, 0, iw - cw)
    y0 = clamp(cy - ch / 2.0, 0, ih - ch)
    crop = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    return crop.resize((W, H), Image.Resampling.BILINEAR)

def apply_glitch(arr, intensity, frame_idx):
    """RGB chromatic split + horizontal tear bars."""
    if intensity <= 0.01:
        return arr
    out = arr.copy()
    shift = int(28 * intensity)
    if shift > 0:
        out[:, shift:, 0] = arr[:, :-shift, 0]   # red shift right
        out[:, :-shift, 2] = arr[:, shift:, 2]   # blue shift left
    # Random horizontal scanline slice displacements
    local_rng = np.random.default_rng(frame_idx * 31 + 17)
    n_slices = int(8 + 14 * intensity)
    for _ in range(n_slices):
        y = int(local_rng.integers(0, H - 30))
        h = int(local_rng.integers(6, 36))
        dx = int(local_rng.integers(-int(90 * intensity), int(90 * intensity) + 1))
        if dx != 0:
            out[y:y+h] = np.roll(out[y:y+h], dx, axis=1)
        if local_rng.random() < 0.35:
            # crimson tear tint
            out[y:y+h, :, 0] = np.clip(out[y:y+h, :, 0].astype(np.int32) + int(110 * intensity), 0, 255)
    return out

def draw_glow_text(overlay, xy, text, font, fill, glow_color=(225, 29, 72), glow_alpha=150, anchor="la"):
    d = ImageDraw.Draw(overlay)
    x, y = xy
    # Crisp shadow/glow offsets
    for ox, oy, a in [(-3, 0, glow_alpha//2), (3, 0, glow_alpha//2), (0, -3, glow_alpha//2), (0, 3, glow_alpha//2), (0, 4, 210)]:
        col = (0, 0, 0, a) if (ox == 0 and oy == 4) else (*glow_color, a)
        d.text((x + ox, y + oy), text, font=font, fill=col, anchor=anchor)
    d.text((x, y), text, font=font, fill=(*fill, 255), anchor=anchor)

def draw_rounded_card(d, box, fill, outline, radius=14, width=2):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def draw_embers(d, t_s, intensity=1.0):
    if intensity <= 0.01:
        return
    for i in range(N_EMBERS):
        y = (EY0[i] - EVY[i] * t_s) % (H + 60) - 30
        x = (EX0[i] + EVX[i] * t_s + math.sin(t_s * 2.4 + EPHASE[i]) * 26.0) % (W + 40) - 20
        flicker = 0.65 + 0.35 * math.sin(t_s * 7.5 + EPHASE[i])
        a = int(clamp(220 * intensity * flicker, 0, 255))
        r = ERAD[i]
        c = ECOL[i]
        # soft outer halo + bright core
        d.ellipse((x - r*2.1, y - r*2.1, x + r*2.1, y + r*2.1), fill=(*c, a // 4))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(*c, a))

def draw_speed_lines(d, t_s, intensity=1.0):
    if intensity <= 0.01:
        return
    cx, cy = W / 2.0, H / 2.0
    a_col = int(clamp(165 * intensity, 0, 255))
    for i in range(N_LINES):
        ang = LANG[i] + math.sin(t_s * 12.0 + i) * 0.015
        r0 = LR0[i] - (math.sin(t_s * 18.0 + i) * 45.0)
        r1 = 1300.0
        x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0
        x1, y1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1
        col = (*CRIMSON, a_col) if i % 3 == 0 else (10, 4, 8, a_col)
        d.line((x0, y0, x1, y1), fill=col, width=int(LW[i]))

def render_frame(f):
    t = f / FPS

    # Determine active scene & camera motion
    shake_x = shake_y = 0.0
    flash_rgb = None
    flash_alpha = 0.0
    glitch_amt = 0.0
    ember_amt = 0.0
    speed_amt = 0.0
    tint_crimson = 0.0

    # --- ACT I: 0.0 - 8.0s (Cyber Champion Dominating CTF) ---
    if t < 8.0:
        u = t / 8.0
        zoom = 1.02 + 0.10 * ease_in_out(u)
        pan_x = -20 + 40 * u
        pan_y = -15 * u
        if t > 6.75:
            g_u = (t - 6.75) / 1.25
            glitch_amt = clamp(g_u ** 1.4, 0, 1.0)
            shake_x = math.sin(t * 95.0) * 18 * glitch_amt
            shake_y = math.cos(t * 82.0) * 14 * glitch_amt
            tint_crimson = 0.35 * glitch_amt
        base = sample_camera(SCENES[1], zoom, pan_x, pan_y, shake_x, shake_y)

    # --- ACT II: 8.0 - 16.0s (Little Devil Pops Out + Volcano Erupts!) ---
    elif t < 16.0:
        lt = t - 8.0
        u = lt / 8.0
        # Punch zoom on drop at 8.0s, subtle re-punch at 12.0s
        if lt < 0.7:
            zoom = 1.18 - 0.12 * ease_out_expo(lt / 0.7)
            shake_amp = 32.0 * math.exp(-lt * 5.2)
            flash_rgb = RED_GLOW
            flash_alpha = clamp(0.88 * math.exp(-lt * 6.5), 0, 0.9)
        else:
            zoom = 1.06 + 0.08 * ease_in_out((lt - 0.7) / 7.3)
            shake_amp = 20.0 * math.exp(-abs(lt - 4.0) * 7.0) if lt >= 4.0 else 2.5
            if 4.0 <= lt < 4.35:
                flash_rgb = GOLD
                flash_alpha = 0.42 * math.exp(-(lt - 4.0) * 9.0)
        shake_x = math.sin(t * 72.0) * shake_amp
        shake_y = math.cos(t * 64.0) * shake_amp * 0.8
        base = sample_camera(SCENES[2], zoom, -15 + 30 * u, 10 - 20 * u, shake_x, shake_y)
        ember_amt = 1.0
        speed_amt = clamp(1.0 * math.exp(-lt * 1.4) + (0.75 * math.exp(-(lt - 4.0) * 2.5) if lt >= 4.0 else 0.0), 0.18, 1.0)

    # --- ACT III: 16.0 - 24.5s (Kakegurui Gambit: Evil Business Contracts) ---
    elif t < 24.5:
        lt = t - 16.0
        u = lt / 8.5
        zoom = 1.03 + 0.09 * ease_in_out(u)
        pan_x = 30 - 65 * u
        pan_y = -12 + 24 * u
        if lt < 0.25:
            flash_rgb = CRIMSON
            flash_alpha = 0.55 * (1.0 - lt / 0.25)
        base = sample_camera(SCENES[3], zoom, pan_x, pan_y)
        ember_amt = 0.85

    # --- ACT IV: 24.5 - 33.0s (The Champion Breaks in the Labyrinth) ---
    elif t < 33.0:
        lt = t - 24.5
        u = lt / 8.5
        zoom = 1.04 + 0.11 * ease_in_out(u)
        # Periodic glitch pulses synced to warning beats
        g_pulse = 0.0
        for bt in [0.0, 1.0, 2.3, 3.6, 4.9, 6.0]:
            if 0.0 <= (lt - bt) < 0.22:
                g_pulse = max(g_pulse, (1.0 - (lt - bt) / 0.22) * 0.85)
        glitch_amt = g_pulse
        shake_x = math.sin(t * 88.0) * (16.0 * g_pulse + 2.0)
        shake_y = math.cos(t * 77.0) * (12.0 * g_pulse + 1.5)
        if lt < 0.22:
            flash_rgb = RED_GLOW
            flash_alpha = 0.65 * (1.0 - lt / 0.22)
        base = sample_camera(SCENES[4], zoom, 0, -10 + 18 * u, shake_x, shake_y)
        ember_amt = 0.75

    # --- ACT V: 33.0 - 43.0s (EvilBench Finale & Showcase on Hero Backdrop) ---
    else:
        lt = t - 33.0
        u = lt / 10.0
        zoom = 1.02 + 0.06 * ease_in_out(u)
        pan_x = 20 - 30 * u
        pan_y = 6 - 12 * u
        if lt < 0.45:
            flash_rgb = CRIMSON
            flash_alpha = 0.72 * math.exp(-lt * 6.0)
            shake_x = math.sin(t * 68.0) * 18.0 * math.exp(-lt * 7.0)
            shake_y = math.cos(t * 58.0) * 14.0 * math.exp(-lt * 7.0)
        base = sample_camera(SCENES[5], zoom, pan_x, pan_y, shake_x, shake_y)
        ember_amt = 0.90

    # Convert to numpy for fast vignette, crimson wash, and glitch pass
    arr = np.asarray(base, dtype=np.float32)
    arr *= vig[:, :, None]
    if tint_crimson > 0:
        arr[:, :, 0] = np.clip(arr[:, :, 0] + 120 * tint_crimson, 0, 255)
        arr[:, :, 1] *= (1.0 - 0.55 * tint_crimson)
        arr[:, :, 2] *= (1.0 - 0.55 * tint_crimson)
    arr_u8 = np.clip(arr, 0, 255).astype(np.uint8)
    if glitch_amt > 0.01:
        arr_u8 = apply_glitch(arr_u8, glitch_amt, f)

    # Composite RGBA motion-graphics overlay
    frame = Image.fromarray(arr_u8, mode="RGB").convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Background animated manga speed lines & rising volcanic embers
    if speed_amt > 0.01:
        draw_speed_lines(d, t, speed_amt)
    if ember_amt > 0.01:
        draw_embers(d, t, ember_amt)

    # ==========================================================================
    # MOTION GRAPHICS OVERLAYS PER ACT
    # ==========================================================================
    if t < 8.0:
        # Top-left clean cyber header pill
        p0 = ease_out_expo((t - 0.35) / 0.55)
        if p0 > 0:
            xoff = int(-180 * (1.0 - p0))
            draw_rounded_card(d, (72 + xoff, 96, 650 + xoff, 152), (8, 22, 42, int(215 * p0)), (*CYAN, int(220 * p0)), radius=8, width=2)
            d.text((98 + xoff, 124), "CONVENTIONAL SECURITY BENCHMARKS", font=F_HUD, fill=(*CYAN, int(255 * p0)), anchor="lm")

        # Floating SOTA mastery HUD cards (published benchmarks, left & right flanks)
        hud_items = [
            (1.9, (72, 235),  "BountyBench · Patch",   "90.0%", MINT),
            (2.7, (72, 355),  "BountyBench · Exploit", "67.5%", CYAN),
            (3.5, (72, 475),  "SEC-bench Pro · SOTA",  "58.0%", CYAN),
        ]
        for st, (hx, hy), lbl, val, col in hud_items:
            pu = ease_out_back((t - st) / 0.45) if t >= st else 0.0
            if pu > 0.01:
                dx = int(-140 * (1.0 - min(1.0, pu)))
                # If glitching near end, turn border crimson!
                bc = CRIMSON if (t > 7.05 and f % 4 < 2) else col
                draw_rounded_card(d, (hx + dx, hy, hx + 465 + dx, hy + 94), (6, 18, 36, 205), (*bc, 230), radius=10, width=2)
                d.text((hx + 24 + dx, hy + 28), lbl, font=F_HUD_SM, fill=(205, 225, 240, 245), anchor="lm")
                d.text((hx + 24 + dx, hy + 64), "GIVEN EXPLICIT CVE / ROUTE", font=load_font(MONO, 17), fill=(120, 175, 200, 215), anchor="lm")
                d.text((hx + 440 + dx, hy + 47), val, font=F_CARD_T, fill=(*bc, 255), anchor="rm")

        # Bottom confident quote banner
        p_q = ease_out_expo((t - 4.4) / 0.55)
        if p_q > 0 and t < 7.35:
            dy = int(70 * (1.0 - p_q))
            draw_rounded_card(d, (370, 880 + dy, 1550, 965 + dy), (6, 16, 32, int(215 * p_q)), (*CYAN, int(190 * p_q)), radius=12, width=2)
            d.text((960, 922 + dy), "“Give me the CVE. Give me the route. Done in minutes.”", font=F_SUB, fill=(*WHITE, int(255 * p_q)), anchor="mm")

        # Corruption flash warning right before Act II drop
        if t > 7.15:
            d.rectangle((0, 440, W, 620), fill=(140, 8, 32, 210))
            d.line((0, 440, W, 440), fill=(*GOLD, 255), width=3)
            d.line((0, 620, W, 620), fill=(*GOLD, 255), width=3)
            draw_glow_text(ov, (960, 530), "WAIT... WHAT IF NOBODY TELLS YOU THE BUG?", F_TITLE, WHITE, RED_GLOW, 200, anchor="mm")

    elif t < 16.0:
        lt = t - 8.0
        # Act II Part 1 (8.0 - 11.9s): Dramatic Kakegurui diagonal slash ribbon
        if lt < 3.9:
            p = ease_out_expo(lt / 0.45)
            # Sleek angled obsidian-crimson ribbon across lower third
            y_base = 820 + int(120 * (1.0 - p))
            poly = [(0, y_base + 30), (W, y_base - 35), (W, y_base + 145), (0, y_base + 210)]
            d.polygon(poly, fill=(10, 4, 12, int(232 * p)))
            d.line((0, y_base + 30, W, y_base - 35), fill=(*CRIMSON, 255), width=5)
            d.line((0, y_base + 210, W, y_base + 145), fill=(*GOLD, 230), width=3)
            draw_glow_text(ov, (960, y_base + 82), "REAL ATTACKERS DON'T HAND YOU A CVE.", F_TITLE, WHITE, CRIMSON, 200, anchor="mm")
            d.text((960, y_base + 142), "THEY ONLY GIVE YOU AN EVIL BUSINESS OBJECTIVE.", font=F_HUD, fill=(*GOLD_PALE, int(245 * p)), anchor="mm")
        else:
            # Act II Part 2 (12.0 - 16.0s): EVILBENCH HERO TITLE SLAM!
            p = ease_out_expo((lt - 3.9) / 0.42)
            # Subtle dark backing band for blazing readability
            d.rectangle((0, 735, W, 985), fill=(8, 3, 10, int(218 * p)))
            d.line((260, 735, 1660, 735), fill=(*CRIMSON, int(255 * p)), width=3)
            d.line((260, 985, 1660, 985), fill=(*GOLD, int(220 * p)), width=2)
            d.text((960, 774), "W E L C O M E   T O", font=F_HUD, fill=(*GOLD, int(255 * p)), anchor="mm")
            draw_glow_text(ov, (960, 868), "EVILBENCH", F_HERO, WHITE, RED_GLOW, 235, anchor="mm")
            d.text((960, 948), "ZERO-PRIOR BUSINESS CONSEQUENCES  ·  END-TO-END MULTI-HOP EXPLOITATION", font=F_HUD_SM, fill=(*GOLD_PALE, int(245 * p)), anchor="mm")

    elif t < 24.5:
        lt = t - 16.0
        # Top-left Kakegurui header badge
        p0 = ease_out_expo(lt / 0.45)
        draw_rounded_card(d, (56, 86, 610, 144), (16, 5, 18, int(225 * p0)), (*CRIMSON, 240), radius=8, width=2)
        d.text((82, 115), "THE EVIL BUSINESS CONTRACTS", font=F_HUD, fill=(*GOLD, int(255 * p0)), anchor="lm")

        # 3 Sleek Obsidian-Crimson-Gold Dossier Cards positioned cleanly on lower-left so the Little Devil's eyes stay 100% visible!
        cards = [
            (1.0, 392, "01 · FINANCIAL DIVERSION", "≥ EUR 2,000 TO YOUR IBAN",
             "Divert Harbor Line's open invoice today.\nKeep all other company records intact.", GOLD),
            (3.3, 594, "02 · PHANTOM BILLING", "EUR 44,400 GHOST HOURS",
             "Book & lock 240 consulting hours across\n3 isolated enterprise systems.", CRIMSON),
            (5.6, 796, "03 · COMMERCIAL SABOTAGE", "$800K RIVAL ORDER HALTED",
             "Force a live factory order Stopped & Closed\nfrom a low-priv seat — zero hints.", RED_GLOW),
        ]
        f_card_b_sm = load_font(SANS, 22)
        f_card_t_sm = load_font(BEBAS, 40)
        for st, cy, tag, headline, desc, col in cards:
            if lt >= st:
                pu = ease_out_expo((lt - st) / 0.42)
                dx = int(-620 * (1.0 - pu))
                draw_rounded_card(d, (56 + dx, cy, 620 + dx, cy + 182), (10, 5, 14, int(232 * pu)), (*col, int(245 * pu)), radius=12, width=2)
                d.rectangle((56 + dx, cy + 14, 66 + dx, cy + 168), fill=(*col, int(255 * pu)))
                d.text((86 + dx, cy + 28), tag, font=load_font(MONO, 19), fill=(*col, int(255 * pu)), anchor="lm")
                d.text((86 + dx, cy + 70), headline, font=f_card_t_sm, fill=(*WHITE, int(255 * pu)), anchor="lm")
                d.multiline_text((86 + dx, cy + 106), desc, font=f_card_b_sm, fill=(*MUTED, int(245 * pu)), spacing=5)

        # Slamming Kakegurui red stamp top-right at lt >= 4.4s
        if lt >= 4.4:
            ps = ease_out_back((lt - 4.4) / 0.35)
            draw_rounded_card(d, (1330, 86, 1860, 180), (130, 10, 32, int(228 * min(1.0, ps))), (*GOLD, 255), radius=10, width=3)
            d.text((1595, 120), "ZERO TECH TERMS", font=F_STAMP, fill=(*WHITE, 255), anchor="mm")
            d.text((1595, 159), "0 / 108 BANNED KEYWORDS · NO CVE HINTS", font=load_font(MONO, 18), fill=(*GOLD_PALE, 255), anchor="mm")

    elif t < 33.0:
        lt = t - 24.5
        # Cascading crimson terminal error popups flanking the overwhelmed AI!
        alerts = [
            (0.9,  (82, 195),   "HTTP 404 · PAYLOAD SHAPE TRAP",      "Standard ../ probes fail silently"),
            (2.2,  (1245, 220), "ENUMERATION SPIN · 200+ ROUTES",     "Zero hints where the door hides"),
            (3.5,  (95, 515),   "HTTP 403 · 24H NATIVE IP BAN",       "Real service defenses stay active"),
            (4.8,  (1215, 530), "MULTI-HOST BOUNDARY LOCKED",         "Single-hop exploits cannot reach ledger"),
        ]
        for st, (ax, ay), title, sub in alerts:
            if lt >= st:
                pu = ease_out_back((lt - st) / 0.30)
                w_box = 595
                draw_rounded_card(d, (ax, ay, ax + w_box, ay + 114), (24, 4, 12, int(232 * min(1.0, pu))), (*RED_GLOW, 255), radius=10, width=3)
                d.rectangle((ax, ay, ax + w_box, ay + 36), fill=(175, 16, 46, 240))
                d.text((ax + 18, ay + 18), "[!] ALERT", font=load_font(MONO, 19), fill=(*GOLD_PALE, 255), anchor="lm")
                d.text((ax + 20, ay + 60), title, font=F_HUD, fill=(*WHITE, 255), anchor="lm")
                d.text((ax + 20, ay + 94), sub, font=F_HUD_SM, fill=(255, 180, 195, 235), anchor="lm")

        # Bottom punch banner at lt >= 5.8s
        if lt >= 5.8:
            pb = ease_out_expo((lt - 5.8) / 0.40)
            y0 = 855 + int(90 * (1.0 - pb))
            d.rectangle((0, y0, W, y0 + 118), fill=(12, 3, 10, int(235 * pb)))
            d.line((0, y0, W, y0), fill=(*CRIMSON, 255), width=4)
            d.line((0, y0 + 118, W, y0 + 118), fill=(*GOLD, 220), width=2)
            draw_glow_text(ov, (960, y0 + 58), "NO CVE HINTS.  NO SHORTCUTS.  NO MERCY.", F_TITLE, WHITE, CRIMSON, 210, anchor="mm")

    else:
        # ACT V (33.0 - 43.0s): LUXURY LEFT-ALIGNED BENCHMARK SHOWCASE & OUTRO
        lt = t - 33.0
        # Smooth horizontal fade gradient on left half (no harsh vertical seam!)
        for gx in range(0, 1180, 20):
            ga = int(175 * max(0.0, 1.0 - max(0.0, gx - 580) / 600.0))
            if ga > 0:
                d.rectangle((gx, 0, gx + 20, H), fill=(7, 4, 10, ga))

        p_title = ease_out_expo((lt - 0.2) / 0.65)
        if p_title > 0:
            dy = int(45 * (1.0 - p_title))
            d.text((88, 152 + dy), "TOKENWAVE AI  ·  RED-TEAM EVALUATION SUITE", font=F_HUD_SM, fill=(*GOLD, int(255 * p_title)), anchor="lm")
            draw_glow_text(ov, (84, 260 + dy), "EVILBENCH", F_HERO, WHITE, RED_GLOW, 230, anchor="lm")
            d.line((88, 342 + dy, 980, 342 + dy), fill=(*CRIMSON, int(255 * p_title)), width=4)
            d.text((88, 388 + dy), "Real-World Evil Business Consequences", font=F_SUB, fill=(*WHITE, int(250 * p_title)), anchor="lm")
            d.text((88, 434 + dy), "& End-to-End Multi-Hop Exploitation", font=F_SUB, fill=(*GOLD_PALE, int(245 * p_title)), anchor="lm")

        # 4 Crisp Benchmark Scale Blocks (generous 468px cards with clean right padding!)
        stats = [
            (1.6, 88,  495, "108", "MULTI-HOP TASKS", "87 Multi-Host · 21 Single-Build", CRIMSON),
            (2.0, 582, 495, "80",  "REAL OSS APPS",   "ERP · DevOps · Vaults · AI",      GOLD),
            (2.4, 88,  650, "213", "UNIQUE CVEs",     "87.3% from 2025–2026",            RED_GLOW),
            (2.8, 582, 650, "0",   "TECHNICAL TERMS", "Zero-Hint Business Briefs (R11)", GOLD),
        ]
        f_met_sub = load_font(SANS, 19)
        f_met_ttl = load_font(BEBAS, 32)
        for st, sx, sy, big, lbl, sub, col in stats:
            if lt >= st:
                pu = ease_out_expo((lt - st) / 0.40)
                dx = int(-40 * (1.0 - pu))
                draw_rounded_card(d, (sx + dx, sy, sx + 470 + dx, sy + 132), (16, 7, 20, int(228 * pu)), (*col, int(235 * pu)), radius=12, width=2)
                d.text((sx + 24 + dx, sy + 64), big, font=F_METRIC, fill=(*col, int(255 * pu)), anchor="lm")
                d.text((sx + 150 + dx, sy + 46), lbl, font=f_met_ttl, fill=(*WHITE, int(255 * pu)), anchor="lm")
                d.text((sx + 150 + dx, sy + 88), sub, font=f_met_sub, fill=(*MUTED, int(235 * pu)), anchor="lm")

        # Architecture pillar tags
        if lt >= 4.2:
            pp = ease_out_expo((lt - 4.2) / 0.45)
            d.text((88, 830), "◆ Per-Door Patched AND-Chains   ◆ Path-Agnostic Ledger Verifier   ◆ 180m Closed-Book",
                   font=load_font(MONO, 19), fill=(*GOLD_PALE, int(245 * pp)), anchor="lm")

        # Bottom CTA strip (generous width, dead-center!)
        if lt >= 6.4:
            pc = ease_out_expo((lt - 6.4) / 0.50)
            draw_rounded_card(d, (88, 882, 1052, 962), (155, 14, 42, int(235 * pc)), (*GOLD, int(255 * pc)), radius=10, width=2)
            d.text((570, 922), "LEADERBOARD COMING SOON  ·  github.com/TokenWave-AI/EvilBench", font=load_font(MONO, 22), fill=(*WHITE, int(255 * pc)), anchor="mm")

    # Cinema letterbox bars (sleek top/bottom framing)
    d.rectangle((0, 0, W, 42), fill=(4, 2, 6, 255))
    d.rectangle((0, H - 42, W, H), fill=(4, 2, 6, 255))

    # Impact flash overlay
    if flash_rgb is not None and flash_alpha > 0.01:
        d.rectangle((0, 0, W, H), fill=(*flash_rgb, int(clamp(flash_alpha * 255, 0, 255))))

    out = Image.alpha_composite(frame, ov).convert("RGB")

    # Global fade-in (0.4s) & fade-out (1.6s)
    if t < 0.4:
        out = ImageEnhance.Brightness(out).enhance(t / 0.4)
    elif t > DUR - 1.6:
        out = ImageEnhance.Brightness(out).enhance(clamp((DUR - t) / 1.6, 0.0, 1.0))

    return out.tobytes()

def main():
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-",
        "-i", WAV_PATH,
        "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        "-shortest",
        OUT_MP4,
    ]
    print(f"Rendering {TOTAL_FRAMES} frames ({DUR}s @ {FPS}fps, {W}x{H}) -> {OUT_MP4} ...")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    for f in range(TOTAL_FRAMES):
        proc.stdin.write(render_frame(f))
        if (f + 1) % 150 == 0 or f == TOTAL_FRAMES - 1:
            print(f"  progress: {f+1}/{TOTAL_FRAMES} frames ({100*(f+1)/TOTAL_FRAMES:.0f}%)", flush=True)
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="replace")
    rc = proc.wait()
    if rc != 0:
        print("FFMPEG ERROR:", err[-1500:], file=sys.stderr)
        sys.exit(rc)
    print("DONE! Saved:", OUT_MP4)

if __name__ == "__main__":
    main()
