#!/usr/bin/env python3
"""그림이 없는 맵 4종의 타일/배경을 기존 원본 그림에서 색을 바꿔 생성

새 원본을 그리면 같은 이름으로 교체하세요. (예: plains_tiles.png, plains_bg.png)
준비:   pip3 install opencv-python-headless numpy
사용법: python3 tools/make_variants.py <원본 assets>   # 같은 폴더의 maps/, tiles/에 저장
"""
import sys
from pathlib import Path

import cv2
import numpy as np

root = Path(sys.argv[1])


def load(kind, *names):
    for n in names:
        p = root / kind / f"{n}.png"
        if p.exists():
            return cv2.imread(str(p), cv2.IMREAD_UNCHANGED)
    sys.exit(f"원본이 없습니다: {kind}/{names[0]}.png")


def hsv(bgr, hue=None, sat=1.0, val=1.0, gamma=1.0):
    h = cv2.cvtColor(bgr.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    if hue is not None:
        h[..., 0] = (hue + ((h[..., 0] + 90) % 180 - 90 - 14).clip(-10, 10) * 0.5) % 180
    h[..., 1] = (h[..., 1] * sat).clip(0, 255)
    h[..., 2] = (255 * (h[..., 2] / 255) ** gamma * val).clip(0, 255)
    return cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)


def mix(a, b, m):
    return a * (1 - m[..., None]) + b * m[..., None]


CW, CH = 448, 378
yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
# 블록 윗면(잔디/물) 마스크
FACE = 1 / (1 + np.exp((yy - (268 - np.abs(xx - 224) * 0.55)) / 5))


def cell(img, c, r):
    return img[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW].copy()


def orange_mask(bgr):
    h = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    m = ((h[..., 0] < 24) & (h[..., 1] > 118)).astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), 2.2)


def build(tw, cr, grass, stone, water, water_src=None):
    out = np.zeros_like(tw)
    for r in range(2):
        for c in range(3):
            src = cr if (water_src is not None and (c, r) == (2, 0)) else tw
            px = cell(src, c, r)
            b = px[..., :3]
            f = hsv(b, **stone)
            if (c, r) == (0, 0):
                f = mix(f, hsv(b, **grass), FACE)
            elif (c, r) == (2, 0):
                f = mix(f, hsv(b, **water), FACE)
                if water_src is None:
                    f = mix(f, hsv(b, **grass), orange_mask(b) * FACE)
            elif (c, r) == (0, 1):
                f = mix(b.astype(np.float32), hsv(b, **grass), orange_mask(b) * (yy < 330) * 0.25)
            elif (c, r) == (2, 1):
                f = b.astype(np.float32)
            px[..., :3] = f.clip(0, 255).astype(np.uint8)
            out[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW] = px
    return out


tw, cr = load("tiles", "twin_bridge_tiles", "twin_bridges_tiles"), load("tiles", "crystal_cave_tiles", "crystal_altar_tiles")
SHEETS = {
    "plains": build(tw, cr, dict(hue=42, sat=0.82, val=1.0, gamma=0.88), dict(sat=0.75, val=1.05), dict(hue=101, sat=1.5, val=0.98)),
    "sky_spire": build(tw, cr, dict(hue=33, sat=0.62, val=1.12, gamma=0.8), dict(sat=0.28, val=1.22, gamma=0.85), dict(hue=98, sat=1.1, val=1.08)),
    "canyon": build(tw, cr, dict(hue=17, sat=0.62, val=1.2, gamma=0.72), dict(hue=9, sat=1.25, val=1.05, gamma=0.9), dict(hue=14, sat=0.9, val=0.72)),
    "eclipse_ruins": build(tw, cr, dict(hue=68, sat=0.6, val=0.82, gamma=0.92), dict(hue=88, sat=0.3, val=0.95, gamma=0.9), dict(sat=1.0, val=1.1), water_src=True),
}
for k, v in SHEETS.items():
    cv2.imwrite(str(root / "tiles" / f"{k}_tiles.png"), v)


# ---- 배경 ----
bt = load("maps", "twin_bridge_bg", "twin_bridges_bg")[..., :3]
bg = load("maps", "glacial_cave_bg")[..., :3]
H, W = bt.shape[:2]
Y = np.mgrid[0:H, 0:W][0].astype(np.float32) / H


def split(img, sky, land, y0, soft=0.05):
    """위쪽은 하늘색, 아래쪽은 땅 색으로 자연스럽게 섞음"""
    lum = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255, (0, 0), 3)
    m = 1 / (1 + np.exp((Y - y0 - (lum - 0.45) * 0.25) / soft))
    return mix(land, sky, m.astype(np.float32))


swap = bt[..., ::-1].copy()  # 노을(주황) -> 맑은 하늘(파랑)
BGS = {
    "plains": split(bt, hsv(swap, sat=0.75, val=1.1, gamma=0.85), hsv(bt, hue=42, sat=0.7, val=1.0, gamma=0.8), 0.52),
    "sky_spire": split(bt, hsv(swap, sat=0.5, val=1.2, gamma=0.7), hsv(bt, hue=30, sat=0.45, val=1.1, gamma=0.7), 0.66)[:, ::-1],
    "canyon": hsv(bt, hue=10, sat=1.05, val=1.05, gamma=0.85)[:, ::-1],
    "eclipse_ruins": hsv(bg, hue=82, sat=0.75, val=0.9)[:, ::-1],
}
for k, v in BGS.items():
    cv2.imwrite(str(root / "maps" / f"{k}_bg.png"), v.clip(0, 255).astype(np.uint8))
print("생성:", ", ".join(SHEETS))
