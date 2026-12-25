# 마름모 블록으로 온 제미나이 타일 시트 → 육각 블록 게임 규격. 바위·제단은 줄여서 칸 뒤쪽에 놓음
# 사용법: python3 tools/make_diamond_tiles.py <입력 폴더>  (<맵>.png, <맵>_bg.png) → assets에 바로 저장
import sys;sys.path.insert(0,'/home/claude/t/cvx')
import cv2,numpy as np,os
SRC=sys.argv[1];A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/')
# 맵: (마름모 반폭, 윗면 중심 y, 윗면 반높이, 옆면 두께)
SPEC={'ember_crater':(198,211,98,43),'tidal_marsh':(198,206,98,37),'gale_ridge':(182,215,86,34)}
CX,CY,HW,WALL,CROP=224,190,198,74,147;HH=99
def unmark(im): # 오른쪽 아래 ✦ 표시 지우기
    st=np.zeros(im.shape[:2],np.uint8);t=np.linspace(0,2*np.pi,80);cv2.fillPoly(st,[np.stack([1224+30*np.sign(np.cos(t))*abs(np.cos(t))**3,637+30*np.sign(np.sin(t))*abs(np.sin(t))**3],1).astype(np.int32)],255)
    im[...,:3]=cv2.inpaint(im[...,:3].copy(),cv2.dilate(st,np.ones((5,5),np.uint8)),5,cv2.INPAINT_TELEA);return im
def norm(c,s): # 윗면을 (224,190) 중심 198x99로 맞추고 옆면을 게임 두께로 늘림
    hw,cy,hh,w=s;x,y=np.meshgrid(np.arange(448,dtype=np.float32),np.arange(378,dtype=np.float32));u=np.abs(x-CX)/HW;edge=CY+HH*(1-u)
    sy=np.where(y<=edge,cy+(y-CY)*hh/HH,cy+hh*(1-u)+(y-edge)*w/WALL).astype(np.float32);sx=(224+(x-CX)*hw/HW).astype(np.float32)
    p=c.astype(np.float32);p[...,:3]*=p[...,3:]/255;return cv2.remap(p,sx,sy,cv2.INTER_LINEAR,borderValue=(0,0,0,0))
def hexcut(p): # 좌우를 잘라 육각으로, 가장자리는 어둡게
    x=np.arange(448);k=np.clip(CROP+.5-np.abs(x-CX),0,1)[None,:,None];d=np.where(np.abs(x-CX)>CROP-4,.6,1)[None,:,None];p=p*k;p[...,:3]*=d;return p
def cut(c,poly): # 가운데 물체만 떼어 냄
    b=c[...,:3].copy();b[c[...,3]<10]=255;m=np.full(c.shape[:2],cv2.GC_BGD,np.uint8);cv2.fillPoly(m,[np.array(poly[0])],cv2.GC_PR_FGD);cv2.fillPoly(m,[np.array(poly[1])],cv2.GC_FGD)
    cv2.grabCut(b,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK);f=(((m==1)|(m==3))&(c[...,3]>10)).astype(np.uint8)
    f=cv2.morphologyEx(cv2.morphologyEx(f,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8));k,l,s,_=cv2.connectedComponentsWithStats(f);f=(l==1+np.argmax(s[1:,4])).astype(np.float32)
    a=cv2.GaussianBlur(f,(0,0),.8)*c[...,3]/255;p=np.dstack([c[...,:3]*a[...,None],a*255]).astype(np.float32);return p
over=lambda a,b:b+a*(1-b[...,3:]/255)
def put(base,o,k,foot,at,flip=False): # 물체를 k배로 줄여 foot(발 위치)이 at에 오게
    M=np.float32([[-k if flip else k,0,at[0]+(k if flip else -k)*foot[0]],[0,k,at[1]-k*foot[1]]]);q=cv2.warpAffine(o,M,(448,378),flags=cv2.INTER_AREA)
    s=np.zeros((378,448),np.float32);y,x=np.nonzero(q[...,3]>60);w=(x.max()-x.min())/2;cv2.ellipse(s,(int((x.max()+x.min())/2+6),int(y.max()-w*.32)),(int(w*1.05),int(w*.42)),0,0,360,.42,-1);s=cv2.GaussianBlur(s,(0,0),4)[...,None]*(base[...,3:]>200)
    b=base.copy();b[...,:3]*=1-s;return over(b,q)
