#!/usr/bin/env python3
"""홈 화면 아이콘 생성 (엘라 초상화 + 육각형). 사용법: python3 tools/make_icons.py"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

root = Path(__file__).resolve().parent.parent
N = 1024


def hexagon(r):
    return [(N / 2 + r * math.cos(math.radians(60 * i - 90)), N / 2 + r * math.sin(math.radians(60 * i - 90))) for i in range(6)]


bg = Image.new("RGB", (N, N), "#0b1120")
glow = Image.new("L", (N, N), 0)
ImageDraw.Draw(glow).ellipse((190, 150, 834, 794), fill=170)
bg.paste(Image.new("RGB", (N, N), "#2563a8"), mask=glow.filter(ImageFilter.GaussianBlur(130)))
d = ImageDraw.Draw(bg)
p = hexagon(400)
d.line(p + p[:2], fill="#fbbf24", width=22, joint="curve")
# 상반신만 잘라 육각형 안에 배치
art = Image.open(root / "assets/portraits/ella.webp").convert("RGBA").crop((86, 30, 426, 370)).resize((800, 800), Image.LANCZOS)
layer = Image.new("RGBA", (N, N))
layer.paste(art, (112, 150))
m = Image.new("L", (N, N), 0)
ImageDraw.Draw(m).polygon(hexagon(389), fill=255)
bg.paste(layer.convert("RGB"), mask=Image.composite(layer.getchannel("A"), Image.new("L", (N, N), 0), m))
out = root / "icons"
out.mkdir(exist_ok=True)
for s in (180, 192, 512):
    bg.resize((s, s), Image.LANCZOS).save(out / f"icon-{s}.png")
