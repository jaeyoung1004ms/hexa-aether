#!/usr/bin/env python3
"""드라이브 '헥사 에테르 스프라이트' 원본 PNG(1024px) → 게임용 WebP(384px). 원본은 수정하지 않음.
사용법: python3 tools/make_sprites.py <원본 폴더>   (opencv-python-headless, pillow 필요)
"""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

src, out = Path(sys.argv[1]), Path(__file__).resolve().parent.parent / "assets/sprites"
for f in sorted(src.glob("*.png")):
    im = np.array(Image.open(f).convert("RGBA"))
    a = im[..., 3]
    a[a < 10] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0).astype(np.uint8), connectivity=8)
    for i in range(1, n):  # 눈에 안 보이는 얼룩 제거
        if a[lab == i].max() < 40:
            a[lab == i] = 0
    if f.stem in ("nix", "undine"):  # 발밑 물웅덩이 제거(떠오르는 몸과 함께 움직이지 않게)
        n, lab, st, _ = cv2.connectedComponentsWithStats((a > 200).astype(np.uint8), connectivity=8)
        body = cv2.dilate((lab == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((5, 5), np.uint8))
        low = np.zeros_like(body)
        low[874 if f.stem == "undine" else 884:] = 1
        a[(low == 1) & (body == 0)] = 0
    p = im.astype(np.float32)
    p[..., :3] *= p[..., 3:] / 255  # 가장자리에 흰 테가 생기지 않게 알파를 곱해 축소
    p = cv2.resize(p, (384, 384), interpolation=cv2.INTER_AREA)
    p[..., :3] /= np.maximum(p[..., 3:] / 255, 1e-3)
    Image.fromarray(p.clip(0, 255).round().astype(np.uint8), "RGBA").save(out / f"{f.stem}.webp", quality=90, method=6)
