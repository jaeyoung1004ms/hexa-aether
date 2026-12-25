# 세력 막대와 호위: 실제 화면에서 다섯 상황의 예상 표시·공격 순간. gd.png 생성
import subprocess,time
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,camera,nextTurn,spawnSummon,SUMMON_DEFS,HEX_DIRS,performAttack,forecast,getDirIndex,updateHUD,showUnitInfo,powerState,selectActive,focusOnTile};\n    // 안전한 초기화",1)
SET=r"""([who,face])=>{const g=__g,s=g.state;for(let seed=5;seed<60;seed++){g.startBattle({mode:'free',mapId:'plains',size:'S',shapeId:'wild',seed,playerMasterId:who,aiMasterId:'summoner',foe:g.FOE_LEVELS.easy});s.battleId++;s.isBusy=false;s.units.forEach(u=>{if(!u.isMaster)u.hp=0;u.oaTimer=30});
const m=s.units.find(u=>u.isMaster&&u.team==='ai'),p=s.units.find(u=>u.isMaster&&u.team==='player');const ok=(q,r)=>{const t=s.map.get(q+','+r);return t&&t.terrain!=='pillar'&&t.terrain!=='water'};
const c=s.tiles.find(t=>ok(t.q,t.r)&&[0,1,2].every(k=>ok(t.q+g.HEX_DIRS[k].q,t.r+g.HEX_DIRS[k].r))&&[3,4].every(k=>ok(t.q+g.HEX_DIRS[k].q,t.r+g.HEX_DIRS[k].r)));
if(!c)continue;m.q=c.q;m.r=c.r;p.q=c.q+g.HEX_DIRS[3].q;p.r=c.r+g.HEX_DIRS[3].r;const G=g.spawnSummon(g.SUMMON_DEFS[1],'ai',c.q+g.HEX_DIRS[1].q,c.r+g.HEX_DIRS[1].r,0);G.facing=face==='back'?(g.getDirIndex(G,p)+3)%6:g.getDirIndex(G,p);m.facing=g.getDirIndex(m,p);G.oaTimer=30;p.oaTimer=0;g.camera.zoom=1.5;g.nextTurn();window.__p=p;window.__m=m;window.__k=G;const f=g.forecast(p,m);return [f.guard&&f.guard.how,f.dmg,f.gd,g.powerState().pct]}}"""
srv=subprocess.Popen(['python3','-m','http.server','8146','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1);S=[];E=[]
def shot():g.screenshot(path='gd_.png');S.append(cv2.imread('gd_.png'))
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':760},has_touch=True,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)))
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8146/hexa-aether/');g.wait_for_timeout(1500)
    for who,face in(('ranger',''),('assassin',''),('warlord',''),('mage',''),('thief','back')):
      r=g.evaluate(SET,[who,face]);g.wait_for_timeout(1900);shot()
      if who=='ranger':g.tap('#powerBar');g.wait_for_timeout(300);shot();g.tap('#powerPanel')
      h=g.evaluate("[__m.hp,__k.hp]");g.evaluate("()=>{window.__d=false;__g.performAttack(__p,__m).then(()=>window.__d=true)}")
      if who in('ranger','warlord'):g.wait_for_timeout(620);shot()
      g.wait_for_function("window.__d");print(who,r,'체력',h,'→',g.evaluate("[__m.hp,__k.hp]"),'막대',g.inner_text('#powerL'),'설명',g.inner_text('#eventBanner')[:12].replace(chr(10),' '))
    # 협공: 닉스가 뒤에서 돕고, 호위가 막아도 협공은 뚫음
    print('협공',g.evaluate(SET,['ranger','']),g.evaluate("()=>{const g=__g,s=g.state,p=__p,m=__m;const D=(a,b)=>(Math.abs(a.q-b.q)+Math.abs(a.r-b.r)+Math.abs(a.q-b.q+a.r-b.r))/2;const t=s.tiles.find(t=>D(t,m)===2&&t.terrain!=='pillar'&&!s.units.some(u=>u.hp>0&&u.q===t.q&&u.r===t.r)&&D(t,p)===1)||s.tiles.find(t=>D(t,m)===2&&t.terrain!=='pillar'&&!s.units.some(u=>u.hp>0&&u.q===t.q&&u.r===t.r));const n=g.spawnSummon(g.SUMMON_DEFS[2],'player',t.q,t.r,0);n.oaTimer=30;g.selectActive();const f=g.forecast(p,m);return [f.dmg,f.assist.length,f.guard.how]}"))
    g.wait_for_timeout(1900);shot();h=g.evaluate("__m.hp");g.evaluate("()=>{window.__d=false;__g.performAttack(__p,__m).then(()=>window.__d=true)}");g.wait_for_function("__g.state.fx.some(f=>f.k==='magic')",polling=5);g.wait_for_timeout(120);shot();g.wait_for_function("window.__d");print('협공 결과',h,'→',g.evaluate("__m.hp"))
    print('한 번만',g.evaluate(SET,['thief','']),g.evaluate("()=>{__k.guardTurn=__g.state.turn;return __g.forecast(__p,__m).guard}"))
    b.close()
finally:srv.kill()
print('pageerror' if E else '오류 없음',E[:2]);cv2.imwrite('gd.png',np.vstack([np.hstack(S[:4]),np.hstack(S[4:8])]));cv2.imwrite('as.png',np.hstack(S[-2:]))
