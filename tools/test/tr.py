# 고지 사격·물의 힘: 능력치와 표시. tr.png 생성
import subprocess,time
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,camera,nextTurn,spawnSummon,SUMMON_DEFS,getAttackRange,getEffectiveStat,moveCost,getReachable,performMove,selectActive,showUnitInfo,settings,focusOnTile};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8149','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1);S=[];E=[]
JS=r"""async([who,kind])=>{const g=__g,s=g.state;g.settings.guardSeen=[];for(let seed=1;seed<80;seed++){g.startBattle({mode:'free',mapId:'plains',size:'S',shapeId:'round',seed,playerMasterId:who==='nix'?'warlord':who,aiMasterId:'warlord',foe:g.FOE_LEVELS.easy});
 const ok=t=>t.terrain!=='pillar'&&!s.units.some(u=>u.hp>0&&u.q===t.q&&u.r===t.r),good=t=>ok(t)&&(kind==='water'?t.terrain==='water':t.height>=2);let u=s.units.find(u=>u.isMaster&&u.team==='player');const D=(a,b)=>(Math.abs(a.q-b.q)+Math.abs(a.r-b.r)+Math.abs(a.q-b.q+a.r-b.r))/2;
 const T=s.tiles.find(t=>good(t)&&s.tiles.some(x=>D(x,t)===2&&ok(x)&&!good(x)&&x.terrain!=='water'));if(!T)continue;const F=s.tiles.find(x=>D(x,T)===2&&ok(x)&&!good(x)&&x.terrain!=='water');s.battleId++;s.isBusy=false;
 if(who==='nix')u=g.spawnSummon(g.SUMMON_DEFS[2],'player',F.q,F.r,0);else{u.q=F.q;u.r=F.r}s.units.forEach(x=>x.oaTimer=30);u.oaTimer=0;g.camera.zoom=1.4;g.nextTurn();s.menuId=null;g.selectActive();if(![...g.getReachable(u).keys()].includes(T.q+','+T.r))continue;window.__u=u;window.__T=T;return ['전',g.getAttackRange(u),g.getEffectiveStat(u,'atk'),g.getEffectiveStat(u,'def')]}}"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':760},has_touch=True,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)))
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8149/hexa-aether/');g.wait_for_timeout(1500)
    for who,k,want in(('nix','water',(2,2,1)),('mage','high',(3,0,0)),('ranger','high',(3,2,0))):
      a=g.evaluate(JS,[who,k]);g.wait_for_timeout(1800);g.screenshot(path='tr_.png');S.append(cv2.imread('tr_.png'))
      z=g.evaluate("async()=>{const g=__g;await g.performMove(__u,__T);return [g.getAttackRange(__u),g.getEffectiveStat(__u,'atk'),g.getEffectiveStat(__u,'def')]}");g.wait_for_timeout(250);g.screenshot(path='tr_.png');S.append(cv2.imread('tr_.png'))
      ok=a and z[0]==want[0] and z[1]-a[2]==want[1] and z[2]-a[3]==want[2];print('ok  ' if ok else 'FAIL',who,k,a,'→',z)
    b.close()
finally:srv.kill()
print('pageerror' if E else '오류 없음',E[:2]);cv2.imwrite('tr.png',np.hstack(S))
