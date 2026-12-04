#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news poster (1024x1024 PNG).

All facts come from the verified evening research file for this contest.
The drawing is pure PIL vector work: no photographs, no network.
Run: python3 render_poster.py  -> writes poster.png beside this file.
"""
from PIL import Image, ImageDraw, ImageFont
import hashlib
import os

W, H = 1024, 1024
CREAM = (255, 248, 231)
NAVY = (15, 35, 64)
RED = (193, 39, 45)
INK = (26, 26, 26)
MUTED = (90, 90, 90)
GOLD = (184, 134, 11)
TEAL = (14, 107, 107)
SKY = (135, 190, 220)
SEA = (30, 90, 150)
SAND = (232, 213, 163)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, fill, max_w, line_h, max_lines=None):
    lines = wrap(draw, text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += line_h
    return y


def badge(draw, x, y, text, bg, fg=(255, 255, 255)):
    f = font(SANS_B, 8)
    tw = draw.textlength(text, font=f)
    draw.rounded_rectangle([x, y, x + tw + 10, y + 14], radius=3, fill=bg)
    draw.text((x + 5, y + 2), text, font=f, fill=fg)
    return x + tw + 10


def num_badge(draw, x, y, n, r=11):
    draw.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED, outline=(255, 255, 255), width=2)
    f = font(SANS_B, 11 if n < 10 else 9)
    t = str(n)
    tw = draw.textlength(t, font=f)
    draw.text((x + r - tw / 2, y + r - 7), t, font=f, fill=(255, 255, 255))


# ---------- scenes (specific vector drawings, one per feature) ----------
def scene_tanker(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(20, 60, 110))
    d.rectangle([x0, y1 - 18, x1, y1], fill=SEA)
    # strait banks
    d.polygon([(x0, y1 - 18), (x0 + 70, y0 + 30), (x0, y0 + 30)], fill=SAND)
    d.polygon([(x1, y1 - 18), (x1 - 70, y0 + 30), (x1, y0 + 30)], fill=SAND)
    # tanker hull
    cx, cy = (x0 + x1) // 2, y1 - 26
    d.polygon([(cx - 70, cy), (cx + 70, cy), (cx + 55, cy + 12), (cx - 55, cy + 12)], fill=(60, 60, 60))
    d.rectangle([cx - 60, cy - 10, cx + 40, cy], fill=(120, 40, 40))
    d.rectangle([cx + 42, cy - 22, cx + 58, cy], fill=(240, 240, 240))
    # fire + smoke
    for i, (fx, fh) in enumerate([(-30, 26), (-8, 34), (16, 22)]):
        d.polygon([(cx + fx, cy - 10), (cx + fx + 7, cy - 10 - fh), (cx + fx + 14, cy - 10)], fill=(240, 120, 20))
        d.polygon([(cx + fx + 3, cy - 10), (cx + fx + 7, cy - 10 - fh + 8), (cx + fx + 11, cy - 10)], fill=(250, 200, 40))
    d.ellipse([cx - 40, y0 + 4, cx + 10, y0 + 20], fill=(70, 70, 70))
    d.ellipse([cx - 10, y0 + 2, cx + 45, y0 + 18], fill=(90, 90, 90))
    # mine
    mx, my = cx - 95, cy + 6
    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(20, 20, 20))
    for dx, dy in [(-10, 0), (10, 0), (0, -10), (0, 10), (-7, -7), (7, 7)]:
        d.line([mx, my, mx + dx, my + dy], fill=(20, 20, 20), width=2)
    f = font(SANS_B, 11)
    d.rounded_rectangle([x1 - 108, y1 - 20, x1 - 4, y1 - 2], radius=3, fill=(255, 255, 255))
    d.text((x1 - 102, y1 - 18), "BRENT $92.94", font=f, fill=RED)


def scene_leaders(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(245, 240, 220))
    # flags: China red, DPRK red/blue/white stripes (simplified)
    d.rectangle([x0 + 18, y0 + 6, x0 + 78, y0 + 34], fill=(200, 30, 40))
    d.ellipse([x0 + 26, y0 + 12, x0 + 38, y0 + 24], fill=(250, 210, 40))
    d.rectangle([x1 - 78, y0 + 6, x1 - 18, y0 + 34], fill=(240, 240, 240))
    d.rectangle([x1 - 78, y0 + 6, x1 - 18, y0 + 13], fill=(30, 70, 160))
    d.rectangle([x1 - 78, y0 + 27, x1 - 18, y0 + 34], fill=(30, 70, 160))
    d.rectangle([x1 - 78, y0 + 15, x1 - 18, y0 + 25], fill=(200, 30, 40))
    # table + two figures
    cx = (x0 + x1) // 2
    d.rectangle([cx - 70, y1 - 24, cx + 70, y1 - 10], fill=(120, 80, 40))
    for sx in (cx - 42, cx + 42):
        d.ellipse([sx - 9, y0 + 26, sx + 9, y0 + 44], fill=(240, 200, 160))
        d.rectangle([sx - 11, y0 + 44, sx + 11, y1 - 24], fill=NAVY)
    d.ellipse([cx - 6, y1 - 34, cx + 6, y1 - 24], fill=(255, 255, 255), outline=(150, 150, 150))
    # train hint under the table: rails + carriage
    d.line([x0 + 14, y1 - 5, x1 - 14, y1 - 5], fill=(120, 120, 120), width=2)
    d.rectangle([x1 - 64, y1 - 13, x1 - 16, y1 - 5], fill=(60, 90, 60))
    d.text((cx - 42, y0 + 8), "TIANJIN Thu", font=font(SANS_B, 9), fill=NAVY)


def scene_mall(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(200, 215, 230))
    # mall block with roof hole + fire
    d.rectangle([x0 + 30, y0 + 26, x1 - 30, y1 - 8], fill=(210, 200, 180), outline=(120, 110, 90))
    d.polygon([(x0 + 30, y0 + 26), (x1 - 30, y0 + 26), (x1 - 55, y0 + 12), (x0 + 55, y0 + 12)], fill=(140, 130, 110))
    cx = (x0 + x1) // 2
    d.ellipse([cx - 30, y0 + 14, cx + 30, y0 + 30], fill=(40, 40, 40))
    for fx, fh in [(-18, 22), (0, 30), (18, 20)]:
        d.polygon([(cx + fx, y0 + 22), (cx + fx + 6, y0 + 22 - fh), (cx + fx + 12, y0 + 22)], fill=(240, 120, 20))
    d.ellipse([cx - 45, y0 + 2, cx + 5, y0 + 16], fill=(80, 80, 80))
    for wx in range(x0 + 42, x1 - 45, 22):
        d.rectangle([wx, y0 + 36, wx + 12, y0 + 50], fill=(90, 130, 170))
    # drone ticks
    for i in range(5):
        dx, dy = x0 + 22 + i * 18, y0 + 8 + (i % 2) * 5
        d.line([dx - 5, dy, dx + 5, dy], fill=INK, width=2)
        d.line([dx, dy - 4, dx, dy + 4], fill=INK, width=2)
    d.rounded_rectangle([x0 + 34, y1 - 18, x0 + 150, y1 - 3], radius=3, fill=(255, 255, 255))
    d.text((x0 + 39, y1 - 16), "RUSSIA SAYS 918 DRONES", font=font(SANS_B, 7), fill=RED)


def scene_parliament(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(240, 244, 250))
    cx = (x0 + x1) // 2
    d.arc([cx - 55, y0 + 6, cx + 55, y1 + 20], start=180, end=360, fill=NAVY, width=3)
    d.line([cx - 55, y1 - 8, cx + 55, y1 - 8], fill=NAVY, width=3)
    d.rectangle([cx - 3, y0 + 2, cx + 3, y0 + 14], fill=RED)
    # vote bar 177-65
    bx0, by = x0 + 14, y1 - 16
    total = 177 + 65
    w1 = int((x1 - x0 - 28) * 177 / total)
    d.rectangle([bx0, by, bx0 + w1, by + 9], fill=TEAL)
    d.rectangle([bx0 + w1, by, x1 - 14, by + 9], fill=(180, 180, 180))
    f = font(SANS_B, 7)
    d.text((bx0 + 4, by + 1), "177 FOR", font=f, fill=(255, 255, 255))
    d.text((bx0 + w1 + 4, by + 1), "65", font=f, fill=(255, 255, 255))


def scene_chip(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(238, 240, 248))
    # capitol columns
    for i in range(5):
        cxp = x0 + 16 + i * 14
        d.rectangle([cxp, y0 + 12, cxp + 7, y1 - 10], fill=(200, 200, 210), outline=(140, 140, 150))
    d.polygon([(x0 + 8, y0 + 12), (x0 + 88, y0 + 12), (x0 + 48, y0 + 3)], fill=NAVY)
    # chip
    cx, cy = x1 - 42, (y0 + y1) // 2
    d.rectangle([cx - 20, cy - 16, cx + 20, cy + 16], fill=(30, 60, 40), outline=GOLD, width=2)
    d.rectangle([cx - 8, cy - 7, cx + 8, cy + 7], fill=GOLD)
    for px in range(cx - 16, cx + 17, 8):
        d.line([px, cy - 16, px, cy - 22], fill=GOLD, width=2)
        d.line([px, cy + 16, px, cy + 22], fill=GOLD, width=2)
    f = font(SANS_B, 9)
    d.rectangle([x0 + 10, y1 - 15, x0 + 112, y1 - 2], fill=(255, 255, 255))
    d.text((x0 + 14, y1 - 13), "NVDA -0.76% Thu", font=f, fill=RED)


def scene_bars(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(245, 248, 242))
    base = y1 - 14
    vals = [("SEOUL", 34, TEAL), ("TOKYO", 22, TEAL), ("TAIPEI", 26, TEAL), ("H.KONG", 12, RED)]
    bw = (x1 - x0 - 30) // 4
    for i, (lab, hh, col) in enumerate(vals):
        bx = x0 + 10 + i * bw
        d.rectangle([bx, base - hh, bx + bw - 8, base], fill=col)
        d.text((bx, base + 2), lab, font=font(SANS_B, 6), fill=INK)
    d.line([x0 + 8, base - 36, x1 - 30, base - 42], fill=TEAL, width=2)
    d.polygon([(x1 - 30, base - 46), (x1 - 22, base - 40), (x1 - 34, base - 38)], fill=TEAL)


def scene_climate(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(253, 243, 230))
    base = y1 - 12
    cols = [(250, 190, 60), (245, 150, 40), (240, 110, 30), (230, 70, 25), (200, 30, 30)]
    heights = [8, 13, 18, 24, 30]
    bw = 14
    for i, (hh, col) in enumerate(zip(heights, cols)):
        bx = x0 + 10 + i * (bw + 5)
        d.rectangle([bx, base - hh, bx + bw, base], fill=col, outline=(160, 60, 20))
    d.line([x0 + 8, base, x0 + 105, base], fill=INK, width=2)
    # thermometer with high mercury (kept clear of the top-right badge)
    tx = x1 - 26
    d.rounded_rectangle([tx, y0 + 18, tx + 12, y1 - 14], radius=6, fill=(255, 255, 255), outline=INK, width=2)
    d.rectangle([tx + 3, y0 + 22, tx + 9, y1 - 16], fill=RED)
    d.ellipse([tx - 3, y1 - 22, tx + 15, y1 - 4], fill=RED, outline=INK, width=2)
    for ty in range(y0 + 22, y1 - 18, 5):
        d.line([tx + 12, ty, tx + 16, ty], fill=INK, width=1)
    f = font(SANS_B, 9)
    d.rounded_rectangle([x0 + 110, y1 - 20, x1 - 32, y1 - 4], radius=3, fill=(255, 255, 255))
    d.text((x0 + 114, y1 - 18), "+2.05°C", font=f, fill=RED)


def scene_knesset(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(250, 246, 235))
    bx0, by = x0 + 12, y0 + 14
    total_w = x1 - x0 - 24
    w48 = int(total_w * 48 / 120)
    w46 = int(total_w * 46 / 120)
    d.rectangle([bx0, by, bx0 + w48, by + 12], fill=TEAL)
    d.rectangle([bx0 + w48, by, bx0 + w48 + w46, by + 12], fill=RED)
    d.rectangle([bx0 + w48 + w46, by, x1 - 12, by + 12], fill=(190, 190, 190))
    f = font(SANS_B, 7)
    d.text((bx0 + 3, by + 2), "48", font=f, fill=(255, 255, 255))
    d.text((bx0 + w48 + 3, by + 2), "46", font=f, fill=(255, 255, 255))
    d.text((x0 + 12, by + 15), "CHANGE 48 v NETANYAHU 46 of 120", font=font(SANS_B, 6.5), fill=NAVY)


def scene_sudan(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(248, 240, 220))
    # sudan blob
    d.polygon([(x0 + 18, y0 + 8), (x0 + 62, y0 + 4), (x0 + 70, y0 + 26), (x0 + 44, y1 - 8), (x0 + 20, y1 - 14)], fill=(220, 180, 90), outline=(150, 110, 40))
    # 4 chairs, one empty/crossed
    for i in range(4):
        cxp = x1 - 78 + i * 19
        d.rectangle([cxp, y0 + 18, cxp + 12, y0 + 32], fill=NAVY if i < 3 else (255, 255, 255), outline=NAVY)
        if i == 3:
            d.line([cxp, y0 + 18, cxp + 12, y0 + 32], fill=RED, width=2)
    d.text((x1 - 84, y0 + 36), "QUAD: UAE OUT", font=font(SANS_B, 7), fill=RED)


def scene_clipper(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(10, 18, 42))
    # stars
    for sx, sy in [(14, 8), (34, 18), (58, 6), (86, 14), (118, 8), (150, 20), (24, 34), (140, 36)]:
        d.ellipse([x0 + sx, y0 + sy, x0 + sx + 2, y0 + sy + 2], fill=(255, 255, 255))
    # Earth
    ecx, ecy = x0 + 34, y0 + 30
    d.ellipse([ecx - 15, ecy - 15, ecx + 15, ecy + 15], fill=(35, 95, 175), outline=(160, 210, 255), width=2)
    d.ellipse([ecx - 9, ecy - 8, ecx - 1, ecy - 1], fill=(60, 160, 90))
    d.ellipse([ecx + 1, ecy + 1, ecx + 9, ecy + 7], fill=(60, 160, 90))
    d.ellipse([ecx - 4, ecy + 5, ecx + 3, ecy + 10], fill=(60, 160, 90))
    # curved trajectory arc
    d.arc([ecx - 8, y0 + 6, x1 - 16, y1 - 2], start=95, end=300, fill=(255, 220, 120), width=2)
    # spacecraft with solar panels (kept clear of the top-right badge)
    sx, sy = x1 - 54, y0 + 30
    d.rectangle([sx - 26, sy - 4, sx - 8, sy + 6], fill=(90, 150, 220), outline=(200, 225, 255))
    d.rectangle([sx + 10, sy - 4, sx + 28, sy + 6], fill=(90, 150, 220), outline=(200, 225, 255))
    d.rectangle([sx - 7, sy - 6, sx + 9, sy + 8], fill=(230, 230, 235), outline=(160, 160, 170))
    d.ellipse([sx - 3, sy - 12, sx + 7, sy - 5], fill=(240, 240, 240), outline=(160, 160, 170))
    d.line([sx + 2, sy - 12, sx + 10, sy - 16], fill=(240, 240, 240), width=1)
    f = font(SANS_B, 8)
    d.rounded_rectangle([x0 + 54, y0 + 3, x0 + 120, y0 + 18], radius=3, fill=(255, 255, 255))
    d.text((x0 + 58, y0 + 5), "20:14 UTC", font=f, fill=NAVY)


def scene_nepal(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(235, 242, 248))
    d.polygon([(x0 + 6, y1 - 6), (x0 + 45, y0 + 6), (x0 + 80, y1 - 6)], fill=(110, 140, 170))
    d.polygon([(x0 + 55, y1 - 6), (x0 + 90, y0 + 12), (x1 - 55, y1 - 6)], fill=(90, 120, 155))
    # river
    for i in range(3):
        d.arc([x0 + 40, y0 + 18 + i * 8, x0 + 95, y0 + 34 + i * 8], start=0, end=180, fill=SEA, width=2)
    # certificate
    d.rectangle([x1 - 52, y0 + 8, x1 - 10, y1 - 10], fill=(255, 255, 255), outline=GOLD, width=2)
    d.text((x1 - 47, y0 + 13), "DEATH", font=font(SANS_B, 7), fill=NAVY)
    d.text((x1 - 47, y0 + 22), "CERT.", font=font(SANS_B, 7), fill=NAVY)
    d.line([x1 - 47, y1 - 16, x1 - 16, y1 - 16], fill=MUTED, width=1)


def scene_boat(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(180, 210, 230))
    d.rectangle([x0, y1 - 14, x1, y1], fill=SEA)
    cx, cy = (x0 + x1) // 2, y1 - 20
    d.polygon([(cx - 55, cy), (cx + 55, cy), (cx + 38, cy + 10), (cx - 38, cy + 10)], fill=(140, 90, 40))
    d.line([cx, cy, cx, cy - 26], fill=(90, 60, 30), width=2)
    d.polygon([(cx, cy - 26), (cx, cy - 4), (cx + 22, cy - 4)], fill=(250, 250, 250), outline=(160, 160, 160))
    for i in range(4):
        d.ellipse([cx - 34 + i * 16, cy - 8, cx - 26 + i * 16, cy], fill=(240, 200, 160))
    d.text(((x0 + x1) // 2 - 4, y0 + 3), "?", font=font(SANS_B, 13), fill=RED)
    d.text((x0 + 8, y1 - 12), "176 ABOARD", font=font(SANS_B, 7), fill=(255, 255, 255))


def scene_chess(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(245, 240, 230))
    bx, by, s = x0 + 14, y0 + 5, 9
    for r in range(4):
        for c in range(4):
            col = (240, 230, 200) if (r + c) % 2 == 0 else (140, 100, 60)
            d.rectangle([bx + c * s, by + r * s, bx + (c + 1) * s, by + (r + 1) * s], fill=col)
    d.ellipse([bx + 8, by + 8, bx + 17, by + 17], fill=(255, 255, 255), outline=INK)
    d.ellipse([bx + 24, by + 20, bx + 33, by + 29], fill=INK)
    f = font(SANS_B, 13)
    d.text((x1 - 80, y0 + 22), "5 - 3", font=f, fill=NAVY)
    d.text((x1 - 80, y0 + 38), "41-move draw", font=font(SANS_B, 7), fill=MUTED)


def scene_bitcoin(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(250, 246, 230))
    cx, cy = x0 + 32, (y0 + y1) // 2
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=(240, 170, 30), outline=(180, 120, 10), width=2)
    d.text((cx - 7, cy - 9), "B", font=font(SANS_B, 16), fill=(255, 255, 255))
    pts = [(x0 + 58, y0 + 10), (x0 + 82, y0 + 16), (x0 + 104, y0 + 12), (x1 - 16, y1 - 12)]
    d.line(pts, fill=RED, width=3)
    d.polygon([(x1 - 16, y1 - 12), (x1 - 26, y1 - 14), (x1 - 18, y1 - 22)], fill=RED)
    d.text((x0 + 58, y1 - 14), "$52,000", font=font(SANS_B, 9), fill=RED)


def scene_riyadh(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(240, 230, 200))
    heights = [26, 38, 30, 44, 24]
    for i, hh in enumerate(heights):
        bx = x0 + 12 + i * 26
        d.rectangle([bx, y1 - 8 - hh, bx + 18, y1 - 8], fill=(170, 160, 140), outline=(120, 110, 90))
    # smoke plume
    cx = x0 + 90
    d.ellipse([cx - 16, y0 + 2, cx + 16, y0 + 16], fill=(90, 90, 90))
    d.ellipse([cx - 8, y0 + 12, cx + 10, y0 + 24], fill=(120, 120, 120))
    # missile arc + intercept burst above towers (drawn over the smoke)
    d.arc([x0 + 30, y0 + 1, x0 + 118, y0 + 30], start=200, end=340, fill=RED, width=2)
    bx, by = x0 + 106, y0 + 12
    for dx, dy in [(-9, 0), (9, 0), (0, -8), (0, 8), (-6, -6), (6, 6), (-6, 6), (6, -6)]:
        d.line([bx, by, bx + dx, by + dy], fill=(240, 140, 20), width=2)
    d.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=(250, 210, 40))
    d.rectangle([x0 + 30, y0 + 2, x0 + 84, y0 + 28], fill=(255, 255, 255))
    d.text((x0 + 35, y0 + 4), "4 HURT", font=font(SANS_B, 9), fill=RED)
    d.text((x0 + 35, y0 + 16), "01:59", font=font(SANS_B, 9), fill=RED)


SCENES = [scene_tanker, scene_leaders, scene_mall, scene_parliament, scene_chip,
          scene_climate, scene_knesset, scene_clipper, scene_nepal, scene_boat,
          scene_chess, scene_bitcoin, scene_riyadh]

FEATURES = [
    ("MIDDLE EAST • ENERGY / WAR", "CLAIM / CONFIRMED",
     "Hormuz risk rises but Brent falls 2.5% as US stocks build",
     "Brent settled $92.94 Thu (-2.5%), WTI $84.36 (-3%) on US inventories +3.3m bbl and record output.",
     "JMIC Thu names Wed-struck LNG Glasgow; Iran mine claims unconfirmed, no ship named (CLAIM).",
     "Thu 3 Dec • Reuters • UKMTO • JMIC"),
    ("ASIA • DIPLOMACY", "CONFIRMED",
     "Kim wraps first state visit to China since 1982; Xi pledges firm support",
     "Thu: Tianjin port and Haihe Dairy visit with Ri Sol Ju; state visit wrapped up Thu.",
     "Tue Great Hall talks, 21-gun salute; first state visit by a North Korean leader since 1982.",
     "Thu 3 Dec • Reuters • KCNA • CCTV"),
    ("EUROPE • WAR", "CONFIRMED",
     "Kyiv mall strike kills four; fifth death in morning attacks",
     "Obolon mall roof hit Thu; Mayor Klitschko put injured at 36 by evening, 22 in hospital.",
     "Germany summons Russian envoy. Russia says 918 drones downed (CLAIM).",
     "Thu 3 Dec • Reuters • Klitschko • German FM"),
    ("INDIA • POLITICS", "CONFIRMED",
     "Parliament passes women's quota bills; Lok Sabha to grow to 850",
     "Rajya Sabha 177-65 Thu; three bills clear Parliament, go to states.",
     "33% women reservation; Lok Sabha max 850 (+50%).",
     "Thu 3 Dec • PTI"),
    ("NORTH AMERICA • TECH", "CONFIRMED",
     "Huang concedes Nvidia chips smuggled to China; senators vow wider probe",
     "'Regretfully, I do believe computers are being smuggled with our chips in it' - supply-chain leakages.",
     "Thu close: NVDA -0.76% $150.57; Nasdaq +0.34%, S&P +0.06%, Dow -0.20%.",
     "Thu 3 Dec • Reuters • AP"),
    ("GLOBAL • CLIMATE", "CONFIRMED",
     "November first month 2°C above pre-industrial, WMO warns",
     "Preliminary Copernicus: +2.05°C vs 1850-1900, beats Dec 2023 by 0.27°C; 15 days at 2°C+.",
     "WMO Thu: strongest El Niño since 1950, near-100% to Mar 2027. One month is not the Paris long-term limit.",
     "Thu 3 Dec • Copernicus • AP • WMO"),
    ("MIDDLE EAST • POLITICS", "CONFIRMED",
     "Eisenkot back on track as Bennett's partners break with him",
     "All six Bennett partners break Thu, negotiate with Eisenkot directly.",
     "Change 48, Netanyahu 46 of 120; deadline Dec 6. Netanyahu Thu renews unity offer.",
     "Thu 3 Dec • Reuters"),
    ("SPACE • SCIENCE", "OFFICIAL",
     "Europa Clipper swings past Earth toward Jupiter",
     "Closest approach Thu 20:14 UTC, 3,228 km over Atlantic west of Africa; nine instruments calibrated.",
     "Gravity assist bends path to Jupiter orbit Apr 2030; 49 Europa flybys planned.",
     "Thu 3 Dec • NASA"),
    ("SOUTH ASIA • DISASTER", "OFFICIAL",
     "Nepal declares 3,915 flood missing dead; toll reaches 5,366",
     "3,915 declared dead Thu; 623 foreigners from 19 countries.",
     "Aug 26 glacial flood; families can claim certificates.",
     "Thu 3 Dec • NDRRMA • AFP"),
    ("AFRICA • MIGRATION", "REPORTED",
     "224 missing feared dead after migrant boat reaches Mauritania",
     "Left Bargny Nov 19 with 395 (official); 176 reached Nouadhibou sick/dehydrated (IOM).",
     "Only 4 deaths recorded; figures conflict, verification ongoing.",
     "Thu 3 Dec • IOM • AFP"),
    ("EUROPE • SPORT", "OFFICIAL",
     "Sindarov holds Gukesh to draw, leads 5-3 with six to play",
     "Game 8 Thu: 41-move draw, Symmetrical English; Gukesh White, still winless.",
     "Sindarov needs 2.5 pts from 6 for the 7.5 title mark.",
     "Thu 3 Dec • FIDE • Chess.com"),
    ("GLOBAL • CRYPTO", "CONFIRMED",
     "Bitcoin falls 12% to $52,000 as encryption warning lifts cyber stocks",
     "Low $50,903 Thu, two-year low; Strategy (MSTR) -15.49% to $70.96.",
     "Wed NSA warning (context): Thu Palo Alto +14.17%, CrowdStrike +13.53%.",
     "Thu 3 Dec • Market closes • NSA (Wed)"),
    ("MIDDLE EAST • SECURITY", "CONFIRMED",
     "Houthi missile debris hits Riyadh tower, injuring four",
     "Saudi defences intercepted cruise missile Thu 01:59 local; debris hit Olaya office tower.",
     "Two Saudis, two Egyptians hurt, minor-moderate (Civil Defence).",
     "Thu 3 Dec • Reuters • Saudi Civil Defence"),
]

BRIEFS = [
    "Seoul: Beijing drops denuclearisation talk (JoongAng)",
    "China services PMI 51.4 beats 50.6 forecast (RatingDog)",
    "Kospi +3.17% 5,518; Nikkei +1.61% Thu (Closes)",
    "Sensex -0.31% 83,367; RBI decision Fri (PTI)",
    "US jobless claims 181,000, lowest since 1969 (Reuters)",
    "US ISM services 55.8, nine-month high Thu (ISM)",
    "Gold +1.93% to $3,729.55, two-week high (Reuters)",
    "Hasan execution moved to Sat Dec 5; halt sought (CNN)",
    "Gaza floods swamp 67 tent camps; 4,902 families (Reports)",
    "M5.3 quake off Mackay shakes Queensland (Xinhua)",
    "Sudan welcomes UAE Quad exit Thu (Reuters)",
    "US officials meet AI accord signers Thu (White House)",
    "China RMB 300m loan for 504 Maldives homes (PTI)",
    "Kerala Rs 50 crore fund for landslide loans (Dec 3)",
    "Tehran vows to break US naval blockade (Reports)",
    "US proposes ultra-processed food definition (Reports)",
    "Senegal urges France open 1944 archives (Dec 3)",
    "Guinea-Bissau delays elections to Nov 2028 (Reports)",
    "Gambia votes Sat: Barrow seeks 3rd term (Reuters)",
    "Arizona creek +5 ft in 30 min; toll 3+ (AP)",
    "Sarfaraz 65 off 19 keeps Mumbai alive (SMAT)",
    "MI Emirates beat Dubai; Rashid 3-29 (ILT20)",
    "Gulf maritime incidents reach 150 (Splash247)",
    "Kharkiv night strike injures nine (Mayor Terekhov)",
    "Taiex +1.92% reclaims 42,000 Thu (Closes)",
    "Bargny families mourn; mayor travels (AFP)",
    "Seoul court upholds Kim Keon Hee 5 years; total 9 (JoongAng)",
]

BADGE_COLORS = {"OFFICIAL": (15, 35, 64), "CONFIRMED": (14, 107, 107),
                "REPORTED": (184, 134, 11), "CLAIM / CONFIRMED": (193, 39, 45)}


def draw_feature(d, idx, x, y, w, h, large=False):
    x, y, w, h = int(x), int(y), int(w), int(h)
    kicker, conf, headline, det1, det2, src = FEATURES[idx]
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=(180, 170, 150), width=1)
    scene_h = 72 if large else 46
    SCENES[idx](d, (x + 3, y + 3, x + w - 3, y + 3 + scene_h))
    num_badge(d, x + 6, y + 6, idx + 1, r=12 if large else 10)
    bf = font(SANS_B, 8)
    bw = d.textlength(conf, font=bf) + 10
    badge(d, x + w - 6 - bw, y + 6, conf, BADGE_COLORS[conf])
    ty = y + 3 + scene_h + (4 if large else 3)
    d.text((x + 7, ty), kicker, font=font(SANS_B, 8 if large else 7), fill=RED)
    ty += 12 if large else 9
    hf = font(SERIF_B, 15 if large else 11)
    ty = draw_wrapped(d, x + 7, ty, headline, hf, NAVY, w - 14,
                      18 if large else 12, max_lines=3)
    ty += 2 if large else 1
    df = font(SANS, 9 if large else 7.5)
    lh = 11 if large else 8.5
    for det in (det1, det2):
        room = int((y + h - 13 - ty) // lh)
        if room <= 0:
            break
        ty = draw_wrapped(d, x + 7, ty, det, df, INK, w - 14, lh, max_lines=min(3, room))
    d.text((x + 7, y + h - 12), src, font=font(SANS, 7 if large else 6.5), fill=MUTED)


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(225, 238, 248), outline=NAVY, width=1)
    d.text((x + 8, y + 4), "WHERE IT HAPPENED - pins match story numbers", font=font(SANS_B, 9), fill=NAVY)
    mx0, my0, mx1, my1 = x + 8, y + 20, x + w - 176, y + h - 8
    # continent blobs (simplified equirectangular-ish)
    def blob(points, col=(170, 195, 150)):
        d.polygon(points, fill=col, outline=(120, 140, 105))
    Wm, Hm = mx1 - mx0, my1 - my0
    def P(fx, fy):
        return (mx0 + fx * Wm, my0 + fy * Hm)
    blob([P(0.02, 0.18), P(0.20, 0.10), P(0.26, 0.28), P(0.20, 0.45), P(0.08, 0.42), P(0.03, 0.30)])  # N America
    blob([P(0.17, 0.50), P(0.27, 0.52), P(0.25, 0.78), P(0.19, 0.92), P(0.16, 0.65)])  # S America
    blob([P(0.44, 0.16), P(0.56, 0.12), P(0.58, 0.28), P(0.50, 0.34), P(0.45, 0.28)])  # Europe
    blob([P(0.46, 0.36), P(0.60, 0.36), P(0.62, 0.58), P(0.55, 0.82), P(0.48, 0.60)])  # Africa
    blob([P(0.58, 0.14), P(0.90, 0.12), P(0.94, 0.34), P(0.80, 0.52), P(0.66, 0.44), P(0.59, 0.28)])  # Asia
    blob([P(0.84, 0.66), P(0.95, 0.66), P(0.94, 0.84), P(0.85, 0.82)])  # Australia
    pins = [(0.655, 0.33), (0.805, 0.29), (0.56, 0.20), (0.695, 0.43), (0.16, 0.30),
            (0.92, 0.55), (0.555, 0.355), (0.38, 0.55), (0.72, 0.375), (0.435, 0.43),
            (0.475, 0.25), (0.30, 0.70), (0.62, 0.39)]
    for i, (fx, fy) in enumerate(pins):
        px, py = P(fx, fy)
        d.ellipse([px - 6.5, py - 6.5, px + 6.5, py + 6.5], fill=RED, outline=(255, 255, 255), width=1)
        t = str(i + 1)
        f = font(SANS_B, 7 if i < 9 else 6)
        tw = d.textlength(t, font=f)
        d.text((px - tw / 2, py - 4), t, font=f, fill=(255, 255, 255))
    places = ["1 Hormuz", "2 Beijing", "3 Kyiv", "4 Delhi", "5 Washington",
              "6 Global (Nov heat)", "7 Jerusalem", "8 Atlantic flyby", "9 Nepal", "10 Nouadhibou",
              "11 Geneva", "12 Global", "13 Riyadh"]
    for j, p in enumerate(places):
        col, row = divmod(j, 7)
        d.text((x + w - 168 + col * 84, y + 20 + row * 11), p, font=font(SANS, 7.5), fill=INK)


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    M = 10
    # top bar
    d.rectangle([0, 0, W, 26], fill=NAVY)
    d.text((M, 6), "THE WORLD ON ONE PAGE", font=font(SANS_B, 12), fill=(255, 255, 255))
    right = "40 DATED STORIES - 9 REGIONS - EVERY ONE FROM THURSDAY 3 DEC 2026, UTC"
    rf = font(SANS_B, 10)
    d.text((W - M - d.textlength(right, font=rf), 7), right, font=rf, fill=(255, 220, 120))
    # date
    date = "Thursday 3 December 2026"
    df = font(SERIF_B, 46)
    d.text(((W - d.textlength(date, font=df)) / 2, 30), date, font=df, fill=NAVY)
    # standfirst
    stand = "Hormuz risk rises but Brent falls 2.5% - November crosses 2°C heat mark - Kyiv mall strike kills four as Germany summons envoy"
    y = draw_wrapped(d, 60, 88, stand, font(SERIF_B, 12), RED, W - 120, 16, max_lines=2)
    # timeline
    d.rectangle([M, 118, W - M, 142], fill=NAVY)
    tl = "UTC THURSDAY: 02:21 Queensland M5.3  -  05:38 Nepal declares 3,915 dead  -  c.06:00 Kyiv mall hit  -  14:00 Chess Game 8 drawn  -  20:14 Clipper flyby  -  Thu US close: Nasdaq +0.34%"
    d.text((M + 6, 125), tl, font=font(SANS_B, 8), fill=(255, 255, 255))
    # by the numbers
    nums = [("$92.94", "Brent Thu close"), ("+2.05°C", "November vs pre-industrial"),
            ("5,366", "Nepal flood toll"), ("850", "Lok Sabha max seats"),
            ("5-3", "chess after Game 8"), ("$52,000", "Bitcoin Thu, -12%")]
    d.rectangle([M, 146, W - M, 188], fill=(255, 255, 255), outline=NAVY, width=1)
    d.text((M + 6, 149), "BY THE NUMBERS", font=font(SANS_B, 8), fill=RED)
    cw = (W - 2 * M) / 6
    for i, (v, lab) in enumerate(nums):
        cx = M + i * cw + cw / 2
        vf = font(SERIF_B, 19)
        d.text((cx - d.textlength(v, font=vf) / 2, 160), v, font=vf, fill=NAVY)
        lf = font(SANS, 7)
        d.text((cx - d.textlength(lab, font=lf) / 2, 180), lab, font=lf, fill=MUTED)
    # larges
    lw = (W - 2 * M - 12) / 3
    for i in range(3):
        draw_feature(d, i, M + i * (lw + 6), 192, lw, 194, large=True)
    # mediums: 2 rows of 5 (taller boxes so 3-line headlines keep both detail lines)
    mw = (W - 2 * M - 24) / 5
    for r in range(2):
        for c in range(5):
            idx = 3 + r * 5 + c
            draw_feature(d, idx, M + c * (mw + 6), 392 + r * 160, mw, 154, large=False)
    # map + date check
    draw_map(d, M, 710, 610, 96)
    dx = M + 616
    d.rectangle([dx, 710, W - M, 806], fill=(255, 255, 255), outline=RED, width=1)
    d.text((dx + 8, 714), "DATE CHECK - NOT THURSDAY'S NEWS", font=font(SANS_B, 9), fill=RED)
    checks = [
        "Buffett died Tue Dec 1, 96 - Thu tributes are not the event",
        "Huang House Tue, Teter Wed - Senate Thu counts",
        "NSA warning Wed Dec 2 - Thu market reaction counts",
        "Epstein Act II Senate Wed; SCOTUS AR-15 Wed - not Thu",
        "LNG Glasgow strike Wed - JMIC naming Thu counts",
        "Kyiv Wed strikes, 24+ killed - context in story 3 only",
        "China mineral pause Nov 24 to Jan 27 - not Dec 3",
        "Dec 4 jobs, RBI, chess Game 9 - not Dec 3 news",
    ]
    cy = 728
    for ch in checks:
        cy = draw_wrapped(d, dx + 8, cy, "- " + ch, font(SANS, 7.5), INK, W - M - dx - 16, 9, max_lines=1)
    # briefs
    d.text((M, 812), "ALSO ON THURSDAY 3 DECEMBER - 27 MORE DATED STORIES", font=font(SERIF_B, 13), fill=NAVY)
    d.line([M, 830, W - M, 830], fill=RED, width=2)
    col_w = (W - 2 * M - 16) / 3
    bf = font(SANS, 8)
    bfb = font(SANS_B, 8)
    for i, b in enumerate(BRIEFS):
        col, row = divmod(i, 9)
        bx = M + col * (col_w + 8)
        by = 836 + row * 15
        n = 14 + i
        d.text((bx, by), f"{n}.", font=bfb, fill=RED)
        draw_wrapped(d, bx + 24, by, b, bf, INK, col_w - 24, 9, max_lines=1)
    # footer
    d.rectangle([0, 972, W, H], fill=NAVY)
    foot1 = ("CONFIDENCE: OFFICIAL = authority's own word/count  -  CONFIRMED = 2+ outlets  -  "
             "REPORTED = one outlet/monitor  -  CLAIM = one side's word, unverified")
    d.text((M, 978), foot1, font=font(SANS_B, 8), fill=(255, 255, 255))
    foot2 = "Times UTC unless labelled - drawings made in code - press time Fri 4 Dec 2026 - complete Thursday 3 Dec in every time zone"
    d.text((M, 992), foot2, font=font(SANS, 8), fill=(255, 220, 120))
    foot3 = "Sources named in each story. Claims stay claims: Hormuz tanker and Russian drone counts are badged, never stated as fact."
    d.text((M, 1006), foot3, font=font(SANS, 8), fill=(255, 255, 255))

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "poster.png")
    img.save(out, optimize=True)
    data = open(out, "rb").read()
    print(f"poster.png bytes={len(data)} sha256={hashlib.sha256(data).hexdigest()} size={img.size}")


if __name__ == "__main__":
    main()
