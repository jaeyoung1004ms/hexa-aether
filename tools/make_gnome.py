#!/usr/bin/env python3
"""노움 도트 스프라이트 생성 (기본/이동/공격). 사용법: python3 tools/make_gnome.py [출력 폴더=assets/sprites]

170×170칸에 부위별로 그린 뒤 다른 정령과 같은 256px WebP로 저장.
규칙: 왼쪽 바라봄, 광원 좌상단, 부위마다 어두운 안쪽 선, 바깥은 거의 검은 외곽선.
"""
import math
import sys
from pathlib import Path

import cv2
import numpy as np

N, SS = 170, 8
C = lambda *hx: np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in hx], np.float32)
RAMP = {  # 어두운 색 → 밝은 색
    "hat": C("3a2113", "553019", "6B4226", "8B5A2B", "a87038", "c98f52"),
    "tunic": C("22381f", "34542f", "406a41", "4A7C59", "6B9E78", "93bf8c"),
    "leather": C("2b1810", "44281a", "5e3a22", "7a4e2c", "9a6a3e", "b98a58"),
    "skin": C("7a3f28", "a35c3c", "c87f56", "e0a077", "f0bd95", "fbd9b8"),
    "beard": C("7d7a80", "a3a1a6", "c4c3c6", "dcdcdc", "eeeeec", "ffffff"),
    "stone": C("35343a", "4e4d55", "6b6a72", "8c8b91", "adacae", "d3d2d0"),
    "amber": C("8a4208", "c46a0c", "f0980f", "ffc233", "ffe07a", "fff6cf"),
    "moss": C("2c4a26", "3f6a30", "55883a", "74a748", "93c25c", "b4da7c"),
}
INK = np.array([26, 17, 16], np.float32)
rng = np.random.default_rng(7)
NOISE = cv2.resize(rng.random((57, 57)).astype(np.float32), (N, N), interpolation=cv2.INTER_CUBIC) - 0.5
YY, XX = np.mgrid[0:N, 0:N].astype(np.float32)


def spline(pts, closed=True, k=14):
    p = np.array(pts, float)
    n, out = len(p), []
    for i in range(n if closed else n - 1):
        g = (lambda j: p[j % n]) if closed else (lambda j: p[min(max(j, 0), n - 1)])
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for t in np.linspace(0, 1, k, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(p[-1])
    return np.array(out)


class Canvas:
    def __init__(self):
        self.rgb, self.a, self.m = np.zeros((N, N, 3), np.float32), np.zeros((N, N), bool), [np.eye(3)]

    # 자세 변환(회전/이동)
    def push(self, x=0, y=0, rot=0, dx=0, dy=0):
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        self.m.append(self.m[-1] @ np.array([[c, -s, x + dx - c * x + s * y], [s, c, y + dy - s * x - c * y], [0, 0, 1]]))

    def pop(self):
        self.m.pop()

    def tf(self, pts):
        p = np.array(pts, float)
        return p @ self.m[-1][:2, :2].T + self.m[-1][:2, 2]

    def mask(self, poly):
        im = np.zeros((N * SS, N * SS), np.uint8)
        cv2.fillPoly(im, [np.round(self.tf(poly) * SS).astype(np.int32)], 255)
        return cv2.resize(im, (N, N), interpolation=cv2.INTER_AREA) > 127

    def part(self, poly, ramp, r=9, bias=0.0, tex=0.12, line=True, extra=None, clip=None):
        M = self.mask(poly)
        if clip is not None:
            M &= clip
        if not M.any():
            return M
        d = np.minimum(cv2.distanceTransform(np.pad(M, 1).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1], r)
        h = cv2.GaussianBlur(np.sqrt(np.maximum(0, r * r - (r - d) ** 2)), (0, 0), 1.1)
        gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, scale=1 / 8), cv2.Sobel(h, cv2.CV_32F, 0, 1, scale=1 / 8)
        nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
        v = (gx * nz) * 0.50 + (gy * nz) * 0.62 + nz * 0.60  # 빛이 왼쪽 위에서 옴
        v = v * 0.86 + 0.02 + bias + NOISE * tex
        if extra is not None:
            v = v + extra
        cols = RAMP[ramp]
        idx = np.clip((v * len(cols)).astype(int), 0, len(cols) - 1)
        self.rgb[M] = cols[idx][M]
        if line:  # 부위 경계의 어두운 안쪽 선
            edge = M & ~cv2.erode(M.astype(np.uint8), np.ones((3, 3), np.uint8), borderValue=0).astype(bool)
            self.rgb[edge] = cols[0] * 0.55 + INK * 0.45
        self.a |= M
        return M

    def stroke(self, pts, color, w=1.0, clip=None):
        im = np.zeros((N * SS, N * SS), np.uint8)
        cv2.polylines(im, [np.round(self.tf(spline(pts, False)) * SS).astype(np.int32)], False, 255, max(1, int(w * SS)))
        M = cv2.resize(im, (N, N), interpolation=cv2.INTER_AREA) > 100
        M &= self.a if clip is None else clip
        self.rgb[M] = color

    def dot(self, x, y, color, r=1):
        x, y = self.tf([(x, y)])[0]
        M = (XX - x) ** 2 + (YY - y) ** 2 <= r * r
        self.rgb[M], self.a = color, self.a | M

    def finish(self):
        out = self.a.copy()
        ring = cv2.dilate(out.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))).astype(bool) & ~out
        self.rgb[ring] = INK
        im = np.dstack([self.rgb, np.where(out | ring, 255, 0)]).astype(np.uint8)
        return im


