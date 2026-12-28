# 출시용 1부 만들기: 원본 index.html에서 2부 이야기를 빼고 판을 바꿈
#   python3 tools/build_release.py          → play/index.html (웹 미리보기, 저장 기록은 개발용과 따로)
#   python3 tools/build_release.py <폴더>   → 앱에 넣을 묶음(그림 포함, 인터넷 없이 실행)
import os,re,shutil,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');s=open(R+'/index.html',encoding='utf-8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
r("const EDITION = 'full'","const EDITION = 'part1'")
i=s.index("      // ---- 2부 ----");j=s.index("\n    ];",i);s=s[:i].rstrip().rstrip(',')+s[j:]
s=re.sub(r"\n    if \('serviceWorker' in navigator\) \{.*?\n    \}\n","\n",s,count=1,flags=re.S)
s=s.replace("new URLSearchParams(location.search).has('ai')","false")
bad=[w for w in ("'stage_6'","그림자 가렌","그림자 엘라","바로 너였구나","그림자 리네아","serviceWorker") if w in s];assert not bad,bad
if len(sys.argv)>1:
    D=sys.argv[1];shutil.rmtree(D,ignore_errors=True);os.makedirs(D)
    for d in('assets','icons'):shutil.copytree(f'{R}/{d}',f'{D}/{d}')
    shutil.copy(R+'/tailwind.css',D);shutil.copytree(R+'/app/fonts',D+'/fonts',ignore=shutil.ignore_patterns('chars.txt'))
    # 앱은 인터넷에 접속하지 않음: 글꼴은 안에 넣은 것을 쓰고, 웹 전용 줄은 뺌
    s,n=re.subn(r'<link href="https://fonts\.googleapis[^>]*>','<link href="./fonts/fonts.css" rel="stylesheet">',s);assert n==1
    r('  <link rel="manifest" href="./manifest.json" />\n','')
    left=re.findall(r'https?://[^"\' )]+',s);assert not left,('인터넷 주소가 남음',left)
    miss={c for c in s if '가'<=c<='힣'}-set(open(R+'/app/fonts/chars.txt',encoding='utf-8').read());assert not miss,('글꼴에 없는 글자: tools/make_fonts.py 다시 실행',miss)
else:
    D=R+'/play';os.makedirs(D,exist_ok=True);r("<head>",'<head>\n  <base href="../" />\n  <meta name="robots" content="noindex" />');s=s.replace("'hexa_aether_","'hexa_aether_p1_")
open(D+'/index.html','w',encoding='utf-8').write(s);print('1부 판',D,round(len(s.encode())/1024),'KB')
