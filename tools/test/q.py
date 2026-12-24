import subprocess,time
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,SUMMON_DEFS,MASTER_CLASSES,spawnSummon,camera,hexDist,performAttack,focusOnTile,updateHUD,SpriteManager,openSummonMenu,nextTurn,fitOf,render};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8134','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1)
def page(b,block=False,w=390,h=700):
    c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,service_workers='block');g=c.new_page();g.E=[]
    g.on('pageerror',lambda e:g.E.append(str(e)));g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'))
    if block:g.route('**/assets/sprites/*',lambda r:r.abort())
    g.goto('http://localhost:8134/hexa-aether/');g.wait_for_timeout(1500);return g
ALL="""()=>{const g=__g,s=g.state;g.startBattle({mode:'free',mapId:'plains',size:'M',shapeId:'wild',seed:5,playerMasterId:'summoner',aiMasterId:'mage',foe:g.FOE_LEVELS.easy});s.battleId++;s.isBusy=true;s.activeId=null;const m=s.units.find(u=>u.isMaster&&u.team==='player');s.units.forEach(u=>{if(u!==m)u.hp=0});
 const T=s.tiles.filter(t=>t.terrain!=='pillar'&&!(t.q===m.q&&t.r===m.r)).sort((a,b)=>g.hexDist(a,m)-g.hexDist(b,m));let i=0;
 for(const c of g.MASTER_CLASSES.filter(c=>c.id!=='summoner')){const t=T[i++],u=g.spawnSummon(g.SUMMON_DEFS[0],i%2?'ai':'player',t.q,t.r,i%6);Object.assign(u,{isMaster:true,classId:c.id,element:'none',range:c.range||1,maxHp:40,hp:40})}
 for(const d of g.SUMMON_DEFS){const t=T[i++];g.spawnSummon(d,i%2?'ai':'player',t.q,t.r,i%6)}g.camera.zoom=1.15;g.focusOnTile(m.q,m.r);document.getElementById('modeBanner').style.display='none'}"""
ATK="""([a,b,d])=>{const g=__g,s=g.state;g.startBattle({mode:'free',mapId:'plains',size:'S',shapeId:'corridor',seed:7,playerMasterId:'summoner',aiMasterId:'mage',foe:g.FOE_LEVELS.easy});s.battleId++;s.isBusy=true;s.activeId=null;s.units.forEach(u=>u.hp=0);
 const c=s.tiles.filter(t=>t.terrain!=='pillar'&&s.tiles.filter(x=>x.terrain!=='pillar'&&g.hexDist(x,t)===1).length===6)[3];const t=s.tiles.find(t=>t.terrain!=='pillar'&&g.hexDist(t,c)===d&&t.r===c.r&&t.q>c.q);const D=i=>g.SUMMON_DEFS.find(x=>x.id===i);
 const u=g.spawnSummon(D(a)||D('gnome'),'player',c.q,c.r,0),e=g.spawnSummon(D(b),'ai',t.q,t.r,3);if(!D(a))Object.assign(u,{isMaster:true,classId:a,element:'none',range:2,knockback:false});e.hp=e.maxHp=60;g.camera.zoom=1.9;g.focusOnTile(c.q,c.r);window.__u=u;window.__e=e}"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch();g=page(b);print('이미지',g.evaluate("document.getElementById('assetCountMini').textContent"))
    g.evaluate(ALL);g.wait_for_timeout(1300);g.screenshot(path='q1.png')
    F=[]
    for a,e,d in(('golem','imp',1),('ifrit','undine',1),('undine','golem',2),('mage','harpy',2)):
        g.evaluate(ATK,[a,e,d]);g.wait_for_timeout(900)
        r=g.evaluate("""async()=>{const L=[];let on=true;const f=()=>{L.push([+(__u.lx||0).toFixed(1),+(__e.hitFlash||0).toFixed(2)]);if(on)requestAnimationFrame(f)};f();const h=__e.hp;await __g.performAttack(__u,__e);on=false;const xs=L.map(x=>x[0]);return {min:Math.min(...xs),max:Math.max(...xs),flash:Math.max(...L.map(x=>x[1])),dmg:h-__e.hp,reset:[__u.lx,__u.striking]}}""");print(a,r)
        g.evaluate(ATK,[a,e,d]);g.wait_for_timeout(900);g.evaluate("()=>{__g.performAttack(__u,__e)}")
        if d==2:g.wait_for_function("()=>__g.state.fx.some(f=>f.k==='proj'&&f.t>f.dur*.3)",polling=5);g.screenshot(path='q_p.png',clip={'x':45,'y':170,'width':300,'height':260});F.append('q_p_%s.png'%a);import shutil;shutil.move('q_p.png',F[-1])
        g.wait_for_function("()=>__e.hitFlash>.7",polling=5);g.screenshot(path=f'q_{a}.png',clip={'x':45,'y':170,'width':300,'height':260});F.append(f'q_{a}.png');g.wait_for_timeout(1500)
    g.evaluate(ALL);g.evaluate("()=>{const s=__g.state;__g.openSummonMenu('undine')}");g.wait_for_timeout(300);g.screenshot(path='q2.png');E=list(g.E)
    f=page(b,True);print('차단',f.evaluate("document.getElementById('assetCountMini').textContent"));f.evaluate(ALL);f.wait_for_timeout(1200);f.screenshot(path='q3.png');f.evaluate(ATK,['golem','imp',1]);f.evaluate("()=>__g.performAttack(__u,__e)");print('오류',E,f.E);b.close()
finally:srv.kill()
R=lambda f,s:cv2.resize(cv2.imread(f),s,interpolation=cv2.INTER_AREA)
cv2.imwrite('q.png',np.hstack([R('q1.png',(780,1400)),R('q3.png',(520,933))[:, :] if 0 else cv2.copyMakeBorder(R('q3.png',(390,700)),0,700,0,0,cv2.BORDER_CONSTANT),cv2.copyMakeBorder(R('q2.png',(390,700)),0,700,0,0,cv2.BORDER_CONSTANT)]))
W=[R(f,(480,416)) for f in F];cv2.imwrite('qf.png',np.vstack([np.hstack(W[:3]),np.hstack(W[3:6])]))
