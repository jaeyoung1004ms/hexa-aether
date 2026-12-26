# 타이틀: 입자가 돌고 메뉴에서 멈춤, 제목이 화면 안, 옛 이름 없음. ti.png 생성
import subprocess,time,re
from playwright.sync_api import sync_playwright
import cv2,numpy as np
S=[];E=[];raw=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read();src=raw.replace("    // 안전한 초기화","    window.__g={TitleFx};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8164','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1)
def chk(n,v,x=''):print('ok  ' if v else 'FAIL',n,x)
ALPHA="(()=>{const c=document.getElementById('titleDust'),d=c.getContext('2d').getImageData(0,0,c.width||1,c.height||1).data;let n=0;for(let i=3;i<d.length;i+=40)if(d[i]>20)n++;return n+':'+c.toDataURL().length})()"
try:
  with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in((390,844),(360,640),(360,840),(800,1280),(1280,800)):
        c=b.new_context(viewport={'width':w,'height':h},service_workers='block');g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)));g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8164/hexa-aether/');g.wait_for_timeout(2200)
        q=g.evaluate("(()=>{const r=document.querySelector('.tt-stage').getBoundingClientRect(),t=document.querySelector('.tt-cta').getBoundingClientRect();return [r.left+r.width*.155,r.left+r.width*.845,t.top,t.bottom]})()");chk(f'{w}x{h} 제목·안내가 화면 안',q[0]>=0 and q[1]<=w and q[3]<=h,[round(v) for v in q]);g.screenshot(path='ti_.png');S.append(cv2.imread('ti_.png'))
        if w==390:
            x=g.evaluate(ALPHA);g.wait_for_timeout(300);chk('입자가 움직임',x!=g.evaluate(ALPHA) and not x.startswith('0:'),x)
            g.mouse.click(195,400);g.wait_for_timeout(1500);chk('누르면 인트로, 번쩍임은 사라짐',g.is_visible('#page-intro') and g.locator('#titleFlash').count()==0);g.screenshot(path='ti_.png');S.append(cv2.imread('ti_.png'))
            y=g.evaluate(ALPHA);g.wait_for_timeout(200);chk('인트로에서 입자 멈춤',y==g.evaluate(ALPHA));g.click('#introSkip');g.wait_for_timeout(600);g.screenshot(path='ti_.png');S.append(cv2.imread('ti_.png'))
    chk('옛 이름 없음',not re.findall('헥사 에테르|에테르|소환의 계약',raw));chk('오류 없음',not E,E[:3])
    cv2.imwrite('ti.png',np.hstack([cv2.resize(i,(int(i.shape[1]*760/i.shape[0]),760),interpolation=cv2.INTER_AREA) for i in S]))
finally:srv.terminate()
