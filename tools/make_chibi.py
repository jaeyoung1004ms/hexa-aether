#!/usr/bin/env python3
"""치비(2등신) 레트로 도트 스프라이트 생성. 사용법: python3 tools/make_chibi.py <출력 폴더> [이름 ...]

규격: 48×48칸, 머리:몸 = 1:1, 눈 2×2칸 + 그 위 하이라이트 1칸, 볼 홍조, 광원 좌상단, 4단계 색.
외곽선은 검정 대신 캐릭터별 유색(INK). 모두 왼쪽을 바라봄.
"""
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

N, SS, UP = 48, 16, 6
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
ramp = lambda s: np.array([hexc(h) for h in s.split()], np.float32)
WARM, NAVY, WINE, TEAL = map(hexc, ("4a2a1c", "2a2a52", "5a1a26", "1f4468"))  # 유색 외곽선
R = {  # 그림자 → 밝음 (4단계)
    "skin": ramp("d98e6a f0b48c fbd2ae ffe6cd"), "tan": ramp("b9714c dc9a6c f2ba8c ffd9b2"),
    "brown": ramp("6B4226 8B5A2B ab7440 cf9a5e"), "leather": ramp("5a3724 7a4e2f 9a6a42 bd8d5e"),
    "moss": ramp("36603f 4A7C59 6B9E78 93bf8f"), "leaf": ramp("4d8a3a 6fae48 93cc5e bfe584"),
    "white": ramp("b9b6c6 dcdae2 f3f2f4 ffffff"), "stone": ramp("6a6c7c 8d90a0 b3b6c2 dcdfe6"),
    "amber": ramp("d07a18 f4a424 ffc94a fff0a8"), "aquaskin": ramp("86c4e4 aee0f2 d0f2fa effcff"),
    "aqua": ramp("2f86c4 48aee0 74d2f0 b4effb"), "wing": ramp("7cc6ea a4e2f6 ccf4fd f2feff"),
    "red": ramp("b02c26 d8432e f0663c ff9460"), "redwing": ramp("7a2030 9c2c34 bf4038 dc5f48"),
    "horn": ramp("6a4a44 94705e c09a7a e6caa0"), "fire": ramp("f0641e ff9a2a ffd04a fff6bc"),
    "hair": ramp("2c74b4 3f9ad2 68c0ea a6e4fa"), "robe": ramp("3c3680 5048a4 6c66c4 948fe0"),
    "gold": ramp("b87a24 e0a63a f8cc62 fff0ae"), "crystal": ramp("48a8e8 7cd4fa b8f0ff ffffff"),
}
YY, XX = np.mgrid[0:N, 0:N].astype(np.float32)


def spline(pts, closed=True, k=12):
    p, out = np.array(pts, float), []
    n = len(p)
    g = (lambda j: p[j % n]) if closed else (lambda j: p[min(max(j, 0), n - 1)])
    for i in range(n if closed else n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        out += [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.linspace(0, 1, k, endpoint=False)]
    return np.array(out if closed else out + [p[-1]])


def ell(cx, cy, rx, ry, rot=0):
    t, a = np.linspace(0, 2 * math.pi, 48, endpoint=False), math.radians(rot)
    x, y = rx * np.cos(t), ry * np.sin(t)
    return np.stack([cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)], 1)


def limb(a, b, wa, wb):
    a, b = np.array(a, float), np.array(b, float)
    ang = math.atan2(*(b - a)[::-1])
    arc = lambda c, w, s: [c + w * np.array([math.cos(ang + s + t), math.sin(ang + s + t)]) for t in np.linspace(-math.pi / 2, math.pi / 2, 9)]
    return np.array(arc(b, wb, 0) + arc(a, wa, math.pi))


