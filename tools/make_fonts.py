#!/usr/bin/env python3
"""앱에 넣을 글꼴: Noto Sans KR에서 게임이 쓰는 글자만 남김 → app/fonts/
준비: npm pack @fontsource/noto-sans-kr 후 풀기. 사용법: python3 tools/make_fonts.py <풀린 package 폴더>
글을 고쳐 새 글자가 생기면 build_release.py가 멈추고 다시 실행하라고 알려 줌"""
import sys, shutil
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
R = Path(__file__).resolve().parent.parent; P = Path(sys.argv[1]); O = R / 'app/fonts'
want = {ord(c) for c in (R / 'index.html').read_text(encoding='utf-8')} | set(range(32, 127))
O.mkdir(parents=True, exist_ok=True); css = []; have = set()
rng = lambda s: ','.join(f'U+{c:X}' for c in sorted(s))
for w in (400, 500, 700, 900):
    seen = set()
    for part in ('latin', 'korean'):
        f = TTFont(P / f'files/noto-sans-kr-{part}-{w}-normal.woff2'); u = (want & set(f.getBestCmap())) - seen; seen |= u
        o = subset.Options(flavor='woff2', layout_features=['*']); s = subset.Subsetter(o); s.populate(unicodes=u); s.subset(f)
        n = f'nsk-{part}-{w}.woff2'; subset.save_font(f, str(O / n), o)
        css.append(f"@font-face{{font-family:'Noto Sans KR';font-weight:{w};font-display:block;src:url(./{n}) format('woff2');unicode-range:{rng(u)}}}")
    have = seen
(O / 'fonts.css').write_text('\n'.join(css)); (O / 'chars.txt').write_text(''.join(chr(c) for c in sorted(have) if c > 32), encoding='utf-8')
shutil.copy(P / 'LICENSE', O / 'OFL.txt')
print('글꼴 글자', len(have), '/ 없는 한글', [chr(c) for c in want - have if 0xAC00 <= c <= 0xD7A3])
