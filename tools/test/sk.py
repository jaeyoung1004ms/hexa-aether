# 고유 스킬 8종: 첫 차례에 스킬 버튼이 보이는지, 눌러서 실제로 쓰이는지 확인. sk.png 생성
import subprocess,time
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,camera,unitCenter,nextTurn,hexToPixel,updateHUD,SKILL_REGISTRY,hexDist};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8142','-d','www'],stdout=-3,stderr=-3);time.sleep(1);S=[];E=[];bad=0
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':760},has_touch=True,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)))
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8142/hexa-aether/');g.wait_for_timeout(1500)
    for w in('warlord','summoner','thief','paladin','mage','ranger','assassin','eclipse'):
      start=g.evaluate("""(w)=>{const g=__g;g.startBattle({mode:'free',mapId:'plains',size:'S',shapeId:'wild',seed:5,playerMasterId:w,aiMasterId:'mage',foe:g.FOE_LEVELS.easy});const s=g.state,mp=s.playerMp;s.battleId++;s.isBusy=false;s.units.forEach(u=>u.oaTimer=30);const u=s.units.find(u=>u.isMaster&&u.team==='player'),e=s.units.find(u=>u.isMaster&&u.team==='ai');u.oaTimer=0;u.hp=Math.min(u.hp,u.maxHp-8);
        const D=[[1,0],[0,1],[-1,1],[-1,0],[0,-1],[1,-1]];for(const [q,r] of D){const t=s.map.get((u.q+q)+','+(u.r+r));if(t&&t.terrain!=='pillar'&&!s.units.some(x=>x.hp>0&&x.q===t.q&&x.r===t.r)&&D.some(([a,b])=>{const n=s.map.get((t.q+a)+','+(t.r+b));return n&&n.terrain!=='pillar'&&!s.units.some(x=>x.hp>0&&x.q===n.q&&x.r===n.r)})){e.q=t.q;e.r=t.r;e.hp=e.maxHp=60;break}}g.nextTurn();return mp}""",w)
      g.wait_for_timeout(1100);vis=g.is_visible('#skillBtn');dis=vis and g.is_disabled('#skillBtn');txt=g.inner_text('#skillBtn') if vis else ''
      if dis:g.evaluate("__g.state.playerMp=20;__g.updateHUD()")
      g.screenshot(path='sk_.png');A=cv2.imread('sk_.png')
      snap="()=>{const s=__g.state,u=s.units.find(u=>u.isMaster&&u.team==='player');return JSON.stringify([s.playerMp,u.cooldowns,s.dayPhase])}"
      a=g.evaluate(snap);g.tap('#skillBtn');g.wait_for_timeout(120)
      tg=g.evaluate("""()=>{const G=__g,s=G.state;if(!s.skillTargeting)return null;const sk=G.SKILL_REGISTRY[s.skillTargeting],u=s.units.find(u=>u.id===s.activeId),e=s.units.find(u=>u.isMaster&&u.team==='ai');let t=sk.targetType==='ally'?u:e;if(sk.targetType==='tile')t=s.tiles.find(t=>t.terrain!=='pillar'&&G.hexDist(t,u)===2&&!s.units.some(x=>x.hp>0&&x.q===t.q&&x.r===t.r));const h=s.map.get(t.q+','+t.r).height,p=G.hexToPixel(t.q,t.r,h),c=document.getElementById('hexCanvas').getBoundingClientRect(),z=G.camera.zoom;return [c.left+c.width/2+G.camera.x+p.x*z,c.top+c.height/2+G.camera.y+p.y*z]}""")
      if tg:g.touchscreen.tap(*tg)
      g.wait_for_timeout(450);g.screenshot(path='sk_.png');B=cv2.imread('sk_.png');g.wait_for_timeout(1500);z=g.evaluate(snap)
      ok=vis and a!=z and not g.evaluate("[...document.querySelectorAll('#skillBtn,#skillBtn div')].some(b=>b.scrollWidth>b.clientWidth+1)");bad+=not ok;S.append(np.vstack([A,B]));print('ok  ' if ok else 'FAIL',w,'시작MP',start,'첫 차례 비활성' if dis else '사용 가능',repr(txt),'대상선택' if tg else '즉시',a,'→',z)
    b.close()
finally:srv.kill()
print('pageerror' if E else '오류 없음',E[:2]);cv2.imwrite('sk.png',cv2.resize(np.hstack(S),(2080,1013),interpolation=cv2.INTER_AREA))