class Chibi:
    def __init__(self, ink):
        self.ink, self.rgb, self.a = ink, np.zeros((N, N, 3), np.float32), np.zeros((N, N), bool)
        self.glow = np.zeros((N, N, 4), np.float32)
        self.m = [np.eye(3)]

    def push(self, x=0, y=0, rot=0, dx=0, dy=0):
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        self.m.append(self.m[-1] @ np.array([[c, -s, x + dx - c * x + s * y], [s, c, y + dy - s * x - c * y], [0, 0, 1]]))

    def pop(self):
        self.m.pop()

    def tf(self, p):
        return np.array(p, float) @ self.m[-1][:2, :2].T + self.m[-1][:2, 2]

    def cover(self, draw, th):
        im = np.zeros((N * SS, N * SS), np.uint8)
        draw(im)
        return cv2.resize(im, (N, N), interpolation=cv2.INTER_AREA) > th

    def part(self, poly, col, r=5, bias=0.0, line=True, clip=None):
        """면 하나: 둥글게 부풀린 명암 4단계 + 다른 부위와 겹치는 가장자리에 유색 선"""
        M = self.cover(lambda im: cv2.fillPoly(im, [np.round(self.tf(poly) * SS).astype(np.int32)], 255), 120)
        if clip is not None:
            M &= clip
        d = np.minimum(cv2.distanceTransform(np.pad(M, 1).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1], r)
        h = cv2.GaussianBlur(np.sqrt(np.maximum(0, r * r - (r - d) ** 2)), (0, 0), 0.9)
        gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, scale=1 / 8), cv2.Sobel(h, cv2.CV_32F, 0, 1, scale=1 / 8)
        nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
        v = gx * nz * 0.42 + gy * nz * 0.52 + nz * 0.60 + bias
        if line:
            ring = cv2.dilate(M.astype(np.uint8), np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)).astype(bool) & ~M & self.a
            self.rgb[ring] = self.ink * 0.62 + R[col][0] * 0.38
        self.rgb[M] = R[col][np.digitize(v, (0.30, 0.52, 0.86))][M]
        self.a |= M
        return M

    def px(self, x, y, col, w=1, h=1):
        """칸 하나하나 직접 찍기(얼굴처럼 정확해야 하는 곳)"""
        x, y = np.round(self.tf([(x, y)])[0]).astype(int)
        self.rgb[y:y + h, x:x + w] = hexc(col) if isinstance(col, str) else col
        self.a[y:y + h, x:x + w] = True

    def line(self, pts, col, w=1.0, clip=None):
        M = self.cover(lambda im: cv2.polylines(im, [np.round(self.tf(spline(pts, False)) * SS).astype(np.int32)], False, 255, int(w * SS)), 110)
        if clip is not None:
            M &= clip
        self.rgb[M] = hexc(col) if isinstance(col, str) else col
        self.a |= M

    def eyes(self, x1, x2, y, col, shine="ffffff"):
        for x in (x1, x2):
            self.px(x, y - 1, col, 2, 3)
            self.px(x, y - 1, shine)

    def blush(self, x1, x2, y, col="ff9d94"):
        self.px(x1, y, col, 2, 1)
        self.px(x2, y, col, 2, 1)

    def light(self, x, y, r, col, a=0.5):
        x, y = self.tf([(x, y)])[0]
        k = np.clip(1 - np.hypot(XX + 0.5 - x, YY + 0.5 - y) / r, 0, 1) * a
        k = np.floor(k * 5) / 5  # 계단식 빛
        up = k > self.glow[..., 3]
        self.glow[up, :3], self.glow[up, 3] = hexc(col), k[up]

    def image(self):
        ring = cv2.dilate(self.a.astype(np.uint8), np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)).astype(bool) & ~self.a
        rgb, a = self.glow[..., :3].copy(), self.glow[..., 3] * 255
        rgb[self.a], a[self.a] = self.rgb[self.a], 255
        rgb[ring], a[ring] = self.ink, 255
        return Image.fromarray(np.dstack([rgb, a]).round().astype(np.uint8), "RGBA").resize((N * UP, N * UP), Image.NEAREST)


