# 행동 메뉴 위치: 캐릭터를 화면 여러 곳에 두고 메뉴가 화면 안에서 캐릭터를 가리지 않는지 확인. m.png 생성
import subprocess,time
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,camera,unitCenter,nextTurn};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8141','-d','www'],stdout=-3,stderr=-3);time.sleep(1);bad=0;S=[];E=[]
try:
  with sync_playwright() as p:
    b=p.chromium.launch()
    for W,H in((390,760),(844,390)):
      c=b.new_context(viewport={'width':W,'height':H},has_touch=True,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)))
      g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8141/hexa-aether/');g.wait_for_timeout(1500)
      g.evaluate("()=>{const g=__g;g.startBattle({mode:'free',mapId:'plains',size:'M',shapeId:'wild',seed:5,playerMasterId:'summoner',aiMasterId:'mage',foe:g.FOE_LEVELS.easy});const s=g.state;s.battleId++;s.isBusy=false;s.units.forEach(u=>u.oaTimer=30);s.units.find(u=>u.isMaster&&u.team==='player').oaTimer=0;s.playerMp=14;g.nextTurn()}");g.wait_for_timeout(900)
      for z in(1,1.6):
        for fx,fy in((.5,.5),(.12,.5),(.88,.5),(.5,.15),(.5,.88),(.1,.88),(.9,.15)):
          r=g.evaluate("""async([fx,fy,z])=>{const G=__g,m=document.getElementById('commandMenu'),cv=document.getElementById('hexCanvas').getBoundingClientRect(),u=G.state.units.find(u=>u.id===G.state.activeId);G.camera.zoom=G.camera.targetZoom=z;const c=G.unitCenter(u);
            G.camera.x=G.camera.targetX=cv.width*(fx-.5)-c.x*z;G.camera.y=G.camera.targetY=cv.height*(fy-.5)-c.y*z;await new Promise(r=>setTimeout(r,500));const X=cv.width*fx,Y=cv.height*fy;const bs=[...m.querySelectorAll('button:not(.hidden)')].map(b=>b.getBoundingClientRect());
            return {side:m.dataset.side,vis:!m.classList.contains('hidden'),inn:bs.every(b=>b.left>=0&&b.right<=innerWidth&&b.top>=cv.top&&b.bottom<=cv.bottom+1),hit:bs.some(b=>b.left<cv.left+X+12&&b.right>cv.left+X-12&&b.top<cv.top+Y+15&&b.bottom>cv.top+Y-15),clip:[...m.querySelectorAll('button:not(.hidden)')].some(b=>b.scrollWidth>b.clientWidth+1)}}""",[fx,fy,z])
          ok=r['vis'] and r['inn'] and not r['hit'] and not r['clip'];bad+=not ok;print(('ok  ' if ok else 'FAIL'),W,z,fx,fy,r)
          if W==390:g.screenshot(path='m_.png');S.append(cv2.imread('m_.png'))
          elif z==1:g.screenshot(path='m_.png');S.append(cv2.resize(cv2.imread('m_.png'),(780,360)))
      r=g.evaluate("""async()=>{const G=__g,s=G.state,cv=document.getElementById('hexCanvas').getBoundingClientRect(),u=s.units.find(u=>u.id===s.activeId),o=s.units.filter(x=>x!==u);s.reachable.clear();G.camera.zoom=G.camera.targetZoom=1;
        let i=0;for(const [q,r] of [[1,0],[-1,0],[2,0],[-2,0]])if(o[i]&&s.map.get((u.q+q)+','+(u.r+r))){o[i].q=u.q+q;o[i].r=u.r+r;i++}
        const c=G.unitCenter(u);G.camera.x=G.camera.targetX=-c.x;G.camera.y=G.camera.targetY=cv.height*-.38-c.y;await new Promise(r=>setTimeout(r,600));return [i,document.getElementById('commandMenu').dataset.side]}""");print('양옆이 막히고 위가 좁을 때',W,r);g.screenshot(path=f'down{W}.png')
    b.close()
finally:srv.kill()
print('pageerror' if E else '오류 없음',E[:2]);q=[cv2.resize(i,(292,570)) for i in S[:14]]
cv2.imwrite('m.png',np.vstack([np.hstack(q[:7]),np.hstack(q[7:])]));cv2.imwrite('m2.png',np.vstack([np.hstack(S[14:16]),np.hstack(S[16:18]),np.hstack(S[18:20])]))
