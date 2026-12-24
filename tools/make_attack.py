#!/usr/bin/env python3
"""공격 3프레임(준비·타격·마무리)이 가로로 놓인 도트 그림 → 게임용 띠 그림 assets/sprites/<이름>_atk.webp
한 프레임 = 128×104칸, 두 발의 가운데 바닥 = (64, 90). 한 칸 4px, 가로 3프레임(1536×416). 더 큰 프레임도 가로 가운데, 바닥에서 14칸 위가 기준점.
떠 있는 캐릭터(HOVER)는 발 대신 몸 무게중심의 가로 위치를 기본 그림(출력 폴더의 <이름>.webp)과 맞춤.
사용법: python3 tools/make_attack.py <원본 폴더> <출력 폴더>   (원본은 수정하지 않음)
"""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

HOVER = {"imp", "ifrit", "harpy", "griffin", "nix", "undine", "eclipse"}
W, H, AX, AY, UP = 128, 108, 64, 94, 4


def grid(profile, size):  # 경계가 가장 잘 맞는 (칸 크기, 시작점)
    pr = np.convolve(profile, [0.5, 1, 0.5], "same")
    best, n = (-1, 0, 0), len(pr)
    for p in np.arange(size * 0.985, size * 1.015, size / 700):
        for o in np.arange(0, p, 0.25):
            at = np.round(np.arange(o, n - 1, p)).astype(int)
            v = pr[at[at < n]].mean() / pr.mean()
            if v > best[0]:
                best = (v, p, o)
    return best


# 그림 가로의 칸 수(없으면 384)
CELLS = {"golem": 256, "undine": 256, "thief": 256, "mage": 256, "assassin": 256, "eclipse": 256, "harpy": 288}
# 도트 격자가 일정하지 않은 그림: 칸에 맞추지 않고 매끄럽게 줄여 사용. 프레임 크기는 그림에 맞게 커질 수 있음
SMOOTH = {"summoner", "paladin", "ranger"}


def smooth(f, im, big, lab, st, size):
    z, cuts = UP / size, []
    floor = np.median([st[i, 1] + st[i, 3] for i in big])
    for i in big:
        x, y, w, h = st[i][:4]
        keep = lab == i
        for j in range(1, len(st)):  # 몸 옆에 떠 있는 물건(수정 등)은 살리고 마크·불티는 버림
            jx, jy, jw, jh, ja = st[j]
            if j not in big and ja > 400 and jy + jh < floor and max(jx - x - w, x - jx - jw) < 45:
                keep = keep | (lab == j)
        c = im.copy()
        c[~cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)] = 0
        foot = np.where((lab == i)[int(floor) - 12:int(floor)].any(0))[0]
        xs = np.where(keep.any(0))[0]
        cuts.append((c, (foot[0] + foot[-1]) / 2, xs[0], xs[-1], np.where(keep.any(1))[0][0]))
    half = max(64, int(np.ceil(max(max(m - a, b - m) for _, m, a, b, _ in cuts) / size)) + 2)
    up = max(AY, int(np.ceil((floor - min(t for *_, t in cuts)) / size)) + 2)
    fw, fh = half * 2 * UP, (up + 14) * UP
    strip = np.zeros((fh, fw * 3, 4), np.uint8)
    for k, (c, m, *_) in enumerate(cuts):
        p = c.astype(np.float32)
        p[..., :3] *= p[..., 3:] / 255
        M = np.float32([[z, 0, half * UP - m * z], [0, z, up * UP - floor * z]])
        q = cv2.warpAffine(p, M, (fw, fh), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR)
        q[..., :3] /= np.maximum(q[..., 3:] / 255, 1e-3)
        strip[:, k * fw:(k + 1) * fw] = q.clip(0, 255).round()
    print(f"{f.stem}: 매끄럽게, 프레임 {half * 2}×{up + 14}칸")
    Image.fromarray(strip, "RGBA").save(out / f"{f.stem}_atk.webp", quality=92, method=6)


