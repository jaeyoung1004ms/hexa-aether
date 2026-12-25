#!/usr/bin/env python3
"""마법 도트 그림(임시본)을 코드로 생성 → assets/fx/<이름>.webp
한 장 = 64×64칸 프레임 5개(한 칸 4px): 1·2 날아가는 모습(왼쪽을 향함, 가운데 정렬), 3·4·5 명중(바닥 중앙이 32,58칸)
제미나이 그림으로 바꿀 때: python3 tools/make_fx.py <원본 폴더> (파일 이름 fire.png, moon.png, crystal.png, water.png(운디네), bubble.png(닉스))
"""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

N, UP = 64, 4
OUT = Path(__file__).resolve().parent.parent / "assets/fx"
OUT.mkdir(parents=True, exist_ok=True)
Y, X = np.mgrid[0:N, 0:N].astype(float) + 0.5
PAL = {  # 외곽선, 어두운 색 → 밝은 색
    "fire": ["#4a1010", "#b3261e", "#ee5a24", "#fba524", "#ffe66d", "#fffbe0"],
    "moon": ["#2b1650", "#6b3fa0", "#b5651d", "#e8a62c", "#ffd84f", "#fff6c4"],
    "crystal": ["#12305e", "#1f5fb0", "#3b93e0", "#6fc3f7", "#b5e6ff", "#ffffff"],
    "water": ["#12305e", "#1d63b8", "#2f8fe0", "#5cc0f5", "#a5e6fb", "#f4fdff"],
}
rgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def noise(seed, s):
    r = np.random.RandomState(seed).rand(int(N / s) + 3, int(N / s) + 3).astype(np.float32)
    return cv2.resize(r, (N, N), interpolation=cv2.INTER_CUBIC)


def paint(level, pal, outline=True):  # level: 0=빈칸, 1~5=밝기
    im = np.zeros((N, N, 4), np.uint8)
    lv = np.clip(np.floor(level), 0, 5).astype(int)
    for k in range(1, 6):
        im[lv == k] = rgb(PAL[pal][k]) + [255]
    if outline:
        m = (lv > 0).astype(np.uint8)
        im[(cv2.dilate(m, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)) > 0) & (m == 0)] = rgb(PAL[pal][0]) + [255]
    return im


def poly(pts):
    m = np.zeros((N, N), np.uint8)
    cv2.fillPoly(m, [np.round(np.array(pts) * 16).astype(np.int32)], 1, shift=4)
    return m > 0


def fire():
    out = []
    for k in (0, 1):  # 불덩이 + 꼬리
        n = noise(3 + k, 5)
        cx, cy = 23, 32
        d = np.hypot((X - cx) * np.where(X > cx, 0.42, 1.0), (Y - cy) * (1 + np.maximum(0, X - cx) * 0.012))
        f = 1 - d / (12.5 + (n - 0.5) * np.where(X > cx, 11, 2))
        out.append(paint(np.where(f > 0, 1 + f * 6.2, 0), "fire"))
    for k, (r, hole) in enumerate(((17, 0), (25, 0), (27, 15))):
        n, n2 = noise(20 + k, 6), noise(40 + k, 9)
        cy = 40 - k * 3
        a = np.arctan2(Y - cy, X - 32)
        rr = r * (0.8 + 0.22 * np.cos(a * (7 + k) + k) + (n - 0.5) * 0.5) * np.where(Y < cy, 1.08, 0.72)
        d = np.hypot(X - 32, Y - cy)
        f = 1 - d / rr
        lv = np.where(f > 0, 1 + f * (7.5 if k == 0 else 6 if k == 1 else 3.2), 0)
        if hole:
            lv[(d < hole * (0.6 + n2)) | (n2 < 0.36)] = 0
        out.append(paint(lv, "fire"))
    return out


def crescent(cx, cy, r, open_):  # open_: 뚫린 쪽 방향(라디안)
    d = np.hypot(X - cx, Y - cy)
    d2 = np.hypot(X - cx - np.cos(open_) * r * 0.52, Y - cy - np.sin(open_) * r * 0.52)
    m = (d < r) & (d2 > r * 0.78)
    sh = 2.2 + (r - d) / r * 3.4 + ((X - cx) * -0.6 - (Y - cy)) / r * 1.3
    return np.where(m, np.clip(sh, 2, 5.4), 0)


