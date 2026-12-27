# 그림 주소 뒤에 내용 해시(?v=)를 붙임. 그림이 바뀌면 주소도 바뀌어 폰에 저장된 옛 그림이 나오지 않음. ship.sh가 배포 전에 실행
import glob,hashlib,os,re
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def h(d):
    m=hashlib.md5()
    for f in sorted(glob.glob(f'{R}/assets/{d}/**/*.webp',recursive=True)):m.update(os.path.basename(f).encode()+open(f,'rb').read())
    return m.hexdigest()[:6]
H={d:h(d) for d in os.listdir(R+'/assets') if os.path.isdir(f'{R}/assets/{d}')};A=h('')
p=R+'/index.html';s=open(p,encoding='utf-8').read();n=0
def f(m):
    global n
    n+=1;return m[1]+'?v='+H.get(m[2],A)
s=re.sub(r"(assets/(\$\{\w+\}|\w+)[^\"'`)\s?]*\.webp)(?:\?v=\w+)?(?=[\"'`)])",f,s)
open(p,'w',encoding='utf-8').write(s);print('그림 주소',n,'곳',H)