# ------------------------------------------------------------------ 캐릭터
def gnome(pose="idle"):
    c = Chibi(WARM)
    P = {"idle": (0, 0, 0, -13), "move": (-2, 2, -4, -8), "attack": (-2, 2, -9, -66)}[pose]
    c.push(dx=3)
    c.part(limb((32, 34), (35, 37), 3, 2.6), "moss", 3)          # 뒤팔
    c.part(ell(36, 38.5, 2.6, 2.5), "leather", 3, 0.1)
    c.part(ell(30.5 + P[1], 43.6, 4.6, 2.9), "brown", 3)         # 신발
    c.part(ell(19.5 + P[0], 43.6, 4.8, 2.9), "brown", 3, 0.05)
    c.push(24, 42, P[2])
    T = c.part(spline([(16, 33), (14.5, 39), (17, 43), (24, 44), (32, 43), (34.5, 39), (33, 32), (24, 29)]), "moss", 7)
    c.part([(13, 38.4), (36, 38.4), (36, 41), (13, 41)], "leather", 2, 0.05, clip=T)
    c.part(ell(35, 24.5, 2, 2.6), "skin", 3)                      # 귀
    c.part(ell(24, 23.4, 11.4, 7.8), "skin", 9, 0.18)               # 얼굴
    c.part(spline([(12.6, 25.5), (12.8, 31), (16, 35.5), (21, 39), (24, 40.5), (28, 37.5), (32.5, 33), (35, 26), (30, 27.5), (21, 28)]), "white", 7, 0.10)
    for a in ([(18, 31), (20, 35)], [(24, 32), (24, 37)], [(29.5, 31), (28, 35)]):
        c.line(a, R["white"][0], 1)
    c.part(ell(16.6, 27.2, 4.4, 1.9, -8), "white", 3, 0.2)       # 콧수염
    c.part(ell(25.4, 27.2, 4.6, 1.9, 8), "white", 3, 0.2)
    c.eyes(15, 26, 22, "4a2a1c")
    c.blush(13, 29, 25, "ff9d8a")
    c.part(ell(21, 25, 2.7, 2.3), "tan", 3, 0.12, line=False)                # 둥근 코
    c.px(20, 24, "ffeeda")
    c.push(dy=-1)
    H = c.part(spline([(12, 17), (16, 10), (22, 4.5), (29, 2), (35, 3.5), (37.5, 8), (34, 8), (32.5, 11), (36, 17), (24, 15.6)]), "brown", 8, 0.03)
    c.line([(30, 5), (28.6, 8), (29.5, 10)], R["brown"][0], 1, H)
    c.part(spline([(30, 3), (35, 3.4), (38, 8), (35.4, 7.6), (33, 5.4)]), "leaf", 3, 0.05, line=False)
    c.part([(12, 13.6), (36, 13.6), (36, 16), (12, 16)], "leather", 2, 0, clip=H)
    c.part(ell(23.6, 17.6, 14.2, 2.7), "brown", 3, 0.12)         # 챙
    c.part([(17.6, 15), (20, 12.2), (22.4, 15), (20, 17.8)], "amber", 2, 0.2)
    c.px(19, 14, "fff6cf")
    c.pop()
    c.part([(21.5, 38), (26.5, 38), (26.5, 41.8), (21.5, 41.8)], "amber", 2, 0.05)
    hx, hy = (9, 36) if pose != "attack" else (12, 34)          # 곡괭이
    c.push(hx, hy, P[3])
    g = 5 if pose == "attack" else 0
    c.part(limb((hx, hy + 7 + g), (hx, hy - 10 + g), 1.1, 1.1), "leather", 2, 0.2)
    c.part(spline([(hx - 6.6, hy - 6.4 + g), (hx - 4, hy - 11 + g), (hx, hy - 12.6 + g), (hx + 4, hy - 11 + g), (hx + 6.4, hy - 6.8 + g), (hx + 2.6, hy - 8.8 + g), (hx, hy - 9.2 + g), (hx - 3, hy - 8.6 + g)]), "stone", 3, 0.10)
    c.px(hx - 1, hy - 12 + g, "ffc94a", 2, 2)
    c.pop()
    c.part(limb((16.5, 33), (hx + 2, hy), 3.1, 2.6), "moss", 3, 0.08)
    c.part(ell(hx + 0.4, hy + 0.4, 2.7, 2.6), "leather", 3, 0.14)
    c.pop()
    c.pop()
    return c


