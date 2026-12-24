#!/usr/bin/env python3
"""제미나이 도트 그림(1024px, 보통 80×80칸, 골렘은 64×64칸)을 격자에 맞춰 정리 → 게임용 WebP(480px 안팎).
칸마다 가운데 색만 읽어 번짐과 어긋남을 없앰. 원본은 수정하지 않음.
사용법: python3 tools/make_dots.py <원본 폴더> <출력 폴더>   (numpy, opencv-python-headless, pillow 필요)
"""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
for f in sorted(src.glob("*.png")):
    im = np.array(Image.open(f).convert("RGBA")).astype(np.float32)
    # 도트 한 칸의 크기를 재서 칸 수를 정함
    d = np.abs(np.diff(im[..., :3] * (im[..., 3:] > 100), axis=1)).sum((0, 2))
    pw = np.abs(np.fft.rfft(d - d.mean(), 65536))
    s = im.shape[0] / min((80, 64, 96, 72), key=lambda n: -pw[int(65536 * n / im.shape[0]) - 60:int(65536 * n / im.shape[0]) + 60].max())
    N = round(im.shape[0] / s)
    UP = round(480 / N)
    if (im[..., 3] > 250).mean() > 0.98:  # 투명 배경이 아니면 모서리와 이어진 배경색을 지움
        bg = np.median(np.concatenate([im[:4, :, :3].reshape(-1, 3), im[-4:, :, :3].reshape(-1, 3)]), axis=0)
        near = (np.abs(im[..., :3] - bg).max(2) < 40).astype(np.uint8)
        _, lab = cv2.connectedComponents(near, connectivity=4)
        im[np.isin(lab, np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) & (near == 1), 3] = 0
    g = np.zeros((N, N, 4), np.uint8)
    for y in range(N):
        for x in range(N):
            c = im[int((y + 0.3) * s):int((y + 0.7) * s) + 1, int((x + 0.3) * s):int((x + 0.7) * s) + 1].reshape(-1, 4)
            if np.median(c[:, 3]) > 127:
                g[y, x, :3], g[y, x, 3] = np.median(c[c[:, 3] > 127][:, :3], axis=0), 255
    n, lab, st, _ = cv2.connectedComponentsWithStats((g[..., 3] > 0).astype(np.uint8), connectivity=8)
    big = 1 + st[1:, 4].argmax()
    for i in range(1, n):  # 몸에서 떨어진 작은 조각(마크 찌꺼기 등) 제거
        if i != big and st[i, 4] < 12:
            g[lab == i] = 0
    x, y, w, h = st[big][:4]
    foot = np.where(lab[y + h - max(2, h // 14):y + h] == big)[1]
    print(f"{f.stem}: x: {(foot.min() + foot.max() + 1) / 2 / N:.3f}, y: {(y + h) / N:.3f}, h: {h / N:.3f} | {N}칸, 투명 {(im[..., 3] == 0).mean():.0%}, 조각 {[int(v) for v in st[1:, 4]]}, 색 {len(np.unique(g[g[..., 3] > 0], axis=0))}")
    Image.fromarray(g, "RGBA").resize((N * UP, N * UP), Image.NEAREST).save(out / f"{f.stem}.webp", lossless=True)
