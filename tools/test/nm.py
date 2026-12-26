# 속성 전장 3종: 생성, 불구덩이 피해·예상, 물 이동, 바람 이동, 화면. nm.png 생성
import subprocess,time
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace('KO_WAIT = 1300','KO_WAIT = 0').replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,camera,nextTurn,spawnSummon,SUMMON_DEFS,HEX_DIRS,MAP_SHAPES,MASTER_CLASSES,generateMap,moveCost,getReachable,settings,selectActive,burnOnLava,knockbackResult,lavaHurts,startRound,forecast};\n    // 안전한 초기화",1)
fast=src.replace("const sleep = ms => new Promise(res => setTimeout(res, ms * slowK()));","const sleep = ms => Promise.resolve();").replace("      requestAnimationFrame(render);\n    }","    }")
RULE=r"""()=>{const g=__g,s=g.state,o={bad:[],share:{},reach:{}},M=['ember_crater','tidal_marsh','gale_ridge'];
for(const m of M)for(const z of ['S','M','L']){let sp=0,n=0,cut=0;for(const sh of Object.keys(g.MAP_SHAPES))for(let k=0;k<6;k++){const x=g.generateMap(m,sh,z,977*k+13),t=x.tiles;n+=t.length;sp+=t.filter(a=>a.terrain==='lava'||a.terrain==='water').length;
 const by=new Map(t.map(a=>[a.q+','+a.r,a])),ok=a=>a.terrain!=='pillar'&&a.terrain!=='lava',F=t.filter(ok),q=[F[0]],v=new Set([F[0]]);while(q.length){const a=q.pop();for(const d of g.HEX_DIRS){const b=by.get((a.q+d.q)+','+(a.r+d.r));if(b&&ok(b)&&!v.has(b)&&Math.abs(b.height-a.height)<2){v.add(b);q.push(b)}}}if(v.size<F.length*0.8)cut++}
 o.share[m+z]=[Math.round(sp/n*100)+'%','막힘',cut]}
const SH=Object.keys(g.MAP_SHAPES);const start=(m,seed)=>{g.startBattle({mode:'free',mapId:m,size:'M',shapeId:SH[seed%SH.length],seed,foe:g.FOE_LEVELS.easy,playerMasterId:'warlord',aiMasterId:'mage'});s.battleId++;s.isBusy=false;s.activeId=null};
const D=id=>g.SUMMON_DEFS.find(d=>d.id===id),free=t=>t.terrain!=='pillar'&&!s.units.some(u=>u.hp>0&&u.q===t.q&&u.r===t.r);
let burn=0,push=0;for(let i=1;i<60;i++){start('ember_crater',i);if(s.units.some(u=>g.lavaHurts(u,s.map.get(u.q+','+u.r))))o.bad.push('시작 칸 용암');
 const L=s.tiles.filter(t=>t.terrain==='lava'&&free(t));if(!L.length)continue;const t=L[i%L.length];
 for(const [id,w] of [['gnome',4],['imp',0],['harpy',0]]){const u=g.spawnSummon(D(id),'player',t.q,t.r,0),h=u.hp;g.burnOnLava(u);if(h-u.hp!==w)o.bad.push(id+(h-u.hp));else burn++;u.hp=3;g.burnOnLava(u);if(w&&u.hp!==1)o.bad.push('1남김'+u.hp);u.hp=0}
 for(const d of g.HEX_DIRS){const e=s.map.get((t.q-d.q)+','+(t.r-d.r)),a=s.map.get((t.q-2*d.q)+','+(t.r-2*d.r));if(!e||!a||!free(e)||!free(a)||t.height>e.height)continue;const A=g.spawnSummon(D('golem'),'player',a.q,a.r,0);
  for(const [id,w] of [['gnome',4],['imp',0]]){const E=g.spawnSummon(D(id),'ai',e.q,e.r,0),k=g.knockbackResult(A,E);if(k.type==='push'){push++;if(k.burn!==w)o.bad.push('밀기 '+id+k.burn)}E.hp=0}A.hp=0;break}}
o.burn=burn;o.push=push;
const avg=(m,id,fn)=>{let n=0,c=0;for(let i=1;i<30;i++){start(m,i);const T=s.tiles.filter(t=>free(t)&&fn(t));if(!T.length)continue;const t=T[Math.floor(T.length/2)],u=g.spawnSummon(D(id),'player',t.q,t.r,0);n+=[...g.getReachable(u).keys()].length;c++}return +(n/c).toFixed(1)};
const wet=t=>t.terrain==='water';o.reach={닉스_여울:avg('tidal_marsh','nix',wet),임프_여울:avg('tidal_marsh','imp',wet),노움_여울:avg('tidal_marsh','gnome',wet),하피_바람:avg('gale_ridge','harpy',()=>1),하피_평원:avg('plains','harpy',()=>1),임프_바람:avg('gale_ridge','imp',()=>1),임프_평원:avg('plains','imp',()=>1)};
start('gale_ridge',5);const w=[];for(let i=0;i<7;i++){w.push(s.wind.dir);g.startRound()}o.wind=w.join('');start('plains',5);if(s.wind)o.bad.push('평원 바람');
o.badn=o.bad.length;o.bad=o.bad.slice(0,5);return o}"""
SHOT=r"""([m,id,wet])=>{const g=__g,s=g.state;g.startBattle({mode:'free',mapId:m,size:'M',shapeId:'random',seed:7,playerMasterId:'warlord',aiMasterId:'summoner',foe:g.FOE_LEVELS.easy});s.battleId++;s.isBusy=false;const D=x=>g.SUMMON_DEFS.find(d=>d.id===x);
const T=s.tiles.filter(t=>t.terrain!=='pillar'&&!s.units.some(u=>u.hp>0&&u.q===t.q&&u.r===t.r)&&(!wet||[0,1,2,3,4,5].filter(i=>{const d=g.HEX_DIRS[i],b=s.map.get((t.q+d.q)+','+(t.r+d.r));return b&&b.terrain===wet}).length>=2)&&t.terrain!=='lava').sort((a,b)=>Math.hypot(a.q,a.r)-Math.hypot(b.q,b.r)),t=T[0];
s.units.forEach(u=>u.oaTimer=30);const u=g.spawnSummon(D(id),'player',t.q,t.r,3);u.oaTimer=0;g.camera.zoom=1.1;g.nextTurn();s.menuId=null;g.selectActive()}"""
srv=subprocess.Popen(['python3','-m','http.server','8151','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1);S=[];E=[]
def page(b,body,w=390):
    c=b.new_context(viewport={'width':w,'height':760},has_touch=True,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)))
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=body,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8151/hexa-aether/');g.wait_for_timeout(1500);return g
try:
  with sync_playwright() as p:
    b=p.chromium.launch();g=page(b,fast);r=g.evaluate(RULE);print(r);R=r['reach']
    print('ok  ' if r['badn']==0 and r['burn']>50 and r['push']>10 and R['닉스_여울']>R['임프_여울']*1.5 and R['하피_바람']>R['하피_평원']*1.15 else 'FAIL','속성 전장 규칙')
    g=page(b,src)
    for a in(['ember_crater','gnome','lava'],['tidal_marsh','nix','water'],['gale_ridge','harpy',None]):
      g.evaluate("()=>{__g.settings.guardSeen=[]}");g.evaluate(SHOT,a);g.wait_for_timeout(900);g.screenshot(path='nm_.png');S.append(cv2.imread('nm_.png'));g.wait_for_timeout(4500);g.screenshot(path='nm_.png');S.append(cv2.imread('nm_.png'))
    b.close()
finally:srv.kill()
print('pageerror' if E else '오류 없음',E[:2]);cv2.imwrite('nm.png',np.hstack(S))
