#!/usr/bin/env python3
"""피격 3프레임(움찔·넘어짐·쓰러짐) 그림 → 띠 그림 assets/sprites/<이름>_hit.webp
한 칸 4px. 몸의 가운데가 가로 중앙, 바닥에서 14칸 위가 발 위치(공격 그림과 같음). 원본은 수정하지 않음.
3번은 머리가 적의 반대쪽(오른쪽)을 향해야 함. 왼쪽을 향한 그림은 FLIP에 이름을 넣어 뒤집음.
사용법: python3 tools/make_hit.py <원본 폴더(<id>.png)> <출력 폴더>
"""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

UP = 4
GROW = {}                 # 1번 프레임의 키를 기본 그림과 맞춘 뒤 더 키우거나 줄일 비율
FLIP = {"warlord"}
FLIP1 = {"paladin", "gnome", "golem", "griffin", "ifrit"}  # 1번 프레임의 무기 좌우가 기본 그림과 반대이거나, 적 쪽(왼쪽)으로 젖혀진 그림
FLIP2 = {"thief", "undine"}         # 2번 프레임이 반대쪽으로 넘어지는 그림
LIE = 7                   # 누운 몸은 발 위치보다 이만큼(칸) 앞쪽까지 내려옴

src, out = Path(sys.argv[1]), Path(sys.argv[2])
for f in sorted(src.glob("*.png")):
    im = np.array(Image.open(f).convert("RGBA"))
    if f.stem == "ifrit":  # 1·3번의 갈색 뿔을 기본 그림처럼 금색으로
        r, g, b = (im[..., i].astype(np.float32) for i in range(3))
        horn = (g > r * .42) & (r < 175) & (r > 45) & (b > r * .25) & (im[..., 3] > 100)
        v = np.clip((r - 45) / 90, 0, 1)[..., None]
        gold = np.array([120, 66, 24]) * (1 - v) + np.array([246, 196, 84]) * v
        im[..., :3] = np.where(horn[..., None], gold, im[..., :3]).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats((im[..., 3] > 100).astype(np.uint8), connectivity=8)
    big = sorted(sorted(range(1, n), key=lambda i: -st[i, 4])[:3], key=lambda i: st[i, 0])
    base = np.array(Image.open(out / f"{f.stem}.webp").convert("RGBA"))[..., 3] > 127
    rows = np.where(base.any(1))[0]
    cells = (rows[-1] - rows[0] + 1) / base.shape[0] * (64 if f.stem == "golem" else 80)  # 기본 그림의 키(칸)
    z = UP * cells / st[big[0], 3] * GROW.get(f.stem, 1)
    print(f.stem, "투명 %.0f%%" % (100 * (im[..., 3] == 0).mean()), "프레임 간격", [int(st[big[i + 1], 0] - st[big[i], 0] - st[big[i], 2]) for i in (0, 1)], end=" | ")
    # 몸에서 떨어진 소품(책·수정 등)은 가장 가까운 프레임에 붙임. 아주 작은 잡티는 버림
    tall = st[big[0], 3]
    for i in range(1, n):
        if i in big or st[i, 4] < 250:
            continue
        gap = [np.hypot(max(st[b, 0] - st[i, 0] - st[i, 2], st[i, 0] - st[b, 0] - st[b, 2], 0),
                        max(st[b, 1] - st[i, 1] - st[i, 3], st[i, 1] - st[b, 1] - st[b, 3], 0)) for b in big]
        b = big[int(np.argmin(gap))]
        if min(gap) < tall * .3:
            lab[lab == i] = b
            print("소품", st[i, 4], end=" | ")
    cut = []
    for k, i in enumerate(big):
        yy, xx = np.where(lab == i)
        x, y, w, h = xx.min(), yy.min(), np.ptp(xx) + 1, np.ptp(yy) + 1
        c = im[y:y + h, x:x + w].astype(np.float32)
        c[lab[y:y + h, x:x + w] != i] = 0
        if (k == 2 and f.stem in FLIP) or (k == 1 and f.stem in FLIP2) or (k == 0 and f.stem in FLIP1):
            c = c[:, ::-1].copy()
        c[..., :3] *= c[..., 3:] / 255
        c = cv2.resize(c, (round(w * z), round(h * z)), interpolation=cv2.INTER_AREA)
        c[..., :3] /= np.maximum(c[..., 3:] / 255, 1e-3)
        m = c[..., 3] > 127
        cx = c.shape[1] / 2 if k == 2 else np.where(m)[1].mean()
        cut.append((c.clip(0, 255).round().astype(np.uint8), int(round(cx)), LIE * UP if k == 2 else 0))
    half = max(max(cx, c.shape[1] - cx) for c, cx, _ in cut) + 8
    half += -half % UP
    up = max(c.shape[0] - d for c, _, d in cut) + 8
    up += -up % UP
    strip = np.zeros((up + 14 * UP, half * 6, 4), np.uint8)
    for k, (c, cx, d) in enumerate(cut):
        X, Y = k * half * 2 + half - cx, up + d - c.shape[0]
        strip[Y:Y + c.shape[0], X:X + c.shape[1]] = c
    Image.fromarray(strip, "RGBA").save(out / f"{f.stem}_hit.webp", quality=94, method=6)
    print(f.stem, "프레임", half * 2 // UP, "×", strip.shape[0] // UP, "칸")