def star(lv, x, y, r, v=5):
    for d in range(-r, r + 1):
        for xx, yy in ((x + d, y), (x, y + d)):
            if 0 <= xx < N and 0 <= yy < N:
                lv[yy, xx] = max(lv[yy, xx], v - abs(d) * (2.2 / max(1, r)))


def moon():
    out = []
    for k in (0, 1):
        lv = crescent(27, 32, 14, 0.0 if k == 0 else 0.45)
        for x, y, r in ((47, 27, 2), (54, 36, 1), (44, 41, 1)) if k == 0 else ((45, 24, 1), (50, 38, 2), (57, 30, 1)):
            star(lv, x, y, r)
        out.append(paint(lv, "moon"))
    for k in range(3):
        lv = np.zeros((N, N))
        w = (4, 11, 6)[k]
        beam = (np.abs(X - 32) < w) & (Y < 57) & (Y > 16)
        edge = np.abs(X - 32) / w
        lv[beam] = np.where(edge < 0.35, 5, np.where(edge < 0.72, 4, 1))[beam]
        if k == 2:
            lv[(noise(7, 4) < 0.52)] = 0
        e = ((X - 32) / (w + 9)) ** 2 + ((Y - 56) / 5.0) ** 2
        lv[(e < 1) & (e > 0.55)] = 4
        lv[e < 0.3] = 5
        c = crescent(32, 15, (9, 14, 13)[k], -0.5)
        lv = np.where(c > 0, c, lv)
        for x, y, r in ((12, 34, 2), (52, 28, 2), (16, 47, 1), (49, 45, 1), (10, 18, 1), (55, 13, 1))[: 2 + k * 2]:
            star(lv, x, y - k * 2, r)
        out.append(paint(lv, "moon"))
    return out


def shard(lv, x, y, a, L, w):  # (x, y)에서 a방향으로 뻗은 결정
    c, s = np.cos(a), np.sin(a)
    q = lambda u, v: (x + c * u - s * v, y + s * u + c * v)
    lv[poly([q(0, -w * 0.6), q(L * 0.72, -w), q(L, 0), q(L * 0.72, 0), q(0, 0)])] = 4
    lv[poly([q(0, w * 0.6), q(L * 0.72, w), q(L, 0), q(L * 0.72, 0), q(0, 0)])] = 2
    lv[poly([q(L * 0.1, -w * 0.35), q(L * 0.66, -w * 0.62), q(L * 0.7, -w * 0.2), q(L * 0.1, -w * 0.1)])] = 5


def crystal():
    out = []
    for k in (0, 1):
        lv = np.zeros((N, N))
        shard(lv, 45, 32, np.pi, 30, 6.5)
        for x, y in ((52, 28 + k * 3), (56, 35 - k * 2), (50, 38)):
            star(lv, x, y, 1)
        out.append(paint(lv, "crystal"))
    for k in range(3):
        lv = np.zeros((N, N))
        g = (0.5, 1.0, 1.0)[k]
        for x, a, L, w in ((20, -2.15, 24, 4), (44, -1.0, 24, 4), (25, -1.83, 34, 5), (39, -1.3, 34, 5), (32, -1.57, 46, 7)):
            shard(lv, x, 57, a, L * g, w * (0.8 + 0.2 * g))
        if k == 2:
            lv[noise(11, 5) < 0.5] = 0
            lv[Y > 52] = 0
        for x, y, r in ((9, 40, 1), (54, 36, 2), (13, 22, 2), (50, 17, 1), (32, 6, 1), (6, 30, 1))[: k * 3]:
            star(lv, x, y, r)
        out.append(paint(lv, "crystal"))
    return out


