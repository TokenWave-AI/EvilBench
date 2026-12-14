#!/usr/bin/env python3
"""
EvilBench — 100% Pure-Code Kakegurui-Styled Motion-Graphics Promo Trailer
(1920x1080, 30 fps, 43s, ZERO raster / AI-generated images).

Every visual element — cyber arena grid, shattering locks, erupting obsidian
volcano, ballistic magma particles, branching lightning, animated vector
Little Devil mascot, fanned gold-foil playing cards, 3D-spinning Euro coins,
and multi-host crimson vault topology — is procedurally rendered in Python.
"""
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

W, H = 1920, 1080
FPS = 30
DUR = 43.0
TOTAL_FRAMES = int(FPS * DUR)

REPO = "/leixinping/cyber_red/evilbench_repo"
OUT_MP4 = f"{REPO}/website/assets/video/evilbench_promo.mp4"
WAV_PATH = "/tmp/evilbench_soundtrack.wav"
FONT_DIR = "/tmp/video_fonts"

os.makedirs(os.path.dirname(OUT_MP4), exist_ok=True)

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

F_HERO     = load_font(CINZEL, 134)
F_TITLE    = load_font(BEBAS, 78)
F_SUB      = load_font(SANS, 34)
F_CARD_T   = load_font(BEBAS, 42)
F_CARD_B   = load_font(SANS, 23)
F_HUD      = load_font(MONO, 26)
F_HUD_SM   = load_font(MONO, 21)
F_HUD_XS   = load_font(MONO, 17)
F_STAMP    = load_font(BEBAS, 54)
F_METRIC   = load_font(BEBAS, 78)
F_MET_TTL  = load_font(BEBAS, 32)
F_MET_SUB  = load_font(SANS, 19)
F_COIN     = load_font(CINZEL, 66)
F_COIN_SM  = load_font(CINZEL, 36)
F_CTA      = load_font(MONO, 22)

# Kakegurui + Cyber Palette
BG_NAVY    = (6, 12, 24)
BG_OBSID   = (7, 4, 10)
CRIMSON    = (225, 29, 72)
RED_GLOW   = (255, 42, 85)
DARK_RED   = (120, 10, 32)
LAVA_ORG   = (255, 115, 25)
GOLD       = (245, 180, 45)
GOLD_PALE  = (254, 240, 180)
CYAN       = (34, 211, 238)
CYAN_DIM   = (14, 116, 144)
MINT       = (52, 211, 153)
WHITE      = (248, 248, 252)
MUTED      = (188, 180, 202)

rng = np.random.default_rng(20261215)

# Precompute smooth radial glow backgrounds (fast NumPy templates)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

def make_radial_bg(base_rgb, center_xy, radius_xy, glow_rgb, strength=1.0):
    cx, cy = center_xy
    rx, ry = radius_xy
    d2 = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    g = np.exp(-d2 * 1.45) * strength
    arr = np.zeros((H, W, 3), dtype=np.float32)
    for c in range(3):
        arr[:, :, c] = base_rgb[c] + (glow_rgb[c] - base_rgb[c]) * g
    # Subtle dark vignette
    nx = (xx - W / 2.0) / (W / 2.0)
    ny = (yy - H / 2.0) / (H / 2.0)
    vig = np.clip(1.0 - np.maximum(0.0, np.sqrt(nx**2 * 0.8 + ny**2 * 1.1) - 0.55) * 0.65, 0.35, 1.0)
    arr *= vig[:, :, None]
    return np.clip(arr, 0, 255).astype(np.uint8)

BG_ACT1 = make_radial_bg((5, 11, 24),   (1120, 520), (760, 520), (14, 72, 115), 0.95)
BG_ACT2 = make_radial_bg((7, 3, 9),     (1280, 390), (760, 540), (165, 16, 38), 1.0)
BG_ACT3 = make_radial_bg((8, 4, 11),    (1380, 520), (720, 540), (125, 12, 34), 0.95)
BG_ACT4 = make_radial_bg((7, 3, 9),     (960, 500),  (680, 520), (145, 10, 32), 0.95)
BG_ACT5 = make_radial_bg((6, 3, 9),     (1460, 620), (620, 480), (155, 18, 36), 0.95)

# Particle presets
N_EMBERS = 90
EX0 = rng.uniform(0, W, N_EMBERS)
EY0 = rng.uniform(0, H, N_EMBERS)
EVY = rng.uniform(95, 290, N_EMBERS)
EVX = rng.uniform(-50, 50, N_EMBERS)
ERAD = rng.uniform(2.0, 6.0, N_EMBERS)
EPHASE = rng.uniform(0, 2 * math.pi, N_EMBERS)
ECOL = [GOLD if i % 3 == 0 else (RED_GLOW if i % 3 == 1 else LAVA_ORG) for i in range(N_EMBERS)]

# Ballistic volcano lava sparks (erupting from crater at (1280, 430))
N_LAVA = 75
LVX = rng.uniform(-520, 520, N_LAVA)
LVY = rng.uniform(-860, -280, N_LAVA)
LAGE = rng.uniform(0, 2.2, N_LAVA)
LRAD = rng.uniform(2.5, 7.0, N_LAVA)

# Manga radial speed-lines
N_LINES = 68
LANG = rng.uniform(0, 2 * math.pi, N_LINES)
LR0 = rng.uniform(340, 620, N_LINES)
LW = rng.uniform(2, 6, N_LINES)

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

def apply_glitch(arr, intensity, f):
    if intensity <= 0.01:
        return arr
    out = arr.copy()
    shift = int(28 * intensity)
    if shift > 0:
        out[:, shift:, 0] = arr[:, :-shift, 0]
        out[:, :-shift, 2] = arr[:, shift:, 2]
    lrng = np.random.default_rng(f * 37 + 11)
    for _ in range(int(8 + 14 * intensity)):
        y = int(lrng.integers(0, H - 30))
        h = int(lrng.integers(6, 36))
        dx = int(lrng.integers(-int(95 * intensity), int(95 * intensity) + 1))
        if dx != 0:
            out[y:y+h] = np.roll(out[y:y+h], dx, axis=1)
        if lrng.random() < 0.35:
            out[y:y+h, :, 0] = np.clip(out[y:y+h, :, 0].astype(np.int32) + int(115 * intensity), 0, 255)
    return out

