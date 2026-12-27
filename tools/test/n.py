import subprocess,time
from playwright.sync_api import sync_playwright
src0=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace('KO_WAIT = 1300','KO_WAIT = 0')
X="state,startBattle,nextTurn,performMove,performAttack,getReachable,getZoc,findPath,forecast,skillForecast,updateHUD,selectActive,FOE_LEVELS,spawnSummon,SUMMON_DEFS,mpIncome,getEffectiveStat,rivals,SKILL_REGISTRY,skillCtx,hurt,Sfx,skillFx,getAttackRange,MASTER_CLASSES,camera,fxHit,unitCenter,processCrystalsAndUpkeep"
src=src0.replace("    // 안전한 초기화","    window.__g={"+X+"};\n    // 안전한 초기화",1)
fast=src.replace("const sleep = ms => new Promise(res => setTimeout(res, ms * slowK()));","const sleep = ms => Promise.resolve();").replace("      requestAnimationFrame(render);\n    }","    }")
srv=subprocess.Popen(['python3','-m','http.server','8125','-d','www'],stdout=-3,stderr=-3);time.sleep(1)
RULE=r"""async()=>{const g=__g,s=g.state,o={bad:[],guard:{},assist:0,assistKo:0,assistGuard:0};const rnd=a=>a[Math.floor(Math.random()*a.length)];const maps=['plains','twin_bridges','sky_spire','canyon','crystal_altar','eclipse_ruins','glacial_cave'];
let n=0,ko=0,back=0,zv=0,zmoves=0,falls=0;const D=(a,b)=>(Math.abs(a.q-b.q)+Math.abs(a.r-b.r)+Math.abs(a.q-b.q+a.r-b.r))/2;
for(let i=0;i<350;i++){g.startBattle({mode:'free',mapId:maps[i%7],size:'S',shapeId:'random',foe:g.FOE_LEVELS.easy,playerMasterId:rnd(g.MASTER_CLASSES).id,aiMasterId:rnd(g.MASTER_CLASSES).id});s.battleId++;s.isBusy=false;
 for(let k=0;k<8;k++){const t=rnd(s.tiles.filter(t=>t.terrain!=='pillar'&&!s.units.some(u=>u.hp>0&&u.q===t.q&&u.r===t.r)));g.spawnSummon(rnd(g.SUMMON_DEFS),k%2?'ai':'player',t.q,t.r,Math.floor(Math.random()*6))}
 for(const m of s.units.filter(u=>u.isMaster)){const N=s.tiles.filter(t=>D(t,m)===1&&t.terrain!=='pillar'&&!s.units.some(u=>u.hp>0&&u.q===t.q&&u.r===t.r));if(N[0])g.spawnSummon(g.SUMMON_DEFS[i%2],m.team,N[0].q,N[0].r,Math.floor(Math.random()*6));const f=s.units.find(u=>u.isMaster&&u.team!==m.team);if(N[1]&&m.team==='ai'){f.q=N[1].q;f.r=N[1].r}else if(N[1])g.spawnSummon(rnd(g.SUMMON_DEFS),'ai',N[1].q,N[1].r,0);const Q=s.tiles.filter(t=>D(t,f)===2&&t.terrain!=='pillar'&&!s.units.some(u=>u.hp>0&&u.q===t.q&&u.r===t.r));if(Q[0])g.spawnSummon(g.SUMMON_DEFS[2+i%2],m.team,Q[0].q,Q[0].r,0)}
 s.units.forEach(u=>u.hp=Math.max(1,Math.floor(u.hp*Math.random())+1));s.units.forEach(u=>u.stance=[null,'guard','counter'][Math.floor(Math.random()*3)]);s.boons={back:1,knock:1,earth:1,thorn:1};s.starved.player=Math.random()<.3;s.starved.ai=Math.random()<.3;
 for(const u of s.units.filter(u=>u.hp>0)){const z=g.getZoc(u);for(const k of g.getReachable(u).keys()){zmoves++;const p=g.findPath(s.map.get(u.q+','+u.r),s.map.get(k),u);if(!p.length||p.slice(1,-1).some(t=>z.has(t.q+','+t.r)))zv++}}
 for(const u of [...s.units]){if(u.hp<=0||s.gameOver)continue;s.activeId=null;const e=g.rivals(u.team).find(e=>D(u,e)<=g.getAttackRange(u));if(!e)continue;const before=JSON.stringify(s.units);const f=g.forecast(u,e);if(JSON.stringify(s.units)!==before)o.bad.push('mutated');const G=f.guard&&f.guard.hit?f.guard.g:null,gh=G?G.hp:0;if(f.guard)o.guard[f.guard.how]=(o.guard[f.guard.how]||0)+1;if(f.assist.length){o.assist++;o.assistKo+=f.ko;o.assistGuard+=!!(f.guard&&f.guard.hit)}const h=e.hp,a=u.hp;await g.performAttack(u,e);n++;
  const okD=f.ko?e.hp===0:h-e.hp===f.dmg, okB=u.hp===Math.max(0,a-f.back);const kd=f.kb&&f.kb.blk===G?f.kb.dmg:0,okG=!G||G.hp===Math.max(0,gh-f.gd-kd);if(!okD||!okB||!okG)o.bad.push([u.defId||u.classId,e.defId||e.classId,h,e.hp,a,u.hp,JSON.stringify(f)]);ko+=f.ko;back+=f.back>0;}}
o.attacks=n;o.ko=ko;o.back=back;o.zmoves=zmoves;o.zviol=zv;o.badn=o.bad.length;o.bad=o.bad.slice(0,4);
g.startBattle({mode:'free',mapId:'plains',size:'S',shapeId:'corridor',foe:g.FOE_LEVELS.easy});s.battleId++;s.starved.player=false;s.tiles.forEach(t=>t.owner=null);
for(let k=0;k<4;k++){const t=s.tiles.find(t=>t.terrain!=='pillar'&&!t.isCrystal&&!s.units.some(u=>u.hp>0&&u.q===t.q&&u.r===t.r));g.spawnSummon(g.SUMMON_DEFS[5],'player',t.q,t.r,0)}
s.playerMp=12;o.inc=g.mpIncome('player');g.processCrystalsAndUpkeep('player');o.r1=[s.playerMp,s.starved.player];g.processCrystalsAndUpkeep('player');o.r2=[s.playerMp,s.starved.player];o.atk=g.getEffectiveStat(s.units.find(u=>u.defId==='ifrit'),'atk');s.units.filter(u=>u.defId==='ifrit').forEach(u=>u.hp=0);g.processCrystalsAndUpkeep('player');o.r3=[s.playerMp,s.starved.player];return o}"""
def page(b,body,**k):
    c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,service_workers='block');g=c.new_page();g.errs=[]
    g.on('pageerror',lambda e:g.errs.append(str(e)));g.route('**/hexa-aether/',lambda r:r.fulfill(body=body,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8125/hexa-aether/');g.wait_for_timeout(1500);return g
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    g=page(b,fast);print(g.evaluate(RULE),g.errs)
    g=page(b,src)
    SET=r"""([el,hp])=>{const g=__g,s=g.state;g.startBattle({mode:'free',mapId:'twin_bridges',size:'S',shapeId:'corridor',seed:7,playerMasterId:'warlord',aiMasterId:'warlord',foe:g.FOE_LEVELS.easy});s.battleId++;s.isBusy=false;s.playerMp=4;
     const u=s.units.find(u=>u.team==='player'&&!u.isMaster),es=s.units.filter(u=>u.team==='ai');s.units.forEach(x=>x.oaTimer=30);
     const D=(a,b)=>(Math.abs(a.q-b.q)+Math.abs(a.r-b.r)+Math.abs(a.q-b.q+a.r-b.r))/2;const free=s.tiles.filter(t=>t.terrain!=='pillar'&&!s.units.some(x=>x.q===t.q&&x.r===t.r));
     const near=free.filter(t=>D(t,u)===1);u.hp=0;const def=g.SUMMON_DEFS.find(d=>d.element===el&&d.cost>9)||g.SUMMON_DEFS[0];const w=g.spawnSummon(def,'player',u.q,u.r,0);w.oaTimer=0;
     es.forEach((e,i)=>{if(near[i]){e.q=near[i].q;e.r=near[i].r}});if(hp)es[0].hp=hp;for(let i=0;i<2;i++){const t=free.find(t=>D(t,w)===4+i);if(t)g.spawnSummon(g.SUMMON_DEFS[1],'player',t.q,t.r,0)}
     g.camera.zoom=1.5;g.nextTurn();window.__u=w;window.__e=es[0]}"""
    g.evaluate(SET,['fire',0]);g.wait_for_timeout(900);g.screenshot(path='s1.png')
    shots=[]
    for el,hp in (('fire',0),('water',0),('earth',0),('air',3)):
        g.evaluate(SET,[el,hp]);g.wait_for_timeout(700)
        # 닿는 순간을 잡기 위해 멈춤 시간을 늘려 캡처
        g.evaluate("()=>{const g=__g;window.__h0=__e.hp;g.performAttack(__u,__e)}")
        g.wait_for_function("()=>__g.state.fx.some(f=>f.k==='flash'||f.k==='slash')||__g.state.fx.length>10||__e.hp<__h0",polling=5)
        g.wait_for_timeout(60);g.screenshot(path=f'h_{el}.png');shots.append(f'h_{el}.png')
        g.wait_for_timeout(1500)
    # 소리: 모든 효과음을 오류 없이 재생
    print(g.evaluate("""async()=>{const S=__g.Sfx;S.unlock();await S.ac.resume();const bad=[];for(const k in S.bank)for(const e of k==='hit'?['fire','water','earth','air','none']:[0])try{S.bank[k].call(S,e,true)}catch(x){bad.push(k+x)}return [S.ac.state,Object.keys(S.bank).length,bad]}"""))
    g.evaluate("document.getElementById('soundBtn').click()");print(g.inner_text('#soundBtn'),g.evaluate("localStorage.getItem('hexa_aether_sound')"),g.errs)
    b.close()
finally:srv.kill()
import cv2,numpy as np
im=[cv2.imread('s1.png')]+[cv2.imread(f) for f in shots]
cv2.imwrite('fx.png',np.hstack([cv2.resize(im[0],(585,1266))]+[np.vstack([cv2.resize(im[i][400:1300],(549,633)) for i in j]) for j in((1,2),(3,4))]))