def water():
    out = []
    for k in (0, 1):
        n = noise(5 + k, 6)
        cx = 25
        d = np.hypot((X - cx) * np.where(X > cx, 0.6, 1), Y - 32)
        f = 1 - d / (12 + (n - 0.5) * np.where(X > cx, 9, 1.5))
        lv = np.where(f > 0, 1.2 + f * 2.6 + (-(X - cx) - (Y - 32)) * 0.07, 0)
        lv[(np.hypot(X - 20, Y - 26) < 3)] = 5
        for x, y, r in ((50, 25 + 4 * k, 2.6), (56, 37 - 3 * k, 1.8), (47, 42, 1.6)):
            lv[np.hypot(X - x, Y - y) < r] = 4
        out.append(paint(np.where(lv > 0, np.clip(lv, 1, 5.5), 0), "water"))
    for k in range(3):
        lv = np.zeros((N, N))
        h, w = (16, 34, 26)[k], (12, 20, 26)[k]
        e = ((X - 32) / (w + 3)) ** 2 + ((Y - 56) / 5.5) ** 2
        lv[e < 1] = 2
        lv[(e < 0.75) & (e > 0.4)] = 4
        for i in range(7):  # 왕관 모양 물기둥
            u = (i - 3) / 3
            top = 56 - h * (1 - 0.35 * abs(u)) * (0.8 + 0.2 * (i % 2))
            for t in np.linspace(0, 1, 60):
                x, y = 32 + u * w * (0.55 + 0.45 * t), 56 - (56 - top) * np.sin(t * 1.57)
                if k == 2 and t < 0.55:
                    continue
                m = np.hypot(X - x, Y - y) < 3.1 * (1 - t * 0.45)
                lv[m] = np.where((X - x)[m] < -0.4, 4, 3)
            m = np.hypot(X - (32 + u * w * 1.02), Y - top + 1) < 2.2
            lv[m] = 5
        out.append(paint(lv, "water"))
    return out


def from_art(f):  # 가로로 놓인 그림 5개 → 같은 규격
    im = np.array(Image.open(f).convert("RGBA"))
    c = im[..., :3].astype(int)  # 제미나이의 반투명 회색 ✦ 표시 지우기
    im[(im[..., 3] < 215) & (np.ptp(c, axis=2) < 40)] = 0
    if f.stem == "moon":  # 빛기둥이 길어 명중 그림이 작아지므로 기둥 가운데를 잘라 짧게(3번 84px, 4번 210px. 그림을 바꾸면 이 값도 확인)
        for x0, x1, y0, cut in ((540, 790, 440, 84), (790, 1085, 250, 210)):
            im[cut:y0 + cut, x0:x1] = im[:y0, x0:x1].copy()
            im[:cut, x0:x1] = 0
    xs = np.where((im[..., 3] > 100).any(0))[0]
    gaps = np.sort(np.argsort(-np.diff(xs), kind="stable")[:4])  # 가장 넓은 빈틈 4곳에서 나눔
    print(f.stem, "프레임 간격", np.diff(xs)[gaps])
    cuts = np.split(xs, gaps + 1)
    parts = []
    for s in cuts:
        c = im[:, s[0]:s[-1] + 1]
        ys = np.where((c[..., 3] > 100).any(1))[0]
        parts.append(c[ys[0]:ys[-1] + 1])
    out = []
    for grp, size in ((parts[:2], 40), (parts[2:], 60)):  # 같은 묶음은 같은 배율
        z = size * UP / max(max(p.shape[:2]) for p in grp)
        for p in grp:
            q = p.astype(np.float32)
            q[..., :3] *= q[..., 3:] / 255
            q = cv2.resize(q, (max(1, round(p.shape[1] * z)), max(1, round(p.shape[0] * z))), interpolation=cv2.INTER_AREA)
            q[..., :3] /= np.maximum(q[..., 3:] / 255, 1e-3)
            c = np.zeros((N * UP, N * UP, 4), np.uint8)
            h, w = q.shape[:2]
            x, y = (N * UP - w) // 2, (N * UP - h) // 2 if size == 40 else 58 * UP - h
            c[max(0, y):max(0, y) + h, x:x + w] = q.clip(0, 255).round()
            out.append(c)
    return out


if len(sys.argv) > 1:
    jobs = {f.stem: from_art(f) for f in Path(sys.argv[1]).glob("*.png")}
else:
    jobs = {k: [np.kron(g, np.ones((UP, UP, 1), np.uint8)) for g in fn()] for k, fn in dict(fire=fire, moon=moon, crystal=crystal, water=water).items()}
for k, fr in jobs.items():
    Image.fromarray(np.hstack(fr), "RGBA").save(OUT / f"{k}.webp", lossless=True)
