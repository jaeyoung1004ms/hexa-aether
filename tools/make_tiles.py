# 제미나이 타일 시트(1344x756) 4종 → 게임 규격 시트 + 쓰러지는 기둥 그림
# 준비: pip install --target=/home/claude/t/cvx opencv-contrib-python-headless (xphoto 필요)
# 사용법: python3 tools/make_tiles.py <<맵>.png 폴더>  → out/*_tiles.png, out/column.png, 확인용 cut.png → webp로 저장해 assets에 넣기
import sys;sys.path.insert(0,'/home/claude/t/cvx')
import cv2,numpy as np
OUT=[];import os
os.makedirs('out',exist_ok=True)
SRC=sys.argv[1] if len(sys.argv)>1 else 'tin'
strip=np.zeros((250,520,4),np.uint8)
for n in ['plains','sky_spire','canyon','eclipse_ruins']:
    im=cv2.imread(f'{SRC}/{n}.png',-1)
    st=np.zeros(im.shape[:2],np.uint8);t=np.linspace(0,2*np.pi,80);cv2.fillPoly(st,[np.stack([1230+30*np.cos(t)**3,639+30*np.sin(t)**3],1).astype(np.int32)],255);im[...,:3]=cv2.inpaint(im[...,:3].copy(),cv2.dilate(st,np.ones((5,5),np.uint8)),4,cv2.INPAINT_TELEA) # 제미나이 표시
    c=im[378:756,448:896].copy();a=c[...,3];bgr=c[...,:3].copy();bgr[a<10]=255
    # 기둥 분리
    m=np.full(a.shape,cv2.GC_BGD,np.uint8);m[15:248,165:287]=cv2.GC_PR_FGD
    m[15:115,165:287]=np.where(a[15:115,165:287]>10,cv2.GC_PR_FGD,cv2.GC_BGD)
    m[60:215,203:246]=cv2.GC_FGD;m[212:232,196:252]=cv2.GC_FGD
    bg=np.zeros((1,65));fg=np.zeros((1,65));cv2.grabCut(bgr,m,None,bg,fg,6,cv2.GC_INIT_WITH_MASK)
    f=((m==1)|(m==3)).astype(np.uint8);f[:100][a[:100]>10]=1;f[a<10]=0
    k,l,s,_=cv2.connectedComponentsWithStats(f);f=(l==1+np.argmax(s[1:,4])).astype(np.uint8)
    o=cv2.morphologyEx(f,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(9,9)));f=(f&cv2.dilate(o,np.ones((5,5),np.uint8)));base=np.zeros_like(f);cv2.fillPoly(base,[np.array([[0,0],[448,0],[448,195],[290,195],[288,218],[224,249],[160,218],[158,195],[0,195]])],1);f&=base;f[110:190]&=np.where((np.arange(448)>=(184 if n!='canyon' else 165))&(np.arange(448)<=(268 if n!='canyon' else 286)),1,0).astype(np.uint8)
    f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    al=(cv2.GaussianBlur(f*255.,(0,0),0.8)*(a/255.)).astype(np.uint8)
    col=np.dstack([c[...,:3],al])
    y,x=np.nonzero(f);print(n,x.min(),y.min(),x.max(),y.max())
    # 바닥: 기둥과 그림자를 지우고 채움
    hole=cv2.dilate(f,np.ones((9,9),np.uint8));sh=np.zeros_like(f);cv2.fillPoly(sh,[np.array([[270,215],[285,175],[345,182],[350,205],[300,240],[230,262],[165,240],[172,215]])],1)
    hole=((hole|sh)&(a>10)).astype(np.uint8)
    face=np.zeros_like(f);cv2.fillPoly(face,[np.array([[224,97],[370,170],[366,214],[224,282],[82,214],[78,170]])],1);face=face>0; lab=cv2.cvtColor(bgr,cv2.COLOR_BGR2Lab); msk=np.where(face&(hole==0),255,0).astype(np.uint8)
    dst=lab.copy();cv2.xphoto.inpaint(lab,msk,dst,cv2.xphoto.INPAINT_SHIFTMAP);fill=cv2.cvtColor(dst,cv2.COLOR_Lab2BGR)
    slab=c.copy();w=cv2.GaussianBlur(hole*1.,(0,0),1.5)[...,None];slab[...,:3]=(slab[...,:3]*(1-w)+fill*w).astype(np.uint8)
    slab[a<10]=0; rows=np.arange(378)[:,None]
    # 뒤쪽 모서리 위로 나온 기둥 부분은 블록 윤곽으로 자름
    top=np.zeros_like(f);cv2.fillPoly(top,[np.array([[72,172],[224,97],[376,172],[376,360],[72,360]])],1);slab[...,3]=np.where(top>0,np.where(hole&(top>0),255,slab[...,3]),0)
    pass
    # 게임 규격(칸 224x189, 블록 폭 170, 윗면 중심 112,82)으로 맞춤. 가로 0.567배, 세로 0.5배
    sheet=np.zeros((378,672,4),np.uint8)
    for r in range(2):
      for q in range(3):
        b=im[r*378:(r+1)*378,q*448:(q+1)*448] if (r,q)!=(1,1) else slab
        p=b.astype(np.float32);p[...,:3]*=p[...,3:]/255
        o=cv2.warpAffine(cv2.GaussianBlur(p,(0,0),0.6),np.float32([[.5667,0,112-224*.5667],[0,.5,82-196*.5]]),(224,189),flags=cv2.INTER_AREA)
        o[...,:3]/=np.maximum(o[...,3:],1)/255;sheet[r*189:(r+1)*189,q*224:(q+1)*224]=o.clip(0,255)
    cv2.imwrite(f'out/{n}_tiles.png',sheet)
    i=['plains','sky_spire','canyon','eclipse_ruins'].index(n);strip[:,i*130:(i+1)*130]=col[2:252,159:289]
    def on(i,bgc=(120,90,150)):
        A=i[...,3:]/255.;return (i[...,:3]*A+np.array(bgc)*(1-A)).astype(np.uint8)
    OUT.append(np.hstack([on(c),on(col),on(slab)]))
cv2.imwrite('cut.png',np.vstack([np.hstack(OUT[:2]),np.hstack(OUT[2:])]))

cv2.imwrite('out/column.png',strip)
