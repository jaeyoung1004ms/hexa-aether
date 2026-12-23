#!/usr/bin/env python3
"""원본 PNG 오른쪽 아래의 ✦ 표시 정리 (48×48, 오른쪽/아래 여백 96px)

캐릭터: 투명 배경 위에 떨어져 있으므로 그 영역만 투명 처리.
배경/타일: 반투명 흰색이 덧씌워진 것이므로 섞인 비율을 역산해 원래 색으로 복원.
준비:   pip3 install opencv-python-headless numpy
사용법: python3 tools/clean_marks.py <원본 assets> <출력 assets>   # 원본은 수정하지 않음
"""
import sys
from pathlib import Path

import cv2
import numpy as np

src, out = Path(sys.argv[1]), Path(sys.argv[2])
if src.resolve() == out.resolve():
    sys.exit("원본과 출력 폴더가 같습니다.")
SIZE, MARGIN, PAD = 48, 96, 2


def box(im):
    h, w = im.shape[:2]
    return slice(h - MARGIN - SIZE - PAD, h - MARGIN + PAD), slice(w - MARGIN - SIZE - PAD, w - MARGIN + PAD)


sprites = sorted((src / "sprites").glob("*.png"))
# 투명 배경 위의 표시에서 섞인 비율(알파)을 얻음: 여러 장의 중앙값
mask = np.median([cv2.imread(str(f), -1)[box(cv2.imread(str(f), -1))][..., 3] for f in sprites], axis=0) / 255
mask[mask < 0.02] = 0

for kind in ("sprites", "maps", "tiles"):
    (out / kind).mkdir(parents=True, exist_ok=True)
    for f in sorted((src / kind).glob("*.png")):
        im = cv2.imread(str(f), -1)
        b = box(im)
        if kind == "sprites":
            # 표시와 모양이 같을 때만 지움(그림이 겹친 경우 보호)
            if np.abs(im[b][..., 3] / 255 - mask).mean() < 0.02:
                im[b] = 0
            else:
                print("건너뜀(그림과 겹침):", f.name)
        else:
            p, a = im[b].astype(np.float32), mask[..., None]
            p[..., :3] = ((p[..., :3] - 255 * a) / (1 - a)).clip(0, 255)
            im[b] = p.round().astype(np.uint8)
        cv2.imwrite(str(out / kind / f.name), im)
print("정리 완료, 표시 최대 불투명도:", round(float(mask.max()), 2))