strip=cv2.imread(A+'fx/column.webp',-1)[:,:520];prev=[]
for n,s in SPEC.items():
    im=unmark(cv2.imread(f'{SRC}/{n}.png',-1));C=lambda r,c:im[r*378:r*378+378,c*448:c*448+448].copy();cy=s[1]
    floor=norm(C(0,0),s)
    rock=cut(C(0,1),([(80,230),(80,130),(190,45),(270,45),(365,150),(365,235),(224,285)],[(130,200),(210,90),(260,90),(310,190),(224,215)]))
    altar=cut(C(1,2),([(95,235),(95,110),(140,60),(224,25),(310,60),(350,110),(350,235),(224,275)],[(150,150),(224,45),(300,150),(290,215),(224,235),(160,215)]))
    bw={'ember_crater':51,'tidal_marsh':47,'gale_ridge':42}[n]; bt={'ember_crater':237,'tidal_marsh':233,'gale_ridge':234}[n] # 받침 반폭, 아래 끝
    col=cut(C(1,1),([(170,26),(280,26),(280,95),(268,100),(268,178),(224+bw+4,186),(224+bw+4,215),(224,bt+4),(220-bw,215),(220-bw,186),(180,178),(180,100),(170,95)],[(202,60),(246,60),(246,188),(224+bw-3,198),(224+bw-3,211),(224,bt-3),(227-bw,211),(227-bw,198),(202,188)]))
    # 바위 바닥: 바닥을 바위 색 쪽으로 옮기고 뒤쪽 모서리에 작은 바위 둘
    m=rock[...,3]>250;rc=rock[...,:3][m].mean(0);f=floor.copy();g=f[...,:3].mean(-1,keepdims=True);gm=g[f[...,3]>250].mean()
    f[...,:3]=f[...,:3]*.4+np.minimum(rc*(g/gm),255*np.ones(3))*.6*(f[...,3:]>0);y,x=np.nonzero(rock[...,3]>128);foot=((x.max()+x.min())/2,y.max()-18)
    stone=put(put(f,rock,.42,foot,(262,141)),rock,.3,foot,(152,166),True)
    y,x=np.nonzero(altar[...,3]>128);cry=put(floor[:, ::-1].copy(),altar,.78,((x.max()+x.min())/2,y.max()),(224,214))
    brs=(s[0]*1.075,)+s[1:]
    cells=[[floor,stone,norm(C(0,2),s)],[norm(C(1,0),brs),floor[:,::-1].copy(),cry]]
    sheet=np.zeros((378,672,4),np.uint8)
    for r in range(2):
        for c in range(3):
            o=cv2.warpAffine(cv2.GaussianBlur(hexcut(cells[r][c]),(0,0),.6),np.float32([[.5667,0,112-224*.5667],[0,.5,82-CY*.5]]),(224,189),flags=cv2.INTER_AREA);o[...,:3]/=np.maximum(o[...,3:],1)/255;sheet[r*189:r*189+189,c*224:c*224+224]=o.clip(0,255)
    if n=='ember_crater': sheet[...,:3]=cv2.LUT(sheet[...,:3],np.array([min(255,255*(i/255)**.72*1.04) for i in range(256)],np.uint8)) # 어두워서 칸이 안 보이는 것 방지
    cv2.imwrite(A+f'tiles/{n}_tiles.webp',sheet,[cv2.IMWRITE_WEBP_QUALITY,90])
    y,x=np.nonzero(col[...,3]>128);M=np.float32([[1,0,65-(x.max()+x.min())/2],[0,1,240-y.max()]]);k=cv2.warpAffine(col,M,(130,250));k[...,:3]/=np.maximum(k[...,3:],1)/255;strip=np.hstack([strip,k.clip(0,255).astype(np.uint8)])
    bg=unmark(cv2.imread(f'{SRC}/{n}_bg.png'));cv2.imwrite(A+f'maps/{n}_bg.webp',bg,[cv2.IMWRITE_WEBP_QUALITY,82]);prev.append(sheet)
cv2.imwrite(A+'fx/column.webp',strip,[cv2.IMWRITE_WEBP_QUALITY,92])
on=lambda i:(i[...,:3]*(i[...,3:]/255.)+np.array([150,90,120])*(1-i[...,3:]/255.)).astype(np.uint8)
cv2.imwrite('dia.png',np.vstack([on(p) for p in prev]));cv2.imwrite('dcol.png',on(strip))
