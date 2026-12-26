#!/usr/bin/env python3
"""앱 아이콘(적응형)과 시작 화면 그림. 사용법: python3 app/make_icons.py"""
import math, shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
A = Path(__file__).resolve().parent; RES = A / 'android/app/src/main/res'; N = 1024
def hexa(r, dy=0): return [(N/2 + r*math.cos(math.radians(60*i-90)), N/2 + r*math.sin(math.radians(60*i-90)) + dy) for i in range(6)]
# 바탕
bg = Image.new('RGB', (N, N), '#0b1120'); glow = Image.new('L', (N, N), 0)
ImageDraw.Draw(glow).ellipse((190, 190, 834, 834), fill=170); bg.paste(Image.new('RGB', (N, N), '#2563a8'), mask=glow.filter(ImageFilter.GaussianBlur(130)))
# 앞그림: 기기가 어떤 모양으로 잘라도 남는 가운데 66/108 안에 육각형을 맞춤. 4배로 그려 줄임
S = 4; H = 312
fg = Image.new('RGBA', (N, N)); art = Image.open(A.parent / 'assets/portraits/ella.webp').convert('RGBA').crop((86, 30, 426, 370)).resize((H*2, H*2), Image.LANCZOS)
lay = Image.new('RGBA', (N, N)); lay.paste(art, (N//2 - H, 230))
def poly(r, fill=255): m = Image.new('L', (N*S, N*S), 0); ImageDraw.Draw(m).polygon([(x*S, y*S) for x, y in hexa(r)], fill=fill); return m.resize((N, N), Image.LANCZOS)
fg.paste(Image.new('RGBA', (N, N), '#fbbf24'), mask=poly(H + 9)); inner = poly(H - 9)
fg.paste(bg.convert('RGBA'), mask=inner)
tmp = Image.alpha_composite(fg, lay); fg.paste(tmp, mask=inner)
for d in list(RES.glob('drawable*')) + list(RES.glob('mipmap*')): shutil.rmtree(d)
def save(im, d, n, size): (RES / d).mkdir(exist_ok=True); im.resize((size, size), Image.LANCZOS).save(RES / d / n)
full = Image.alpha_composite(bg.convert('RGBA'), fg); c = int(N * 18 / 108); legacy = full.crop((c, c, N - c, N - c))
save(legacy, 'mipmap-xxxhdpi', 'ic_launcher.png', 192)
save(fg, 'mipmap-xxxhdpi', 'ic_launcher_foreground.png', 432); save(bg.convert('RGB'), 'mipmap-xxxhdpi', 'ic_launcher_background.png', 432)
# 안드로이드 13의 단색 아이콘
mono = Image.new('RGBA', (N, N)); ring = Image.composite(Image.new('L', (N, N), 0), poly(H + 9), poly(H - 26)); cr = Image.new('L', (N, N), 0)
ImageDraw.Draw(cr).polygon([(512, 352), (606, 470), (512, 672), (418, 470)], fill=255); mono.paste('white', mask=Image.composite(cr, ring, cr))
save(mono, 'mipmap-xxxhdpi', 'ic_launcher_mono.png', 432)
save(fg, 'drawable-xxxhdpi', 'splash_icon.png', 1152)
(RES / 'mipmap-anydpi-v26').mkdir(exist_ok=True)
(RES / 'mipmap-anydpi-v26/ic_launcher.xml').write_text('''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@mipmap/ic_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
    <monochrome android:drawable="@mipmap/ic_launcher_mono"/>
</adaptive-icon>
''')
v = RES / 'values/ic_launcher_background.xml'
if v.exists(): v.unlink()
# 미리보기와 스토어용 512
full.crop((c, c, N - c, N - c)).convert('RGB').resize((512, 512), Image.LANCZOS).save(A / 'store_icon_512.png')