src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
for f in sorted(src.glob("*.png")):
    im = np.array(Image.open(f).convert("RGBA"))
    n, lab, st, _ = cv2.connectedComponentsWithStats((im[..., 3] > 100).astype(np.uint8), connectivity=8)
    big = sorted(sorted(range(1, n), key=lambda i: -st[i, 4])[:3], key=lambda i: st[i, 0])  # 큰 덩어리 셋 = 세 프레임(마크 등은 버림)
    size = im.shape[1] / CELLS.get(f.stem, 384)
    if f.stem in SMOOTH:
        smooth(f, im, big, lab, st, size)
        continue
    floor = np.median([st[i, 1] + st[i, 3] for i in big])  # 발바닥 높이는 세 프레임이 같음(무기가 더 내려가도 영향 없게 중앙값)
    strip = np.zeros((H, W * 3, 4), np.uint8)
    for k, i in enumerate(big):
        x, y, w, h = st[i][:4]
        c = im[max(0, y - 20):y + h + 20, max(0, x - 20):x + w + 20].copy()
        c[lab[max(0, y - 20):y + h + 20, max(0, x - 20):x + w + 20] != i] = 0
        rgb = (c[..., :3].astype(np.float32) * (c[..., 3:] / 255)).astype(int)
        gx = np.abs(np.diff(rgb, axis=1)).sum((0, 2)).astype(float)
        gy = np.abs(np.diff(rgb, axis=0)).sum((1, 2)).astype(float)
        (vx, px, ox), (vy, py, oy) = grid(gx, size), grid(gy, size)
        xs, ys = np.arange(ox + 1 - px, c.shape[1], px), np.arange(oy + 1 - py, c.shape[0], py)
        g = np.zeros((len(ys), len(xs), 4), np.uint8)
        for a, yy in enumerate(ys):
            for b, xx in enumerate(xs):
                q = c[max(0, int(yy + py * .3)):int(yy + py * .7) + 1, max(0, int(xx + px * .3)):int(xx + px * .7) + 1].reshape(-1, 4)
                if len(q) and np.median(q[:, 3]) > 127:
                    g[a, b, :3], g[a, b, 3] = np.median(q[q[:, 3] > 127][:, :3], axis=0), 255
        m = g[..., 3] > 0
        bottom = int(np.argmin(np.abs(ys + py - (floor - max(0, y - 20)))))
        # 발: 바닥 6칸 안의 어두운 붉은색 등 캐릭터 몸. 무기가 바닥에 닿을 수 있어 가장 오른쪽 두 덩어리를 발로 봄
        if f.stem in HOVER:
            b0 = np.array(Image.open(out / f"{f.stem}.webp").convert("RGBA"))[..., 3] > 0
            xx = np.where(b0)[1]
            low = np.where(b0[int(np.where(b0.any(1))[0][-1] - b0.shape[0] * 0.05):].any(0))[0]
            lean = (xx.mean() - (low[0] + low[-1]) / 2) / b0.shape[1] * 80  # 기본 그림에서 발끝 기준 무게중심
            cx = int(round(np.where(m)[1].mean() - lean))
            feet = [[cx], [cx]]
        else:
            row = m[bottom - 4:bottom + 1].sum(0) > 1
            seg = np.split(np.where(row)[0], np.where(np.diff(np.where(row)[0]) > 2)[0] + 1)
            feet = [s for s in seg if len(s) >= 4][-2:]
            cx = int(round((feet[0][0] + feet[-1][-1]) / 2))
        print(f"{f.stem} {k + 1}: 칸 {px:.2f}/{py:.2f} (선명도 {vx:.1f}/{vy:.1f}), 크기 {m.any(0).sum()}×{m.any(1).sum()}칸, 발 {feet[0][0] - cx}~{feet[-1][-1] - cx}")
        used = np.where(m.any(0))[0]
        cx = min(cx, used[0] + AX)  # 긴 무기가 왼쪽 끝에서 잘리면 그만큼 옮김
        for a, b in zip(*np.where(m)):
            Y, X = a - bottom + AY - 1, b - cx + AX
            if 0 <= Y < H and 0 <= X < W:
                strip[Y, k * W + X] = g[a, b]
            else:
                print("  잘린 칸", X, Y)
    Image.fromarray(strip, "RGBA").resize((W * 3 * UP, H * UP), Image.NEAREST).save(out / f"{f.stem}_atk.webp", lossless=True)