def ell(cx, cy, rx, ry, rot=0, n=40):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    x, y = rx * np.cos(t), ry * np.sin(t)
    return np.stack([cx + x * c - y * s, cy + x * s + y * c], 1)


def limb(a, b, wa, wb):
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / (np.linalg.norm(b - a) or 1)
    n, ang = np.array([-d[1], d[0]]), math.atan2(d[1], d[0])
    arc = lambda c, w, s: [c + w * np.array([math.cos(ang + s + t), math.sin(ang + s + t)]) for t in np.linspace(-math.pi / 2, math.pi / 2, 9)]
    return np.array(arc(b, wb, 0) + arc(a, wa, math.pi))


def pickaxe(c, hand, rot, grip=0):
    """손 위치를 축으로 회전하는 광석 곡괭이. rot=0이면 곧게 섬"""
    x, y = hand
    c.push(x, y, rot)
    y += grip  # 자루를 잡은 위치
    c.part(limb((x, y + 25), (x, y - 40), 2.9, 2.6), "leather", 3, 0.10, 0.25)
    for k in (-30, -12, 14):
        c.stroke([(x - 1, y + k), (x - 0.6, y + k + 7)], RAMP["leather"][1], 0.8)
    head = spline([(x - 29, y - 27), (x - 20, y - 39), (x - 7, y - 47), (x + 6, y - 47), (x + 18, y - 40), (x + 26, y - 29), (x + 14, y - 35), (x + 4, y - 37), (x - 6, y - 37), (x - 17, y - 34)])
    H = c.part(head, "stone", 5, 0.06, 0.30)
    c.stroke([(x - 22, y - 36), (x - 9, y - 44), (x + 5, y - 45)], RAMP["stone"][5], 0.9, H)
    c.part(ell(x, y - 42, 5.6, 6.4), "stone", 4, 0.02, 0.2)
    c.part([(x - 3.6, y - 42), (x, y - 47), (x + 3.6, y - 42), (x, y - 37)], "amber", 4, 0.28, 0)
    c.dot(x - 1, y - 44, RAMP["amber"][5], 0.8)
    c.pop()


def fist(c, x, y, r=7.2):
    c.part(ell(x, y, r, r * 0.92), "leather", 6, 0.12, 0.12)
    for k in (-2.6, 0.2, 3.0):
        c.stroke([(x - r + 1.4, y + k), (x - r + 5, y + k + 0.4)], RAMP["leather"][0], 0.8)


def boot(c, x, y, rot=0):
    c.push(x, y, rot)
    c.part(limb((x + 2, y - 20), (x + 2, y - 7), 9.5, 8.5), "leather", 7, -0.06)
    b = spline([(x - 17, y - 1), (x - 15, y - 9), (x - 6, y - 13), (x + 9, y - 13), (x + 12, y - 4), (x + 11, y + 2), (x - 14, y + 2)])
    B = c.part(b, "leather", 7, 0.06)
    c.stroke([(x - 15, y + 0.6), (x + 10, y + 0.6)], RAMP["leather"][0], 1.6, B)
    c.part(spline([(x - 9, y - 11), (x + 1, y - 14), (x + 12, y - 12), (x + 13, y - 18), (x + 1, y - 20), (x - 9, y - 17)]), "leather", 4, 0.20)
    c.pop()


