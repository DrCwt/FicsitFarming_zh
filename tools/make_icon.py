# -*- coding: utf-8 -*-
"""生成 128x128 mod 图标（Resources/Icon128.png）。"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "plugin", "Resources", "Icon128.png")
S = 128
BG = (32, 36, 44, 255)        # 深板岩灰
ACCENT = (240, 154, 52, 255)  # Ficsit 橙
TEXT = (255, 255, 255, 255)

img = Image.new("RGBA", (S, S), BG)
d = ImageDraw.Draw(img)

# 圆角底 + 橙色描边（用超采样再缩小，得到抗锯齿）
SS = 4
big = Image.new("RGBA", (S * SS, S * SS), (0, 0, 0, 0))
bd = ImageDraw.Draw(big)
bd.rounded_rectangle([2 * SS, 2 * SS, (S - 2) * SS, (S - 2) * SS],
                     radius=18 * SS, fill=BG, outline=ACCENT, width=3 * SS)

# 齿轮感外圈：8 个齿
import math
cx = cy = (S / 2) * SS
r_out = 46 * SS
r_in = 40 * SS
for k in range(8):
    a0 = math.radians(k * 45 - 12)
    a1 = math.radians(k * 45 + 12)
    pts = []
    for a in (a0, a1):
        pts.append((cx + r_out * math.cos(a), cy + r_out * math.sin(a)))
    for a in (a1, a0):
        pts.append((cx + r_in * math.cos(a), cy + r_in * math.sin(a)))
    bd.polygon(pts, fill=ACCENT)

big = big.resize((S, S), Image.LANCZOS)
img = Image.alpha_composite(img, big)
d = ImageDraw.Draw(img)

# 中央“汉”字
font = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 62)
bbox = d.textbbox((0, 0), "汉", font=font)
w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
d.text(((S - w) / 2 - bbox[0], (S - h) / 2 - bbox[1] - 2), "汉", font=font, fill=TEXT)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
img.convert("RGBA").save(OUT, "PNG", optimize=True)
print("wrote", OUT, os.path.getsize(OUT), "bytes")
