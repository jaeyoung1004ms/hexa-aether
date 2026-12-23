#!/usr/bin/env python3
"""헥사 에테르 웹 배포용 이미지 최적화

원본 PNG 폴더를 읽어 파일명을 정리하고, 크기를 줄여 새 폴더에 저장합니다.
원본은 수정하지 않습니다.

준비:   pip3 install pillow
사용법: python3 tools/optimize_assets.py <원본 assets> <출력 assets> [--format webp|png] [--sprite 256]
예:     python3 tools/optimize_assets.py ~/Downloads/assets ./assets --format webp
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageFilter

# 드라이브 파일명 -> 게임 매니페스트 파일명 (glacial_cave 는 그대로 보관)
RENAME = {"twin_bridge_": "twin_bridges_", "crystal_cave_": "crystal_altar_"}

MASTERS = ["ella", "garen", "seraphina", "balthazar", "linea", "nox", "kai", "solaris"]


def target_name(stem):
    for old, new in RENAME.items():
        if stem.startswith(old):
            return new + stem[len(old):]
    return stem


def clean_alpha(im):
    """눈에 안 보이는 알파 잡티(8 미만)를 완전 투명으로 정리"""
    im = im.convert("RGBA")
    im.putalpha(im.getchannel("A").point(lambda a: 0 if a < 8 else a))
    return im


def convert(kind, im, sprite_px):
    if kind == "sprites":
        return clean_alpha(im).resize((sprite_px, sprite_px), Image.LANCZOS)
    if kind == "tiles":  # 3x2 격자가 정수로 나뉘도록 칸 단위로 축소
        cell_w, cell_h = round(im.width / 6), round(im.height / 4)
        return clean_alpha(im).resize((cell_w * 3, cell_h * 2), Image.LANCZOS)
    return im.convert("RGB").filter(ImageFilter.GaussianBlur(1.6))  # maps: 전장이 도드라지게 살짝 흐림


def save(im, path, fmt, kind):
    if fmt == "webp":
        im.save(path, quality=82 if kind == "maps" else 90, alpha_quality=100, method=6)
    elif kind == "maps":
        im.quantize(256, dither=Image.Dither.FLOYDSTEINBERG).save(path, optimize=True)
    else:
        im.save(path, optimize=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("src", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--format", choices=["webp", "png"], default="webp")
    p.add_argument("--sprite", type=int, default=256, help="캐릭터 한 변 픽셀")
    a = p.parse_args()
    if a.src.resolve() == a.out.resolve():
        sys.exit("원본과 출력 폴더가 같습니다. 다른 폴더를 지정하세요.")

    before = after = count = 0
    for kind in ("sprites", "maps", "tiles"):
        for f in sorted((a.src / kind).glob("*.png")):
            dst = a.out / kind / f"{target_name(f.stem)}.{a.format}"
            dst.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(f) as im:
                out = convert(kind, im, a.sprite)
            save(out, dst, a.format, kind)
            before += f.stat().st_size
            after += dst.stat().st_size
            count += 1
            print(f"{kind}/{f.name} -> {dst.name}  {out.width}x{out.height}  {dst.stat().st_size // 1024}KB")
    # 캐릭터 선택창용 큰 그림(마스터 8종, 512px)
    for name in MASTERS:
        f = a.src / "sprites" / f"{name}.png"
        if f.exists():
            dst = a.out / "portraits" / f"{name}.webp"
            dst.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(f) as im:
                clean_alpha(im).resize((512, 512), Image.LANCZOS).save(dst, quality=88, method=6)
            after += dst.stat().st_size
    if not count:
        sys.exit(f"PNG를 찾지 못했습니다: {a.src}/sprites, maps, tiles")
    print(f"\n{count}장: {before / 1e6:.1f}MB -> {after / 1e6:.2f}MB")


if __name__ == "__main__":
    main()