def nix(pose="idle"):
    c = Chibi(TEAL)
    # 날개
    c.part(spline([(31, 27), (36, 15), (44, 11), (46.4, 14), (44, 22), (37, 29)]), "wing", 5, 0.02)
    c.part(spline([(32, 31), (40, 28), (45, 31), (43, 36), (35, 36)]), "wing", 4, -0.04)
    c.line([(34, 26), (39, 19), (44, 14)], R["aqua"][2], 1)
    c.line([(35, 32), (39, 31.5), (42.5, 32)], R["aqua"][2], 1)
    # 뒷머리
    c.part(spline([(13, 16), (12, 27), (15, 33), (19, 31), (30, 31), (34, 35), (38, 33), (36.6, 26), (36, 15), (24, 7)]), "aqua", 8, -0.12)
    # 다리
    c.part(limb((21.5, 39), (20.5, 43.4), 1.9, 1.7), "aquaskin", 3)
    c.part(limb((27, 39), (28, 42.6), 1.9, 1.7), "aquaskin", 3, -0.05)
    # 물결 드레스
    D = c.part(spline([(20, 30), (17, 36), (14.4, 40), (18, 41.4), (21, 39.8), (24.5, 42), (28, 39.8), (32, 41), (34, 39), (31, 35), (29, 30)]), "aqua", 6, 0.08)
    c.line([(17, 39), (20, 37.6), (24, 39.4), (28, 37.6), (32, 38.8)], R["aqua"][3], 1, D)
    c.part(limb((29, 32), (33, 34.6), 1.9, 1.6), "aquaskin", 2)
    # 귀, 얼굴
    c.part(spline([(34, 21), (39.5, 18), (38, 23.4), (34.5, 26)]), "aquaskin", 3, -0.05)
    c.part(ell(23.4, 20.6, 10.8, 9), "aquaskin", 9, 0.22)
    # 앞머리와 더듬이 머리
    c.part(spline([(12.4, 24), (11.4, 15), (16, 8.6), (24, 6.4), (32, 8.6), (36.4, 15), (36, 25), (33.4, 21), (32, 15.6), (28, 18), (25, 14.4), (21.6, 18), (18.6, 15), (14.6, 19)]), "aqua", 6, 0.07)
    c.line([(16, 12), (20, 9.4), (25, 9)], R["aqua"][3], 1)
    c.line([(24, 6.5), (22.4, 3), (25.4, 1.6), (28, 3)], R["aqua"][1], 1)
    c.eyes(16, 26, 22, "17396e")
    c.blush(13, 29, 25, "ff9fb4")
    c.px(21, 26, "3a7fae", 2, 1)
    # 물방울 지팡이
    c.part(limb((8, 23), (10.4, 43), 0.9, 0.9), "wing", 2, -0.1)
    c.light(7, 17, 8, "8fe6ff", 0.55)
    c.part(ell(7, 17, 4.4, 4.4), "aqua", 5, 0.12)
    c.px(5, 14, "ffffff", 2, 2)
    c.part(limb((19.4, 32), (11.6, 34), 1.9, 1.7), "aquaskin", 2, 0.08)
    for x, y in ((3, 28), (41, 6), (14, 4)):
        c.px(x, y, "dffaff"); c.px(x + 1, y + 1, "7fdcf7")
    return c


def imp(pose="idle"):
    c = Chibi(WINE)
    # 날개, 꼬리
    for s in (-1, 1):
        X = lambda x: 24 + s * x
        W = c.part(spline([(X(7), 33), (X(11), 22), (X(16), 13), (X(19.6), 9.4), (X(22.4), 17), (X(22.6), 27), (X(19.6), 24.6), (X(17.6), 29.6), (X(14.4), 27.6), (X(11), 33.6)]), "redwing", 5, 0.05 if s < 0 else -0.02)
        c.line([(X(19.4), 11), (X(17), 18), (X(17.4), 27)], R["redwing"][0], 1, W)
        c.line([(X(18), 14), (X(21), 20), (X(21.6), 24)], R["redwing"][0], 1, W)
        c.px(int(X(20)), 8, "e6caa0", 1, 2)
    c.line([(29, 41), (34, 44), (39.4, 44)], R["red"][1], 1.6)
    c.part([(45, 43.4), (39.6, 40.6), (40.6, 44), (39.6, 46.4)], "red", 2, 0.05)
    # 다리, 몸통
    c.part(ell(20, 43, 3.4, 2.7), "red", 3, 0.02)
    c.part(ell(28.4, 43, 3.4, 2.7), "red", 3, -0.05)
    c.part(ell(24, 36.4, 7.2, 6.8), "red", 7, 0.02)
    c.part(ell(23, 37.6, 4, 4.4), "fire", 9, -0.32, line=False)
    # 귀
    c.part(spline([(13.4, 21), (6.4, 17.4), (8, 23.4), (13.4, 26)]), "red", 3)
    c.part(spline([(34.4, 21), (41.4, 17.4), (40, 23.4), (34.4, 26)]), "red", 3, -0.06)
    # 머리, 뿔
    c.part(ell(24, 20.4, 11.6, 9.6), "red", 9, 0.13)
    c.part(spline([(14.4, 14), (13.6, 8), (17, 3.6), (18, 8), (20, 11.6)]), "horn", 3, 0.08)
    c.part(spline([(33.6, 14), (34.4, 8), (31, 3.6), (30, 8), (28, 11.6)]), "horn", 3, 0.02)
    c.part(spline([(20.6, 11.6), (22, 8), (24, 10), (26, 7), (27.6, 11.8), (24, 13)]), "red", 3, 0.16, line=False)
    c.eyes(16, 27, 21, "4a1020", "fff2a8")
    c.blush(13, 30, 24, "ffb08c")
    c.line([(19, 25), (22, 26.6), (26, 25)], WINE, 1)            # 장난스러운 입과 송곳니
    c.px(20, 26, "ffffff")
    # 불꽃
    for x, y in ((8, 37), (39.6, 36)):
        c.light(x, y - 2, 8, "ffb040", 0.5)
        c.part(limb((24 + (x - 24) * 0.45, 34.4), (x, y + 1.6), 2.1, 2), "red", 2, 0.05)
        c.part(spline([(x - 3.6, y), (x - 2.4, y - 4), (x - 0.4, y - 8), (x + 1.4, y - 4.6), (x + 3.4, y - 2), (x + 2.6, y + 1.4), (x - 1.6, y + 1.6)]), "fire", 3, 0.0)
        c.px(x - 1, y - 2, "fffbe0", 2, 2)
    return c


