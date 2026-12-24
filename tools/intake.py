#!/usr/bin/env python3
"""제미나이 그림 한 번에 처리(토큰 절약용): 변환 → 게임 등록 → 비교 그림 1장
  python3 tools/intake.py hit <폴더(<id>.png)>    피격 3프레임
  python3 tools/intake.py atk <폴더(<id>.png)>    공격 3프레임
  python3 tools/intake.py fx  <폴더(fire|moon|crystal|water.png)>
출력: /home/claude/t/intake.png (왼쪽=기본 그림, 오른쪽=프레임). 이것만 보고 판정하면 됨.
이후: `sh tools/ship.sh "커밋 메시지"` 가 시험 → 커밋 → 배포 → 확인.
"""
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parent.parent
kind, src = sys.argv[1], Path(sys.argv[2])
ids = sorted(f.stem for f in src.glob("*.png"))
tool, out = {"hit": ("make_hit.py", ["assets/sprites"]), "atk": ("make_attack.py", ["assets/sprites"]), "fx": ("make_fx.py", [])}[kind]
print(subprocess.run([sys.executable, R / "tools" / tool, src, *out], cwd=R, capture_output=True, text=True).stdout.strip())
p = R / "index.html"
s = p.read_text(encoding="utf-8")
if kind != "fx":
    name = {"hit": "HIT_SHEETS", "atk": "ATTACK_SHEETS"}[kind]
    m = re.search(name + r" = \[(.*?)\]", s)
    have = re.findall(r"'(\w+)'", m[1])
    add = [i for i in ids if i not in have]
    s = s[:m.start(1)] + ", ".join(f"'{i}'" for i in have + add) + s[m.end(1):]
    s = re.sub(r">0/(\d+)<", lambda k: f">0/{int(k[1]) + len(add)}<", s)
    p.write_text(s, encoding="utf-8")
w = R / "sw.js"
w.write_text(re.sub(r"PREFIX \+ 'v(\d+)'", lambda k: f"PREFIX + 'v{int(k[1]) + 1}'", w.read_text()))
Z = 150
c = Image.new("RGB", (Z * 6, Z * len(ids)), (74, 104, 58))
for r, i in enumerate(ids):
    if kind != "fx":
        b = Image.open(R / f"assets/sprites/{i}.webp").convert("RGBA").resize((Z, Z))
        c.paste(b, (0, r * Z), b)
    a = Image.open(R / (f"assets/fx/{i}.webp" if kind == "fx" else f"assets/sprites/{i}_{kind}.webp")).convert("RGBA")
    # 기본 그림과 같은 도트 크기로 비교
    n = 64 if i == "golem" else 80
    k = Z / (n * 4)
    a = a.resize((int(a.width * k), int(a.height * k)))
    if a.width > Z * 5:
        a = a.resize((Z * 5, int(a.height * Z * 5 / a.width)))
    c.paste(a, (Z, r * Z + max(0, Z - a.height)), a)
c.save("/home/claude/t/intake.png")
