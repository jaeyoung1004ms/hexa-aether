# 흰 배경 전신 그림 → 투명 512x512 webp.  python3 tools/cut_portrait.py 입력.png 출력.webp [구멍 기준]
import sys,cv2,numpy as np
from PIL import Image
def cut(src,hole=250.5):  # hole: 안쪽 구멍으로 볼 흰색 평균(낮출수록 많이 지움. 흰 갑옷은 255로 끔)
    a=cv2.cvtColor(cv2.imread(src),cv2.COLOR_BGR2RGB);lo=a.min(2)
    n,L,st,_=cv2.connectedComponentsWithStats((lo>=244).astype(np.uint8),connectivity=4)
    edge=set(L[0])|set(L[-1])|set(L[:,0])|set(L[:,-1]);bg=np.zeros(lo.shape,bool)
    for k in range(1,n):
        m=L==k if (k in edge or st[k,4]>=30) else None
        if m is not None and (k in edge or lo[m].mean()>=hole):bg|=m
    n,L,st,_=cv2.connectedComponentsWithStats((~bg).astype(np.uint8),connectivity=8) # 배경의 작은 얼룩 제거(반짝이는 큰 몸 가까이만 남김)
    big=1+st[1:,4].argmax();near=cv2.dilate((L==big).astype(np.uint8),np.ones((81,81),np.uint8))>0
    al=np.zeros(lo.shape,np.float32)
    for k in range(1,n):
        m=L==k
        if k==big or (st[k,4]>=30 and near[m].any() and lo[m].min()<225):al[m]=1
    # 배경과 맞닿은 옅은 가장자리(빛·흰 테)는 흰색을 덜어 반투명으로
    soft=np.zeros_like(al,bool);front=al==0
    for _ in range(60):
        g=cv2.dilate(front.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&(al>0)&~soft&(lo>=150)&((a[...,2].astype(int)-a[...,0]>12)|(_<2))
        if not g.any():break
        soft|=g;front=g
    f=a.astype(np.float32);A=np.where(soft,np.clip((255-lo)/110.,0,1),al)
    f=np.where(soft[...,None],np.clip((f-255*(1-A[...,None]))/np.maximum(A[...,None],.05),0,255),f)
    im=Image.fromarray(np.dstack([f,A*255]).round().astype(np.uint8),'RGBA')
    return im
if __name__=='__main__':
    im=cut(sys.argv[1],float(sys.argv[3]) if len(sys.argv)>3 else 250.5);b=im.getchannel('A').point(lambda v:255*(v>20)).getbbox();im=im.crop(b);k=min(496/im.width,452/im.height) # 대화창에서 머리가 잘리지 않게 위를 비움
    p=im.convert('RGBa').resize((round(im.width*k),round(im.height*k)),Image.LANCZOS).convert('RGBA');o=Image.new('RGBA',(512,512));o.paste(p,((512-p.width)//2,504-p.height));o.save(sys.argv[2],quality=90,method=6)
