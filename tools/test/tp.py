# 무너뜨리기: 맵별 기둥 수·대칭·길, 예상=실제, 길 열림, 연쇄, 화면. tp.png 생성
import subprocess,time
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace('KO_WAIT = 1300','KO_WAIT = 0').replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,camera,nextTurn,spawnSummon,SUMMON_DEFS,HEX_DIRS,MAP_SHAPES,MASTER_CLASSES,generateMap,toppleOptions,toppleLine,topple,moveCost,hexToPixel,getReachable,settings,selectActive,hexKey,focusOnTile};\n    // 안전한 초기화",1)
fast=src.replace("const sleep = ms => new Promise(res => setTimeout(res, ms * slowK()));","const sleep = ms => Promise.resolve();").replace("      requestAnimationFrame(render);\n    }","    }")
RULE=r"""async()=>{const g=__g,s=g.state,o={pillars:{},bad:[],n:0,hits:0,chain:0,open:0};const rnd=a=>a[Math.floor(Math.random()*a.length)];const M=['plains','twin_bridges','sky_spire','canyon','crystal_altar','eclipse_ruins','glacial_cave'];
for(const m of M)for(const z of ['S','M','L']){let sum=0,min=99;for(const sh of Object.keys(g.MAP_SHAPES))for(let k=0;k<2;k++){const t=g.generateMap(m,sh,z,1000*k+77).tiles,by=new Map(t.map(x=>[x.q+','+x.r,x]));const c=t.filter(x=>x.terrain==='pillar'&&[0,1,2].some(i=>{const d=g.HEX_DIRS[i],a=by.get((x.q+d.q)+','+(x.r+d.r)),b=by.get((x.q-d.q)+','+(x.r-d.r));return a&&b&&a.terrain!=='pillar'&&b.terrain!=='pillar'})).length;sum+=c;min=Math.min(min,c)}o.pillars[m+z]=[+(sum/Object.keys(g.MAP_SHAPES).length/2).toFixed(1),min]}
for(let i=0;i<400;i++){g.startBattle({mode:'free',mapId:M[i%7],size:'S',shapeId:'random',foe:g.FOE_LEVELS.easy,playerMasterId:rnd(g.MASTER_CLASSES).id,aiMasterId:rnd(g.MASTER_CLASSES).id});s.battleId++;s.isBusy=false;s.activeId=null;
 const P=s.tiles.filter(t=>t.terrain==='pillar');if(!P.length)continue;for(let k=0;k<4;k++){const p=rnd(P),d=rnd(g.HEX_DIRS),t=s.map.get((p.q+d.q)+','+(p.r+d.r));if(t&&t.terrain!=='pillar'&&!s.units.some(u=>u.hp>0&&u.q===t.q&&u.r===t.r))g.spawnSummon(rnd(g.SUMMON_DEFS.filter(d=>d.range===1)),k%2?'ai':'player',t.q,t.r,0)}
 for(const u of [...s.units]){if(u.hp<=0||s.gameOver)continue;const op=g.toppleOptions(u)[0];if(!op)continue;const w=op.hits.map(h=>[h.e,h.e.hp,h.dmg,h.ko]);await g.topple(u,op.p);o.n++;o.hits+=w.length;o.chain+=op.fallen.length>1;
  if(w.some(([e,hp,d,ko])=>hp-e.hp!==d||ko!==(e.hp===0))||!u.hasActed||u.lx)o.bad.push('피해');const f=op.fallen[0],a=s.map.get(u.q+','+u.r);if(f.terrain==='pillar'||Math.abs(f.height-a.height)>1||!isFinite(g.moveCost(a,f,u)))o.bad.push('길');else o.open++}}
o.badn=o.bad.length;o.bad=o.bad.slice(0,3);return o}"""
SET=r"""([m,chain])=>{const g=__g,s=g.state;g.settings.guardSeen=[];for(let seed=1;seed<200;seed++){g.startBattle({mode:'free',mapId:m,size:'S',shapeId:'round',seed,playerMasterId:'warlord',aiMasterId:'summoner',foe:g.FOE_LEVELS.easy});const at=(q,r)=>s.map.get(q+','+r);
 for(const p of s.tiles.filter(t=>t.terrain==='pillar'))for(const i of [0,5,1]){const d=g.HEX_DIRS[i],a=at(p.q-d.q,p.r-d.r),b=at(p.q+d.q,p.r+d.r),c=at(p.q+2*d.q,p.r+2*d.r),e=at(p.q+3*d.q,p.r+3*d.r);if([a,b,c,e].some(x=>!x||x.terrain==='pillar'))continue;
  s.battleId++;s.isBusy=false;s.units.forEach(u=>{if(!u.isMaster)u.hp=0;u.oaTimer=30});const P=s.units.find(u=>u.isMaster&&u.team==='player'),A=s.units.find(u=>u.isMaster&&u.team==='ai');P.q=a.q;P.r=a.r;let t1=b,t2=c;if(chain){b.terrain='pillar';b.isCrystal=false;t1=c;t2=e}A.q=t1.q;A.r=t1.r;const G=g.spawnSummon(g.SUMMON_DEFS[1],'ai',t2.q,t2.r,3);G.oaTimer=30;P.oaTimer=0;g.camera.zoom=1.4;g.nextTurn();s.menuId=null;g.selectActive();window.__p=P;window.__c=p;window.__A=A;window.__G=G;return g.toppleOptions(P).length}}}"""
srv=subprocess.Popen(['python3','-m','http.server','8147','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1);S=[];E=[]
def page(b,body):
    c=b.new_context(viewport={'width':390,'height':760},has_touch=True,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)))
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=body,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8147/hexa-aether/');g.wait_for_timeout(1500);return g
try:
  with sync_playwright() as p:
    b=p.chromium.launch();g=page(b,fast);r=g.evaluate(RULE);print(r);print('ok  ' if r['badn']==0 and r['n']>100 else 'FAIL','무너뜨리기 규칙')
    g=page(b,src)
    def shot():g.screenshot(path='tp_.png');S.append(cv2.imread('tp_.png'))
    for m,ch in(('plains',0),('sky_spire',1),('glacial_cave',0),('eclipse_ruins',0)):
      g.evaluate(SET,[m,ch]);g.wait_for_timeout(1900);shot()
      xy=g.evaluate("()=>{const q=__g.hexToPixel(__c.q,__c.r,__c.height),r=document.getElementById('hexCanvas').getBoundingClientRect(),z=__g.camera.zoom;return [r.left+r.width/2+__g.camera.x+q.x*z,r.top+r.height/2+__g.camera.y+q.y*z]}")
      g.touchscreen.tap(*xy);g.wait_for_timeout(300);shot();h=g.evaluate("[__A.hp,__G.hp]")
      g.tap('#toppleBtn') if m!='canyon' and g.is_visible('#toppleBtn') else print('FAIL 버튼 없음',m)
      g.wait_for_timeout(470);shot();g.wait_for_timeout(560);shot();g.wait_for_timeout(1500);print(m,'연쇄' if ch else '',h,'→',g.evaluate("[__A.hp,__G.hp]"),'방향 선택',g.is_visible('#facingBar'))
    b.close()
finally:srv.kill()
print('pageerror' if E else '오류 없음',E[:2]);cv2.imwrite('tp.png',np.vstack([np.hstack(S[:8]),np.hstack(S[8:16])]))