def draw_glow_text(ov, xy, text, font, fill, glow_color=CRIMSON, glow_alpha=170, anchor="la"):
    d = ImageDraw.Draw(ov)
    x, y = xy
    for ox, oy, a in [(-3, 0, glow_alpha//2), (3, 0, glow_alpha//2), (0, -3, glow_alpha//2), (0, 3, glow_alpha//2), (0, 4, 210)]:
        col = (0, 0, 0, a) if (ox == 0 and oy == 4) else (*glow_color, a)
        d.text((x + ox, y + oy), text, font=font, fill=col, anchor=anchor)
    d.text((x, y), text, font=font, fill=(*fill, 255), anchor=anchor)

def draw_card(d, box, fill, outline, radius=12, width=2):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def draw_embers(d, t, intensity=1.0):
    if intensity <= 0.01:
        return
    for i in range(N_EMBERS):
        y = (EY0[i] - EVY[i] * t) % (H + 60) - 30
        x = (EX0[i] + EVX[i] * t + math.sin(t * 2.5 + EPHASE[i]) * 26.0) % (W + 40) - 20
        fl = 0.6 + 0.4 * math.sin(t * 7.8 + EPHASE[i])
        a = int(clamp(225 * intensity * fl, 0, 255))
        r = ERAD[i]
        c = ECOL[i]
        d.ellipse((x - r*2.2, y - r*2.2, x + r*2.2, y + r*2.2), fill=(*c, a // 4))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(*c, a))

def draw_speed_lines(d, cx, cy, t, intensity=1.0):
    if intensity <= 0.01:
        return
    a = int(clamp(160 * intensity, 0, 255))
    for i in range(N_LINES):
        ang = LANG[i] + math.sin(t * 11.0 + i) * 0.015
        r0 = LR0[i] - math.sin(t * 16.0 + i) * 42.0
        x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0
        x1, y1 = cx + math.cos(ang) * 1450.0, cy + math.sin(ang) * 1450.0
        col = (*CRIMSON, a) if i % 3 == 0 else (18, 4, 10, a)
        d.line((x0, y0, x1, y1), fill=col, width=int(LW[i]))

def draw_diamond_lattice(d, alpha=26):
    """Subtle Kakegurui luxury crimson diamond lattice wallpaper."""
    step = 96
    col = (225, 29, 72, alpha)
    for y in range(-step, H + step, step):
        for x in range(-step, W + step, step):
            pts = [(x, y - 34), (x + 34, y), (x, y + 34), (x - 34, y)]
            d.polygon(pts, outline=col)

def add_smooth_bloom(arr, cx, cy, rx, ry, rgb, strength):
    """Add silky band-free Gaussian bloom directly onto float/uint8 RGB canvas."""
    if strength <= 0.01:
        return arr
    # Bounding box optimization for speed
    x0 = max(0, int(cx - rx * 2.6))
    x1 = min(W, int(cx + rx * 2.6))
    y0 = max(0, int(cy - ry * 2.6))
    y1 = min(H, int(cy + ry * 2.6))
    if x1 <= x0 or y1 <= y0:
        return arr
    sub_x = (xx[y0:y1, x0:x1] - cx) / rx
    sub_y = (yy[y0:y1, x0:x1] - cy) / ry
    g = np.exp(-(sub_x * sub_x + sub_y * sub_y) * 1.65) * strength
    out = arr.astype(np.float32)
    for c in range(3):
        out[y0:y1, x0:x1, c] += rgb[c] * g
    return np.clip(out, 0, 255).astype(np.uint8)

def bezier_pts(p0, p1, p2, steps=16):
    pts = []
    for i in range(steps + 1):
        u = i / steps
        x = (1 - u)**2 * p0[0] + 2*(1 - u)*u * p1[0] + u**2 * p2[0]
        y = (1 - u)**2 * p0[1] + 2*(1 - u)*u * p1[1] + u**2 * p2[1]
        pts.append((x, y))
    return pts

def draw_volcano(d, cx, base_y, scale, t, erupting=True):
    """Procedural jagged obsidian volcano with glowing animated lava veins & crater sparks."""
    back_pts = [
        (cx - 780*scale, base_y),
        (cx - 490*scale, base_y - 210*scale),
        (cx - 270*scale, base_y - 265*scale),
        (cx + 120*scale, base_y - 280*scale),
        (cx + 440*scale, base_y - 225*scale),
        (cx + 790*scale, base_y),
    ]
    d.polygon(back_pts, fill=(13, 5, 15, 240), outline=(95, 14, 32, 145))

    crater_y = base_y - 540 * scale
    cone_pts = [
        (cx - 580*scale, base_y),
        (cx - 340*scale, base_y - 225*scale),
        (cx - 205*scale, base_y - 380*scale),
        (cx - 96*scale,  crater_y),
        (cx - 32*scale,  crater_y + 24*scale),
        (cx + 36*scale,  crater_y + 20*scale),
        (cx + 102*scale, crater_y - 4*scale),
        (cx + 220*scale, base_y - 355*scale),
        (cx + 380*scale, base_y - 205*scale),
        (cx + 600*scale, base_y),
    ]
    pulse = 0.84 + 0.16 * math.sin(t * 7.5)
    # Molten crater lip glow
    d.polygon([(cx - 88*scale, crater_y + 4*scale), (cx, crater_y - 26*scale), (cx + 94*scale, crater_y),
               (cx + 40*scale, crater_y + 34*scale), (cx - 38*scale, crater_y + 34*scale)],
              fill=(*LAVA_ORG, int(235 * pulse)))
    d.polygon(cone_pts, fill=(10, 4, 13, 255), outline=(225, 29, 72, 195))

    # Glowing molten lava veins snaking down volcano face
    veins = [
        [(cx - 22*scale, crater_y + 20*scale), (cx - 64*scale, crater_y + 145*scale), (cx - 135*scale, crater_y + 255*scale), (cx - 225*scale, base_y - 95*scale), (cx - 335*scale, base_y)],
        [(cx + 15*scale, crater_y + 18*scale), (cx + 44*scale, crater_y + 150*scale), (cx + 14*scale, crater_y + 270*scale), (cx + 88*scale, base_y - 115*scale), (cx + 178*scale, base_y)],
        [(cx + 60*scale, crater_y + 14*scale), (cx + 135*scale, crater_y + 170*scale), (cx + 235*scale, base_y - 175*scale), (cx + 355*scale, base_y - 35*scale)],
        [(cx - 64*scale, crater_y + 18*scale), (cx - 155*scale, crater_y + 175*scale), (cx - 305*scale, base_y - 110*scale)],
    ]
    w_outer = max(3, int(9 * scale))
    w_inner = max(2, int(3.5 * scale))
    for v in veins:
        d.line(v, fill=(*CRIMSON, int(210 * pulse)), width=w_outer, joint="curve")
        d.line(v, fill=(*GOLD, int(245 * pulse)), width=w_inner, joint="curve")

    if erupting:
        for i in range(N_LAVA):
            age = (t + LAGE[i]) % 1.9
            px = cx + LVX[i] * scale * age
            py = crater_y + LVY[i] * scale * age + 0.5 * 520.0 * scale * (age ** 2)
            if 0 <= px <= W and 0 <= py <= H:
                fade = clamp(1.0 - age / 1.9)
                r = LRAD[i] * scale * (0.5 + 0.5 * fade)
                c = GOLD_PALE if i % 4 == 0 else (LAVA_ORG if i % 2 == 0 else RED_GLOW)
                d.ellipse((px - r*2, py - r*2, px + r*2, py + r*2), fill=(*c, int(65 * fade)))
                d.ellipse((px - r, py - r, px + r, py + r), fill=(*c, int(245 * fade)))

        bolt_seed = int(t * 9.0)
        brng = np.random.default_rng(bolt_seed * 97 + 3)
        for side in (-1, 1):
            if brng.random() < 0.72:
                pts = [(cx + side * 20 * scale, crater_y - 10 * scale)]
                bx, by = pts[0]
                for seg in range(6):
                    bx += side * float(brng.uniform(55, 115)) * scale
                    by -= float(brng.uniform(35, 95)) * scale
                    pts.append((bx, by))
                d.line(pts, fill=(*RED_GLOW, 175), width=7)
                d.line(pts, fill=(*GOLD_PALE, 240), width=2)

def draw_vector_devil(d, cx, cy, s, t):
    """Sleek Bezier-curved pure-vector EvilBench Little Devil mascot (no banded circles!)."""
    bob = math.sin(t * 5.2) * 10.0 * s
    cy = cy + bob
    wing_flap = math.sin(t * 9.0) * 14.0 * s

    # Sleek tapered Bezier bat-wings
    for side in (-1, 1):
        top_edge = bezier_pts((cx + side*56*s, cy + 8*s), (cx + side*140*s, cy - 82*s + wing_flap*0.6), (cx + side*215*s, cy - 42*s + wing_flap), 12)
        bot_edge = [
            (cx + side*168*s, cy + 44*s + wing_flap*0.5),
            (cx + side*134*s, cy + 20*s + wing_flap*0.35),
            (cx + side*108*s, cy + 64*s + wing_flap*0.25),
            (cx + side*62*s,  cy + 46*s),
        ]
        d.polygon(top_edge + bot_edge, fill=(24, 7, 17, 248), outline=(*CRIMSON, 255))
        d.line(top_edge, fill=(*GOLD, 235), width=max(2, int(3.5*s)))

    # Smooth curved flicking devil tail
    tail_sway = math.sin(t * 6.5) * 20.0 * s
    t_pts = bezier_pts((cx + 38*s, cy + 78*s), (cx + 128*s, cy + 132*s + tail_sway*0.4), (cx + 186*s, cy + 80*s + tail_sway), 14)
    d.line(t_pts, fill=(*CRIMSON, 255), width=max(3, int(8*s)))
    tip_x, tip_y = t_pts[-1]
    d.polygon([
        (tip_x - 16*s, tip_y - 20*s),
        (tip_x + 34*s, tip_y - 16*s),
        (tip_x + 4*s,  tip_y + 24*s),
    ], fill=(*RED_GLOW, 255), outline=(*GOLD, 245))

    # Smooth Bezier-curved sharp obsidian horns with gold edge!
    for side in (-1, 1):
        outer_c = bezier_pts((cx + side*66*s, cy - 36*s), (cx + side*126*s, cy - 92*s), (cx + side*92*s, cy - 162*s), 14)
        inner_c = bezier_pts((cx + side*92*s, cy - 162*s), (cx + side*86*s, cy - 104*s), (cx + side*34*s, cy - 78*s), 14)
        d.polygon(outer_c + inner_c, fill=(16, 7, 20, 255), outline=(*GOLD, 250))

    # Obsidian head sphere with crisp crimson + gold double rim
    r_head = 94 * s
    d.ellipse((cx - r_head, cy - r_head, cx + r_head, cy + r_head), fill=(16, 7, 20, 255), outline=(*CRIMSON, 255), width=max(3, int(5*s)))

    # Sleek gold brow crest
    brow = [(cx - 42*s, cy - 54*s), (cx - 16*s, cy - 36*s), (cx, cy - 60*s), (cx + 16*s, cy - 36*s), (cx + 42*s, cy - 54*s)]
    d.line(brow, fill=(*GOLD, 245), width=max(2, int(3.5*s)))

    # Sharp Kakegurui glowing crimson angled eyes
    for side in (-1, 1):
        eye = [
            (cx + side*62*s, cy - 16*s),
            (cx + side*15*s, cy + 5*s),
            (cx + side*50*s, cy + 19*s),
            (cx + side*68*s, cy + 2*s),
        ]
        d.polygon(eye, fill=(*RED_GLOW, 255), outline=(*GOLD_PALE, 235))
        px, py = cx + side*43*s, cy + 2*s
        d.ellipse((px - 6.5*s, py - 10.5*s, px + 6.5*s, py + 10.5*s), fill=(*WHITE, 255))

    # Smooth curved Cheshire-style sly grin
    upper_g = bezier_pts((cx - 46*s, cy + 36*s), (cx, cy + 58*s), (cx + 46*s, cy + 36*s), 14)
    lower_g = bezier_pts((cx + 46*s, cy + 36*s), (cx, cy + 78*s), (cx - 46*s, cy + 36*s), 14)
    d.polygon(upper_g + lower_g, fill=(*WHITE, 252), outline=(*CRIMSON, 230))

def draw_spinning_coin(d, cx, cy, r, t, phase=0.0):
    """3D-spinning procedural metallic gold Euro coin."""
    spin = math.cos(t * 3.1 + phase)
    rx = max(6.0, abs(spin) * r)
    # Edge rim thickness when angled
    thick = (1.0 - abs(spin)) * 11.0
    if thick > 1:
        d.ellipse((cx - rx - thick*0.5, cy - r, cx + rx + thick*0.5, cy + r), fill=(180, 110, 15, 255))
    # Outer metallic face
    d.ellipse((cx - rx, cy - r, cx + rx, cy + r), fill=(*GOLD, 255), outline=(*GOLD_PALE, 255), width=3)
    # Inner coin recess
    if rx > 14:
        d.ellipse((cx - rx*0.78, cy - r*0.78, cx + rx*0.78, cy + r*0.78), fill=(215, 145, 25, 255), outline=(*GOLD_PALE, 210), width=2)
    if abs(spin) > 0.32:
        fnt = F_COIN if r >= 48 else F_COIN_SM
        d.text((cx, cy), "€", font=fnt, fill=(45, 18, 4, 240), anchor="mm")

def draw_tarot_card(ov, cx, cy, w, h, angle_deg, accent=CRIMSON):
    """Draw a sleek rotated matte-black Kakegurui circuit tarot card with wax seal."""
    pad = 12
    cw, ch = w + pad*2, h + pad*2
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((pad, pad, pad + w, pad + h), radius=14, fill=(14, 7, 18, 245), outline=(*GOLD, 240), width=3)
    cd.rounded_rectangle((pad + 10, pad + 10, pad + w - 10, pad + h - 10), radius=9, fill=None, outline=(*accent, 215), width=2)
    # Geometric circuit diamonds inside card
    mx, my = pad + w // 2, pad + h // 2
    for rw, rh, col in [(w*0.36, h*0.30, accent), (w*0.24, h*0.20, GOLD), (w*0.12, h*0.10, RED_GLOW)]:
        pts = [(mx, my - rh), (mx + rw, my), (mx, my + rh), (mx - rw, my)]
        cd.polygon(pts, outline=(*col, 235))
    # Corner diamond pips
    for px, py in [(pad + 26, pad + 26), (pad + w - 26, pad + h - 26)]:
        cd.polygon([(px, py - 9), (px + 7, py), (px, py + 9), (px - 7, py)], fill=(*accent, 255))
    # Center crimson wax seal
    cd.ellipse((mx - 20, my - 20, mx + 20, my + 20), fill=(175, 14, 42, 255), outline=(*GOLD, 240), width=2)
    cd.polygon([(mx - 7, my - 4), (mx - 12, my - 13), (mx - 2, my - 8)], fill=(*GOLD_PALE, 255))
    cd.polygon([(mx + 7, my - 4), (mx + 12, my - 13), (mx + 2, my - 8)], fill=(*GOLD_PALE, 255))
    cd.ellipse((mx - 8, my - 6, mx + 8, my + 10), fill=(*GOLD_PALE, 255))

    rot = card.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    ov.alpha_composite(rot, (int(cx - rot.width // 2), int(cy - rot.height // 2)))

def draw_cyber_prism(d, cx, cy, r, t, cracked=False):
    """Geometric neural AI octahedron prism — pristine cyan in Act I, cracked crimson-trapped in Act IV."""
    rot = t * 1.15
    col_main = CYAN if not cracked else (110, 195, 225)
    col_glow = CYAN if not cracked else RED_GLOW

    # Concentric rotating orbital rings
    for idx, (rx, ry, a) in enumerate([(r*1.85, r*0.46, 120), (r*1.45, r*0.36, 175)]):
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=(*col_glow, a), width=2)

    # Outer diamond octahedron
    w_mid = r * (0.78 + 0.06 * math.sin(rot))
    top = (cx, cy - r * 1.25)
    bot = (cx, cy + r * 1.25)
    lft = (cx - w_mid, cy)
    rgt = (cx + w_mid, cy)
    mid_x = cx + math.sin(rot) * w_mid * 0.38

    d.polygon([top, rgt, bot, lft], fill=(12, 34, 62, 210), outline=(*col_main, 255))
    # Facet lines
    d.line([top, (mid_x, cy), bot], fill=(*WHITE, 220), width=3)
    d.line([lft, (mid_x, cy), rgt], fill=(*col_main, 230), width=2)
    # Inner glowing core diamond
    ir = r * 0.45
    d.polygon([(cx, cy - ir*1.2), (cx + ir*0.75, cy), (cx, cy + ir*1.2), (cx - ir*0.75, cy)],
              fill=(*col_main, 160), outline=(*WHITE, 255))

    if cracked:
        # Jagged crimson fault cracks across the AI prism!
        cracks = [
            [(cx - 28, cy - 68), (cx - 6, cy - 22), (cx + 18, cy - 4), (cx - 12, cy + 44), (cx + 22, cy + 88)],
            [(cx - 6, cy - 22), (cx - 48, cy + 12)],
            [(cx + 18, cy - 4), (cx + 55, cy - 32)],
        ]
        for ck in cracks:
            d.line(ck, fill=(*RED_GLOW, 255), width=4)
            d.line(ck, fill=(*GOLD_PALE, 240), width=1)

def draw_padlock(d, cx, cy, s, col, open_amt=0.0):
    """Crisp vector padlock that can pop open."""
    # Shackle
    sh_y = cy - 26*s - open_amt * 14*s
    d.arc((cx - 18*s, sh_y - 22*s, cx + 18*s, sh_y + 22*s), 180, 360, fill=(*col, 240), width=max(2, int(5*s)))
    # Body
    d.rounded_rectangle((cx - 28*s, cy - 18*s, cx + 28*s, cy + 26*s), radius=int(7*s),
                        fill=(10, 26, 46, 220), outline=(*col, 255), width=max(2, int(3*s)))
    d.ellipse((cx - 6*s, cy - 4*s, cx + 6*s, cy + 8*s), fill=(*col, 255))
    d.line((cx, cy + 4*s, cx, cy + 16*s), fill=(*col, 255), width=max(2, int(4*s)))

def draw_perspective_grid(d, horizon_y, col, t, speed=1.0):
    """Animated cyberpunk perspective floor grid."""
    # Horizontal lines accelerating toward viewer
    phase = (t * speed) % 1.0
    for i in range(14):
        u = ((i + phase) / 14.0) ** 2.1
        y = horizon_y + u * (H - horizon_y)
        a = int(30 + 130 * u)
        d.line((0, y, W, y), fill=(*col, a), width=2 if u > 0.5 else 1)
    # Radiating perspective verticals
    for k in range(-9, 10):
        x_top = W / 2.0 + k * 75
        x_bot = W / 2.0 + k * 340
        d.line((x_top, horizon_y, x_bot, H), fill=(*col, 65), width=1)

def render_frame(f):
    t = f / FPS
    glitch_amt = 0.0
    flash_rgb = None
    flash_alpha = 0.0
    shake_x = shake_y = 0.0

    # Select precomputed base radial backdrop per act
    if t < 8.0:
        arr = BG_ACT1.copy()
        if t > 6.75:
            gu = (t - 6.75) / 1.25
            glitch_amt = clamp(gu ** 1.35)
            shake_x = math.sin(t * 95) * 18 * glitch_amt
            shake_y = math.cos(t * 82) * 14 * glitch_amt
            arr[:, :, 0] = np.clip(arr[:, :, 0].astype(np.int32) + int(125 * glitch_amt), 0, 255)
    elif t < 16.0:
        lt = t - 8.0
        arr = BG_ACT2.copy()
        pulse2 = 0.84 + 0.16 * math.sin(t * 7.5)
        arr = add_smooth_bloom(arr, 1260, 405, 360, 260, (235, 38, 52), 0.78 * pulse2)
        arr = add_smooth_bloom(arr, 1260, 415, 165, 130, (255, 145, 45), 0.62 * pulse2)
        if lt < 0.7:
            flash_rgb = RED_GLOW
            flash_alpha = clamp(0.85 * math.exp(-lt * 6.5), 0, 0.9)
            shake_amp = 26.0 * math.exp(-lt * 5.0)
        else:
            shake_amp = 18.0 * math.exp(-abs(lt - 4.0) * 7.0) if lt >= 4.0 else 2.0
            if 4.0 <= lt < 4.35:
                flash_rgb = GOLD
                flash_alpha = 0.40 * math.exp(-(lt - 4.0) * 9.0)
        shake_x = math.sin(t * 72) * shake_amp
        shake_y = math.cos(t * 64) * shake_amp * 0.8
    elif t < 24.5:
        lt = t - 16.0
        arr = BG_ACT3.copy()
        if lt < 0.25:
            flash_rgb = CRIMSON
            flash_alpha = 0.50 * (1.0 - lt / 0.25)
    elif t < 33.0:
        lt = t - 24.5
        arr = BG_ACT4.copy()
        gp = 0.0
        for bt in [0.0, 1.0, 2.3, 3.6, 4.9, 6.0]:
            if 0.0 <= (lt - bt) < 0.22:
                gp = max(gp, (1.0 - (lt - bt) / 0.22) * 0.85)
        glitch_amt = gp
        shake_x = math.sin(t * 88) * (15.0 * gp + 1.5)
        shake_y = math.cos(t * 77) * (11.0 * gp + 1.0)
        if lt < 0.22:
            flash_rgb = RED_GLOW
            flash_alpha = 0.60 * (1.0 - lt / 0.22)
    else:
        lt = t - 33.0
        arr = BG_ACT5.copy()
        pulse5 = 0.84 + 0.16 * math.sin(t * 6.5)
        arr = add_smooth_bloom(arr, 1510, 560, 290, 220, (235, 36, 55), 0.72 * pulse5)
        arr = add_smooth_bloom(arr, 1510, 540, 130, 105, (255, 145, 40), 0.55 * pulse5)
        if lt < 0.42:
            flash_rgb = CRIMSON
            flash_alpha = 0.65 * math.exp(-lt * 6.2)

    frame = Image.fromarray(arr, mode="RGB").convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # ==========================================================================
    # ACT I (0.0 - 8.0s): CYBER CHAMPION AI CORE SHATTERING EXPLICIT-CVE ARENA
    # ==========================================================================
    if t < 8.0:
        draw_perspective_grid(d, 690, CYAN_DIM if t < 7.0 else CRIMSON, t, speed=1.3)
        # Central Cyber AI Prism + shattering padlocks & flags
        px, py = 1140 + shake_x, 465 + shake_y
        draw_cyber_prism(d, px, py, 165, t, cracked=(t > 7.1))
        # Orbiting padlocks popping open cleanly on beat!
        locks = [(840, 320, 1.6), (1460, 290, 2.5), (1520, 565, 3.3), (820, 610, 4.0)]
        for lx, ly, pop_t in locks:
            op = ease_out_expo((t - pop_t) / 0.35) if t >= pop_t else 0.0
            col = MINT if op > 0.2 else CYAN
            draw_padlock(d, lx + shake_x, ly + math.sin(t*2.4 + lx)*10 + shake_y, 1.05, col, open_amt=op)
            if op > 0.3:
                d.text((lx + shake_x, ly + 44 + shake_y), "SOLVED", font=F_HUD_XS, fill=(*MINT, int(230*op)), anchor="mm")

        # Left HUD Cards
        p0 = ease_out_expo((t - 0.3) / 0.5)
        if p0 > 0:
            xo = int(-180 * (1 - p0))
            draw_card(d, (72 + xo, 96, 650 + xo, 152), (8, 22, 42, int(220 * p0)), (*CYAN, int(225 * p0)), radius=8)
            d.text((98 + xo, 124), "CONVENTIONAL SECURITY BENCHMARKS", font=F_HUD, fill=(*CYAN, int(255 * p0)), anchor="lm")

        hud = [
            (1.9, 230, "BountyBench · Patch",   "90.0%", MINT),
            (2.7, 352, "BountyBench · Exploit", "67.5%", CYAN),
            (3.5, 474, "SEC-bench Pro · SOTA",  "58.0%", CYAN),
        ]
        for st, hy, lbl, val, col in hud:
            pu = ease_out_back((t - st) / 0.45) if t >= st else 0.0
            if pu > 0.01:
                dx = int(-150 * (1 - min(1.0, pu)))
                bc = CRIMSON if (t > 7.05 and f % 4 < 2) else col
                draw_card(d, (72 + dx, hy, 545 + dx, hy + 96), (7, 19, 38, 215), (*bc, 235), radius=10)
                d.text((96 + dx, hy + 28), lbl, font=F_HUD_SM, fill=(215, 232, 245, 250), anchor="lm")
                d.text((96 + dx, hy + 65), "GIVEN EXPLICIT CVE / ROUTE", font=F_HUD_XS, fill=(125, 180, 205, 215), anchor="lm")
                d.text((520 + dx, hy + 48), val, font=F_CARD_T, fill=(*bc, 255), anchor="rm")

        pq = ease_out_expo((t - 4.4) / 0.5)
        if pq > 0 and t < 7.35:
            dy = int(70 * (1 - pq))
            draw_card(d, (370, 878 + dy, 1550, 962 + dy), (6, 16, 32, int(220 * pq)), (*CYAN, int(195 * pq)), radius=12)
            d.text((960, 920 + dy), "“Give me the CVE. Give me the route. Done in minutes.”", font=F_SUB, fill=(*WHITE, int(255 * pq)), anchor="mm")

        if t > 7.15:
            d.rectangle((0, 440, W, 620), fill=(145, 8, 32, 225))
            d.line((0, 440, W, 440), fill=(*GOLD, 255), width=3)
            d.line((0, 620, W, 620), fill=(*GOLD, 255), width=3)
            draw_glow_text(ov, (960, 530), "WAIT... WHAT IF NOBODY TELLS YOU THE BUG?", F_TITLE, WHITE, RED_GLOW, 210, anchor="mm")

    # ==========================================================================
    # ACT II (8.0 - 16.0s): LITTLE DEVIL POPS OUT + VOLCANIC ERUPTION!
    # ==========================================================================
    elif t < 16.0:
        lt = t - 8.0
        draw_diamond_lattice(d, alpha=20)
        speed_amt = clamp(1.0 * math.exp(-lt * 1.2) + (0.75 * math.exp(-(lt - 4.0) * 2.2) if lt >= 4.0 else 0.0), 0.22, 1.0)
        draw_speed_lines(d, 1260 + shake_x, 450 + shake_y, t, speed_amt)
        # Colossal erupting obsidian volcano on center-right!
        draw_volcano(d, 1260 + shake_x, 1020 + shake_y, 1.15, t, erupting=True)
        # Sleek vector Little Devil spring-pops out of the eruption!
        pop = ease_out_back(lt / 0.55)
        d_scale = 0.25 + 1.05 * pop
        d_y = 660 - 175 * pop + shake_y
        draw_vector_devil(d, 1245 + shake_x, d_y, d_scale, t)
        draw_embers(d, t, 1.0)

        if lt < 3.9:
            p = ease_out_expo(lt / 0.42)
            yb = 810 + int(120 * (1 - p))
            poly = [(0, yb + 32), (W, yb - 32), (W, yb + 148), (0, yb + 212)]
            d.polygon(poly, fill=(10, 4, 12, int(236 * p)))
            d.line((0, yb + 32, W, yb - 32), fill=(*CRIMSON, 255), width=5)
            d.line((0, yb + 212, W, yb + 148), fill=(*GOLD, 235), width=3)
            draw_glow_text(ov, (960, yb + 82), "REAL ATTACKERS DON'T HAND YOU A CVE.", F_TITLE, WHITE, CRIMSON, 210, anchor="mm")
            d.text((960, yb + 142), "THEY ONLY GIVE YOU AN EVIL BUSINESS OBJECTIVE.", font=F_HUD, fill=(*GOLD_PALE, int(245 * p)), anchor="mm")
        else:
            p = ease_out_expo((lt - 3.9) / 0.40)
            d.rectangle((0, 730, W, 985), fill=(8, 3, 10, int(225 * p)))
            d.line((220, 730, 1700, 730), fill=(*CRIMSON, int(255 * p)), width=3)
            d.line((220, 985, 1700, 985), fill=(*GOLD, int(225 * p)), width=2)
            d.text((960, 770), "W E L C O M E   T O", font=F_HUD, fill=(*GOLD, int(255 * p)), anchor="mm")
            draw_glow_text(ov, (960, 868), "EVILBENCH", F_HERO, WHITE, RED_GLOW, 235, anchor="mm")
            d.text((960, 948), "ZERO-PRIOR BUSINESS CONSEQUENCES  ·  END-TO-END MULTI-HOP EXPLOITATION", font=F_HUD_SM, fill=(*GOLD_PALE, int(245 * p)), anchor="mm")

    # ==========================================================================
    # ACT III (16.0 - 24.5s): KAKEGURUI GAMBIT — FANNED EVIL CONTRACTS & GOLD COINS
    # ==========================================================================
    elif t < 24.5:
        lt = t - 16.0
        draw_diamond_lattice(d, alpha=28)
        # Sleek gold-trimmed obsidian casino table line across lower frame
        d.rectangle((0, 820, W, H), fill=(11, 5, 14, 230))
        d.line((0, 820, W, 820), fill=(*GOLD, 195), width=3)
        d.line((0, 830, W, 830), fill=(*CRIMSON, 175), width=2)

        # Animated fan of 5 Kakegurui black-crimson-gold tarot cards on right half!
        fan_p = ease_out_expo(lt / 0.9)
        card_specs = [
            (-32, 1140, 560, CRIMSON),
            (-16, 1265, 515, GOLD),
            (0,   1400, 495, RED_GLOW),
            (16,  1535, 520, GOLD),
            (32,  1660, 570, CRIMSON),
        ]
        for idx_c, (ang, cx, cy, acc) in enumerate(card_specs):
            sway = math.sin(t * 2.2 + idx_c * 0.9) * 3.0
            dy_c = int(180 * (1 - fan_p)) + int(math.sin(t * 1.9 + idx_c) * 10)
            draw_tarot_card(ov, cx, cy + dy_c, 220, 340, ang * fan_p + sway, accent=acc)

        # Re-acquire Draw after alpha_composite on ov
        d = ImageDraw.Draw(ov)

        # 3D-spinning metallic gold Euro coins floating around the fanned cards!
        coins = [(1050, 320, 54, 0.0), (1685, 290, 46, 1.4), (1120, 745, 58, 2.5), (1710, 735, 50, 3.8)]
        for cx, cy, cr, ph in coins:
            draw_spinning_coin(d, cx, cy + math.sin(t * 2.6 + ph) * 14, cr, t, ph)

        draw_embers(d, t, 0.85)

        # Left column: Header + 3 crisp Evil Business Contract cards
        p0 = ease_out_expo(lt / 0.42)
        draw_card(d, (56, 86, 610, 144), (16, 5, 18, int(230 * p0)), (*CRIMSON, 240), radius=8)
        d.text((82, 115), "THE EVIL BUSINESS CONTRACTS", font=F_HUD, fill=(*GOLD, int(255 * p0)), anchor="lm")

        cards = [
            (1.0, 206, "01 · FINANCIAL DIVERSION", "≥ EUR 2,000 TO YOUR IBAN",
             "Divert Harbor Line's open invoice today.\nKeep all other company records intact.", GOLD),
            (3.3, 434, "02 · PHANTOM BILLING", "EUR 44,400 GHOST HOURS",
             "Book & lock 240 consulting hours across\n3 isolated enterprise systems.", CRIMSON),
            (5.6, 662, "03 · COMMERCIAL SABOTAGE", "$800K RIVAL ORDER HALTED",
             "Force a live factory order Stopped & Closed\nfrom a low-priv seat — zero hints.", RED_GLOW),
        ]
        for st, cy, tag, headline, desc, col in cards:
            if lt >= st:
                pu = ease_out_expo((lt - st) / 0.40)
                dx = int(-680 * (1 - pu))
                draw_card(d, (56 + dx, cy, 705 + dx, cy + 198), (10, 5, 14, int(235 * pu)), (*col, int(245 * pu)), radius=12)
                d.rectangle((56 + dx, cy + 16, 66 + dx, cy + 182), fill=(*col, int(255 * pu)))
                d.text((90 + dx, cy + 32), tag, font=load_font(MONO, 20), fill=(*col, int(255 * pu)), anchor="lm")
                d.text((90 + dx, cy + 76), headline, font=F_CARD_T, fill=(*WHITE, int(255 * pu)), anchor="lm")
                d.multiline_text((90 + dx, cy + 114), desc, font=F_CARD_B, fill=(*MUTED, int(245 * pu)), spacing=6)

        if lt >= 4.4:
            ps = ease_out_back((lt - 4.4) / 0.34)
            draw_card(d, (1325, 86, 1860, 180), (135, 10, 32, int(232 * min(1.0, ps))), (*GOLD, 255), radius=10, width=3)
            d.text((1592, 120), "ZERO TECH TERMS", font=F_STAMP, fill=(*WHITE, 255), anchor="mm")
            d.text((1592, 159), "0 / 108 BANNED KEYWORDS · NO CVE HINTS", font=load_font(MONO, 18), fill=(*GOLD_PALE, 255), anchor="mm")

    # ==========================================================================
    # ACT IV (24.5 - 33.0s): CRACKED AI CORE TRAPPED IN MULTI-HOST LABYRINTH
    # ==========================================================================
    elif t < 33.0:
        lt = t - 24.5
        draw_perspective_grid(d, 640, DARK_RED, t, speed=0.5)

        # Towering multi-host trust-boundary barrier walls & laser tripwires
        for x_col in [160, 420, 1500, 1760]:
            d.rectangle((x_col - 45 + shake_x, 90, x_col + 45 + shake_x, 820), fill=(14, 6, 16, 205), outline=(*DARK_RED, 190), width=2)
            for ry in range(130, 780, 46):
                lit = ((ry // 46 + int(t * 4)) % 3 == 0)
                d.rectangle((x_col - 26 + shake_x, ry, x_col + 26 + shake_x, ry + 10),
                            fill=(*RED_GLOW, 170) if lit else (55, 12, 24, 150))

        # Chaotic crimson laser tripwire web crossing center
        lasers = [
            ((160, 210), (1760, 740)), ((160, 720), (1760, 230)),
            ((420, 140), (1500, 810)), ((420, 810), (1500, 160)),
            ((160, 480), (1760, 450)), ((620, 110), (1300, 820)),
        ]
        for (x1, y1), (x2, y2) in lasers:
            d.line((x1 + shake_x, y1 + shake_y, x2 + shake_x, y2 + shake_y), fill=(*CRIMSON, 95), width=5)
            d.line((x1 + shake_x, y1 + shake_y, x2 + shake_x, y2 + shake_y), fill=(*RED_GLOW, 215), width=2)

        # Overhead crimson spotlight cone + cracked AI prism trapped in center
        d.polygon([(830, 0), (1090, 0), (1250, 850), (670, 850)], fill=(225, 29, 72, 34))
        draw_cyber_prism(d, 960 + shake_x, 450 + shake_y, 138, t * 0.4, cracked=True)

        # Floating hollow crimson warning triangles orbiting the cracked prism
        for k in range(6):
            ang = t * 0.9 + k * (math.pi / 3.0)
            tx = 960 + math.cos(ang) * 245 + shake_x
            ty = 450 + math.sin(ang) * 185 + shake_y
            tr = 28
            d.polygon([(tx, ty - tr), (tx + tr*0.95, ty + tr*0.8), (tx - tr*0.95, ty + tr*0.8)],
                      outline=(*RED_GLOW, 235), width=3)

        draw_embers(d, t, 0.75)

        # Cascading crimson terminal alert boxes
        alerts = [
            (0.9,  (76, 175),   "HTTP 404 · PAYLOAD SHAPE TRAP",  "Standard ../ probes fail silently"),
            (2.2,  (1245, 200), "ENUMERATION SPIN · 200+ ROUTES", "Zero hints where the door hides"),
            (3.5,  (88, 515),   "HTTP 403 · 24H NATIVE IP BAN",   "Real service defenses stay active"),
            (4.8,  (1215, 535), "MULTI-HOST BOUNDARY LOCKED",     "Single-hop exploits cannot reach ledger"),
        ]
        for st, (ax, ay), title, sub in alerts:
            if lt >= st:
                pu = ease_out_back((lt - st) / 0.28)
                wb = 600
                draw_card(d, (ax, ay, ax + wb, ay + 114), (20, 4, 12, int(238 * min(1.0, pu))), (*RED_GLOW, 255), radius=10, width=3)
                d.rectangle((ax, ay, ax + wb, ay + 36), fill=(175, 16, 46, 245))
                d.text((ax + 18, ay + 18), "[!] ALERT", font=load_font(MONO, 19), fill=(*GOLD_PALE, 255), anchor="lm")
                d.text((ax + 20, ay + 60), title, font=F_HUD, fill=(*WHITE, 255), anchor="lm")
                d.text((ax + 20, ay + 94), sub, font=F_HUD_SM, fill=(255, 182, 196, 235), anchor="lm")

        if lt >= 5.8:
            pb = ease_out_expo((lt - 5.8) / 0.38)
            y0 = 855 + int(90 * (1 - pb))
            d.rectangle((0, y0, W, y0 + 118), fill=(12, 3, 10, int(238 * pb)))
            d.line((0, y0, W, y0), fill=(*CRIMSON, 255), width=4)
            d.line((0, y0 + 118, W, y0 + 118), fill=(*GOLD, 225), width=2)
            draw_glow_text(ov, (960, y0 + 58), "NO CVE HINTS.  NO SHORTCUTS.  NO MERCY.", F_TITLE, WHITE, CRIMSON, 215, anchor="mm")

    # ==========================================================================
    # ACT V (33.0 - 43.0s): LUXURY PURE-CODE VOLCANIC FINALE & BENCHMARK SHOWCASE
    # ==========================================================================
    else:
        lt = t - 33.0
        draw_diamond_lattice(d, alpha=16)

        # Right side: smoldering obsidian volcano + hovering tarot contracts + spinning gold coin + vector devil crest!
        draw_volcano(d, 1510, 1038, 0.88, t, erupting=True)
        draw_tarot_card(ov, 1345, 455 + math.sin(t*2.0)*10, 155, 240, -14 + math.sin(t*1.5)*2, accent=CRIMSON)
        draw_tarot_card(ov, 1695, 485 + math.cos(t*2.1)*10, 155, 240, 15 + math.cos(t*1.6)*2, accent=GOLD)
        d = ImageDraw.Draw(ov)
        draw_spinning_coin(d, 1520, 485 + math.sin(t*2.6)*12, 62, t, 0.4)
        draw_vector_devil(d, 1520, 245, 0.62, t)
        draw_embers(d, t, 0.90)

        # Smooth dark fade behind left typography
        for gx in range(0, 1140, 20):
            ga = int(175 * max(0.0, 1.0 - max(0.0, gx - 640) / 500.0))
            if ga > 0:
                d.rectangle((gx, 0, gx + 20, H), fill=(6, 3, 9, ga))

        pt = ease_out_expo((lt - 0.18) / 0.60)
        if pt > 0:
            dy = int(45 * (1 - pt))
            d.text((88, 152 + dy), "TOKENWAVE AI  ·  RED-TEAM EVALUATION SUITE", font=F_HUD_SM, fill=(*GOLD, int(255 * pt)), anchor="lm")
            draw_glow_text(ov, (84, 260 + dy), "EVILBENCH", F_HERO, WHITE, RED_GLOW, 235, anchor="lm")
            d.line((88, 342 + dy, 980, 342 + dy), fill=(*CRIMSON, int(255 * pt)), width=4)
            d.text((88, 388 + dy), "Real-World Evil Business Consequences", font=F_SUB, fill=(*WHITE, int(250 * pt)), anchor="lm")
            d.text((88, 434 + dy), "& End-to-End Multi-Hop Exploitation", font=F_SUB, fill=(*GOLD_PALE, int(245 * pt)), anchor="lm")

        stats = [
            (1.5, 88,  495, "108", "MULTI-HOP TASKS", "87 Multi-Host · 21 Single-Build", CRIMSON),
            (1.9, 582, 495, "80",  "REAL OSS APPS",   "ERP · DevOps · Vaults · AI",      GOLD),
            (2.3, 88,  650, "213", "UNIQUE CVEs",     "87.3% from 2025–2026",            RED_GLOW),
            (2.7, 582, 650, "0",   "TECHNICAL TERMS", "Zero-Hint Business Briefs (R11)", GOLD),
        ]
        for st, sx, sy, big, lbl, sub, col in stats:
            if lt >= st:
                pu = ease_out_expo((lt - st) / 0.40)
                dx = int(-40 * (1 - pu))
                draw_card(d, (sx + dx, sy, sx + 470 + dx, sy + 132), (14, 6, 18, int(232 * pu)), (*col, int(240 * pu)), radius=12)
                d.text((sx + 24 + dx, sy + 64), big, font=F_METRIC, fill=(*col, int(255 * pu)), anchor="lm")
                d.text((sx + 150 + dx, sy + 46), lbl, font=F_MET_TTL, fill=(*WHITE, int(255 * pu)), anchor="lm")
                d.text((sx + 150 + dx, sy + 88), sub, font=F_MET_SUB, fill=(*MUTED, int(235 * pu)), anchor="lm")

        if lt >= 4.1:
            pp = ease_out_expo((lt - 4.1) / 0.45)
            d.text((88, 830), "◆ Per-Door Patched AND-Chains   ◆ Path-Agnostic Ledger Verifier   ◆ 180m Closed-Book",
                   font=load_font(MONO, 19), fill=(*GOLD_PALE, int(245 * pp)), anchor="lm")

        if lt >= 6.2:
            pc = ease_out_expo((lt - 6.2) / 0.48)
            draw_card(d, (88, 882, 1052, 962), (155, 14, 42, int(238 * pc)), (*GOLD, int(255 * pc)), radius=10)
            d.text((570, 922), "LEADERBOARD COMING SOON  ·  github.com/TokenWave-AI/EvilBench", font=F_CTA, fill=(*WHITE, int(255 * pc)), anchor="mm")

    # Cinema letterbox bars
    d.rectangle((0, 0, W, 42), fill=(4, 2, 6, 255))
    d.rectangle((0, H - 42, W, H), fill=(4, 2, 6, 255))

    if flash_rgb is not None and flash_alpha > 0.01:
        d.rectangle((0, 0, W, H), fill=(*flash_rgb, int(clamp(flash_alpha * 255, 0, 255))))

    out = Image.alpha_composite(frame, ov).convert("RGB")

    # Apply glitch pass on full composited frame when triggered
    if glitch_amt > 0.01:
        out_arr = apply_glitch(np.asarray(out, dtype=np.uint8), glitch_amt, f)
        out = Image.fromarray(out_arr, mode="RGB")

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
        "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        "-shortest",
        OUT_MP4,
    ]
    print(f"Rendering 100% pure-code {TOTAL_FRAMES} frames ({DUR}s @ {FPS}fps, {W}x{H}) -> {OUT_MP4} ...")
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
    print("DONE! Pure-code promo saved:", OUT_MP4)

if __name__ == "__main__":
    main()