def gnome(pose):
    P = dict(
        idle=dict(lean=0, bob=0, lf=(66, 152, 0), rf=(101, 152, 0), hand=(42, 111), pick=-10, sh=(60, 101), off=(119, 122), offsh=(106, 102), hat=0),
        move=dict(lean=-5, bob=-2, lf=(56, 151, 8), rf=(112, 148, -20), hand=(41, 109), pick=0, sh=(59, 100), off=(124, 112), offsh=(106, 100), hat=5),
        attack=dict(lean=-11, bob=1, lf=(54, 152, 0), rf=(111, 152, 0), hand=(49, 113), pick=-58, grip=9, dx=9, sh=(58, 101), off=(122, 116), offsh=(106, 102), hat=9),
    )[pose]
    c = Canvas()
    c.push(dx=P.get("dx", 0))
    # 뒤쪽 팔
    c.push(84, 140, P["lean"], 0, P["bob"])
    c.part(limb(P["offsh"], P["off"], 8.5, 7), "tunic", 7, -0.12)
    c.part(limb(np.array(P["off"]) * 0.75 + np.array(P["offsh"]) * 0.25, P["off"], 7.6, 7.2), "leather", 5, 0)
    fist(c, *P["off"])
    c.pop()
    # 다리와 신발
    boot(c, *P["rf"])
    boot(c, *P["lf"])
    c.push(84, 140, P["lean"], 0, P["bob"])
    # 몸통
    body = spline([(61, 97), (56, 112), (54, 127), (58, 140), (72, 145), (96, 145), (110, 140), (113, 126), (110, 110), (104, 96), (84, 91)])
    T = c.part(body, "tunic", 15, 0.02, 0.18)
    for a in ([(100, 112), (103, 122), (101, 133)], [(66, 131), (68, 138), (66, 143)], [(92, 134), (93, 140), (91, 144)], [(104, 134), (104, 139), (101, 143)]):
        c.stroke(a, RAMP["tunic"][1], 1.0, T)
    belt = spline([(53, 122), (68, 127), (86, 129), (103, 126), (113, 121), (113, 129), (103, 134), (86, 137), (68, 135), (54, 131)])
    c.part(belt, "leather", 5, 0.04, 0.15, clip=T)
    # 옆주머니와 이끼
    c.part(spline([(99, 127), (110, 125), (113, 134), (108, 141), (99, 139)]), "leather", 5, 0.12)
    c.stroke([(100, 131), (106, 132), (112, 130)], RAMP["leather"][0], 0.9)
    # 귀
    c.part(ell(104, 84, 6, 8, 20), "skin", 5, -0.06)
    c.stroke([(103, 80), (105, 84), (103, 88)], RAMP["skin"][0], 0.9)
    # 얼굴
    c.part(spline([(58, 74), (56, 86), (62, 96), (80, 100), (97, 95), (102, 84), (100, 73), (80, 68)]), "skin", 13, 0.05, 0.06)
    # 수염: 결을 따라 밝기를 바꿈
    beard = spline([(54, 87), (52, 99), (55, 110), (60, 120), (67, 128), (72, 137), (78, 130), (86, 127), (94, 120), (100, 110), (104, 98), (103, 87), (94, 93), (82, 96), (70, 95), (60, 92)])
    strands = 0.10 * np.sin((XX - 78) * (1.05 - (YY - 88) * 0.004) + np.sin(YY * 0.16) * 1.6)
    B = c.part(beard, "beard", 11, 0.12, 0.06, extra=strands.astype(np.float32))
    for a in ([(62, 100), (64, 110), (70, 121)], [(72, 104), (73, 116), (74, 130)], [(82, 104), (82, 115), (78, 126)], [(92, 101), (91, 111), (86, 121)], [(99, 96), (98, 105), (94, 113)]):
        c.stroke(a, RAMP["beard"][1], 1.0, B)
    # 콧수염
    c.part(spline([(73, 93), (64, 91), (54, 95), (49, 102), (58, 103), (68, 101), (75, 98)]), "beard", 6, 0.16, 0.05)
    c.part(spline([(74, 93), (84, 90), (95, 94), (101, 101), (91, 103), (81, 101), (74, 98)]), "beard", 6, 0.12, 0.05)
    if pose == "attack":  # 기합 넣는 입
        c.part(ell(75, 103, 5.2, 3.6), "skin", 3, -0.5, 0)
    # 눈
    for x, w in ((65, 3.0), (86, 3.4)):
        c.part(ell(x, 83, w, 2.9 if pose != "attack" else 2.3), "beard", 9, 0.5, 0, line=False)
        c.dot(x - 0.6, 83.2, INK, 1.7)
        c.dot(x - 1.2, 82.2, RAMP["beard"][5], 0.6)
    # 볼과 큰 코
    c.part(ell(94, 89, 4.2, 2.6), "skin", 9, -0.08, 0, line=False)
    c.part(ell(74, 88, 8.2, 7.2), "skin", 7, 0.13, 0)
    c.dot(71, 85, RAMP["skin"][5], 1.5)
    c.stroke([(70, 93), (75, 94.6), (80, 92)], RAMP["skin"][1], 1.0)
    # 눈썹
    low = 4.5 if pose == "attack" else 2
    c.part(spline([(55, 80), (61, 76), (70, 77 + low), (70, 80 + low), (62, 80)]), "beard", 4, 0.18, 0)
    c.part(spline([(79, 77 + low), (88, 75), (98, 79), (97, 82), (88, 79), (79, 80 + low)]), "beard", 4, 0.14, 0)
    # 뾰족모자
    c.push(80, 72, P["hat"])
    hat = spline([(49, 71), (55, 58), (62, 45), (72, 33), (86, 24), (101, 21), (113, 27), (118, 37), (111, 35), (104, 35), (102, 45), (106, 58), (111, 70), (82, 66)])
    folds = (0.10 * np.sin(YY * 0.42 + XX * 0.22)).astype(np.float32)
    H = c.part(hat, "hat", 15, 0.02, 0.18, extra=folds)
    for a in ([(97, 26), (92, 34), (93, 42)], [(101, 38), (92, 45), (86, 47)], [(103, 52), (94, 57), (87, 57)], [(68, 42), (74, 47), (80, 48)]):
        c.stroke(a, RAMP["hat"][0], 1.0, H)
    c.stroke([(58, 57), (66, 43), (77, 33)], RAMP["hat"][5], 1.0, H)
    # 기운 자국과 이끼
    c.part(spline([(88, 50), (97, 48), (99, 57), (90, 59)]), "tunic", 5, 0.06, 0.1)
    for a in ([(86, 52), (90, 52)], [(94, 46), (94, 50)], [(97, 53), (101, 53)], [(93, 57), (93, 61)]):
        c.stroke(a, RAMP["skin"][3], 0.8)
    M = c.part(spline([(93, 21.5), (99, 18.5), (106, 19.5), (113, 24), (118, 32), (115, 33), (112, 29.5), (109, 31), (105, 26), (101, 27), (98, 23)]), "moss", 5, 0.04, 0.55)
    for x, y in ((99, 21), (105, 22), (111, 26)):
        c.dot(x, y, RAMP["moss"][5], 0.8)
    M = c.part(spline([(57, 58), (62, 55), (66, 59), (71, 60), (68, 64), (60, 64), (55, 63)]), "moss", 4, 0.0, 0.5)
    # 챙
    brim = spline([(44, 73), (52, 67), (66, 66), (82, 67), (100, 66), (113, 68), (118, 74), (108, 78), (95, 76), (80, 77), (64, 77), (52, 79)])
    c.part(brim, "hat", 5, 0.12, 0.15)
    band = spline([(54, 62), (68, 64), (84, 64.5), (98, 63), (107, 61), (109, 67), (98, 69), (84, 70), (68, 70), (51, 68)])
    c.part(band, "leather", 4, -0.02, 0.1)
    c.part([(70, 66.5), (75, 60), (80, 66.5), (75, 73)], "amber", 5, 0.22, 0)
    c.dot(73.6, 64, RAMP["amber"][5], 1.1)
    c.pop()
    # 허리띠 버클(호박 광석)
    c.part([(82, 125), (92, 125), (92, 136), (82, 136)], "stone", 4, 0.10)
    c.part([(84.5, 130.5), (87, 127), (89.5, 130.5), (87, 134)], "amber", 4, 0.25, 0)
    # 앞쪽 팔과 곡괭이
    pickaxe(c, P["hand"], P["pick"] - P["lean"], P.get("grip", 0))
    sh, hd = np.array(P["sh"], float), np.array(P["hand"], float)
    c.part(limb(sh, sh * 0.3 + hd * 0.7, 9.5, 7.8), "tunic", 8, 0.06)
    c.part(limb(sh * 0.45 + hd * 0.55, sh * 0.12 + hd * 0.88, 8.0, 7.2), "leather", 6, 0.08)
    fist(c, *hd)
    c.pop()
    return c.finish()


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "assets/sprites")
    from PIL import Image
    for pose, name in (("idle", "gnome"), ("move", "gnome_move"), ("attack", "gnome_attack")):
        im = Image.fromarray(gnome(pose), "RGBA").resize((N * 6, N * 6), Image.NEAREST).resize((256, 256), Image.LANCZOS)
        im.save(out / f"{name}.webp", quality=90, method=6)
