# 새 전장 3종(용암·여울·바람)의 임시 타일·배경: 기존 그림의 색을 바꿔 만듦. 제미나이 정식 그림이 오면 make_tiles.py로 교체
import numpy as np,cv2
from PIL import Image
A='/home/claude/hexa-aether/assets/'
L=lambda p:np.array(Image.open(A+p).convert('RGBA')).astype(np.float32)
def hsv(a,h=0,s=1,v=1,only=None):
    c=cv2.cvtColor(a[...,:3].clip(0,255).astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32);m=np.ones(c.shape[:2],bool) if only is None else only(c)
    c[...,0]=np.where(m,(c[...,0]+h)%180,c[...,0]);c[...,1]=np.where(m,c[...,1]*s,c[...,1]);c[...,2]=np.where(m,c[...,2]*v,c[...,2])
    o=a.copy();o[...,:3]=cv2.cvtColor(c.clip(0,255).astype(np.uint8),cv2.COLOR_HSV2RGB);return o
def ramp(x,stops):
    k=[s[0] for s in stops];return np.stack([np.interp(x,k,[s[1][i] for s in stops]) for i in range(3)],-1)
def save(a,p):Image.fromarray(a.clip(0,255).astype(np.uint8)).save(A+p,quality=88,alpha_quality=100,method=6)
def tint(a,rgb,k):o=a.copy();o[...,:3]=o[...,:3]*(1-k)+np.array(rgb)*k;return o
plains=L('tiles/plains_tiles.webp');cell=lambda a,r,c:a[r*189:(r+1)*189,c*224:(c+1)*224]
# 불의 분화구: 식은 용암 바위 + 끓는 용암 웅덩이
E=L('tiles/canyon_tiles.webp');cry=cell(E,1,2).copy();E=hsv(E,0,0.42,0.52);E=tint(E,(40,22,30),0.18);cell(E,1,2)[:]=hsv(cry,0,1,0.86)
w=cell(plains,0,2);b=(w[...,2]>w[...,0]+14)&(w[...,3]>200);b=cv2.morphologyEx(b.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8));m=cv2.GaussianBlur(b.astype(np.float32),(0,0),1.2)[...,None]
g=w[...,:3].mean(-1);g=(g-g[b>0].min())/(np.ptp(g[b>0])+1);lava=ramp(g,[(0,(120,14,6)),(.3,(206,48,8)),(.55,(250,112,18)),(.8,(255,190,52)),(1,(255,244,170))])
t=cell(E,0,2);t[...,:3]=t[...,:3]*(1-m)+lava*m;save(E,'tiles/ember_crater_tiles.webp')
# 물결치는 여울: 젖은 모래톱과 맑은 물
T=plains.copy();T[...,:3]=hsv(T,0,1,1)[...,:3];cell(T,0,0)[:]=tint(hsv(cell(T,0,0),14,0.75,1.02),(120,190,170),0.14);cell(T,0,1)[:]=tint(cell(T,0,1),(140,190,190),0.2);cell(T,1,1)[:]=tint(cell(T,1,1),(150,200,200),0.16);cell(T,0,2)[:]=hsv(cell(T,0,2),-6,1.12,1.12);save(T,'tiles/tidal_marsh_tiles.webp')
# 바람의 언덕: 황금빛 풀밭
G=plains.copy();cell(G,0,0)[:]=hsv(cell(G,0,0),-14,0.82,1.12,lambda c:(c[...,0]>25)&(c[...,0]<90));cell(G,0,1)[:]=tint(hsv(cell(G,0,1),0,0.7,1.1),(214,206,190),0.18);cell(G,1,1)[:]=tint(cell(G,1,1),(226,214,190),0.2);save(G,'tiles/gale_ridge_tiles.webp')
# 배경
B=lambda p:np.array(Image.open(A+p).convert('RGB')).astype(np.float32)
def bg(a,p):Image.fromarray(a.clip(0,255).astype(np.uint8)).save(A+p,quality=82,method=6)
x=B('maps/canyon_bg.webp');H=x.shape[0];y=np.linspace(0,1,H)[:,None,None];x=x*np.array([0.82,0.5,0.46]);x+=np.array([110,34,4])*np.clip((y-.45)*1.7,0,1)**1.5;bg(x,'maps/ember_crater_bg.webp')
x=B('maps/plains_bg.webp');x=hsv(np.dstack([x,x[...,:1]*0+255]),-22,0.9,1.08)[...,:3];bg(x*np.array([.88,1.06,1.06]),'maps/tidal_marsh_bg.webp')
x=B('maps/sky_spire_bg.webp');x=x*np.array([1.12,1.05,.88])+np.array([12,8,0]);bg(x,'maps/gale_ridge_bg.webp')