def ella(pose="idle"):
    c = Chibi(NAVY)
    c.part(spline([(14, 15), (12.4, 26), (15, 30.6), (33, 30.6), (36, 26), (34.6, 14), (24, 7)]), "hair", 8, -0.14)  # 뒷머리
    c.part(ell(20.6, 44, 3.4, 2.3), "leather", 3, 0.05)
    c.part(ell(28.4, 44, 3.4, 2.3), "leather", 3)
    c.part(limb((30, 33), (36, 35), 2.4, 3), "robe", 3, -0.05)
    B = c.part(spline([(19, 30), (15.4, 38), (13.4, 42.6), (24, 43.6), (35, 42.6), (33, 37), (30, 30), (24, 29)]), "robe", 7, 0.03)
    c.line([(12.6, 42), (24, 43), (36, 42)], R["gold"][2], 1.1, B)
    c.part([(22, 33), (26.4, 33), (27, 41), (24.2, 42.8), (21.4, 41)], "robe", 4, 0.22)
    c.line([(21.6, 33.6), (21.2, 41)], R["gold"][2], 1, B); c.line([(26.8, 33.6), (27.4, 41)], R["gold"][1], 1, B)
    c.part(ell(24, 20.6, 10.8, 9), "skin", 9, 0.24)
    c.part(spline([(12.4, 26), (11, 16), (15.6, 8.4), (24, 5.6), (32.4, 8.4), (37, 16), (36, 27), (33, 24), (32.4, 17), (28, 18.4), (25, 14.4), (21, 18.6), (18, 15.4), (15, 19), (15, 25)]), "hair", 6, 0.06)
    c.line([(16, 11.6), (20, 9), (25, 8.4)], R["hair"][3], 1)
    c.line([(24, 5.8), (22.4, 3.4), (20, 3.6)], R["hair"][1], 1)
    c.eyes(17, 27, 22, "20407c")
    c.blush(14, 30, 25, "ff9d94")
    c.px(22, 26, "c4685c", 2, 1)
    c.part(spline([(16, 29.6), (24, 28.6), (32.4, 29.6), (31.4, 33.6), (24, 35), (17, 33.6)]), "robe", 4, 0.14)      # 망토 깃
    c.line([(17, 33), (24, 34.4), (31.6, 33)], R["gold"][2], 1)
    c.part(ell(24, 32, 1.9, 1.9), "gold", 2, 0.12)
    c.part(limb((10, 15), (11, 44), 1, 1), "gold", 2, -0.12)                                                       # 수정 지팡이
    c.light(9.8, 9, 9, "8fe0ff", 0.6)
    c.part(spline([(5.6, 14), (6.4, 17.4), (10, 19), (13.6, 17.4), (14.4, 14), (10, 16)]), "gold", 2, 0.1)
    c.part([(9.8, 2.4), (13.4, 9), (9.8, 16), (6.2, 9)], "crystal", 4, 0.05)
    c.line([(9.8, 4), (9, 9), (9.8, 14)], "ffffff", 1)
    c.part(limb((18.6, 33), (13, 35), 2.4, 3), "robe", 3, 0.10)
    c.line([(13, 32.4), (12.6, 37.4)], R["gold"][2], 1)
    c.part(ell(11, 35, 2, 2), "skin", 2, 0.1)
    c.light(40, 30, 7, "8fe0ff", 0.5)                                                                              # 떠 있는 수정
    c.part([(40, 25), (42.4, 29.6), (40, 34.4), (37.6, 29.6)], "crystal", 3, 0.05)
    c.part(ell(36.6, 36.4, 1.9, 1.8), "skin", 2, 0.06)
    return c


CHARS = {"gnome": gnome, "nyx": nix, "imp": imp, "ella": ella}
if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[2:] or CHARS:
        for pose in ("idle", "move", "attack") if name == "gnome" else ("idle",):
            CHARS[name](pose).image().save(out / f"{name}{'' if pose == 'idle' else '_' + pose}.webp", lossless=True)
