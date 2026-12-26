# 공격할 수 있는 적 표시: 지금 닿는 적과 이동하면 닿는 적이 실제 규칙과 같은지, 적 누르면 칸 표시, 마법은 곧게. tg.png 생성
import subprocess,time
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace("    // 안전한 초기화","    window.__g={state,startBattle,camera,hexDist,getAttackRange,selectActive,handleTap,unitCenter,hexToPixel,spawnSummon,SUMMON_DEFS,FOE_LEVELS,performAttack,performMove};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8163','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1);S=[];E=[]
def chk(n,v,x=''):print('ok  ' if v else 'FAIL',n,x)
SET="""([who,seed])=>{const g=__g,s=g.state;g.startBattle({mode:'free',mapId:'plains',size:'S',shapeId:'round',seed,playerMasterId:who,aiMasterId:'warlord',foe:g.FOE_LEVELS.easy});s.battleId++;s.isBusy=false;s.gameOver=false;document.getElementById('hubModal').classList.add('hidden');document.getElementById('dialogueOverlay').classList.add('hidden');
 const P=s.units.find(u=>u.isMaster&&u.team==='player'),A=s.units.find(u=>u.isMaster&&u.team==='ai'),free=t=>t.terrain!=='pillar'&&!s.units.some(u=>u.hp>0&&u.q===t.q&&u.r===t.r);P.hasMoved=P.hasActed=false;s.currentTeam='player';s.activeId=P.id;s.menuId=null;s.undo=null;
 const R=g.getAttackRange(P),mid=s.tiles.filter(free).sort((a,b)=>Math.hypot(a.q,a.r)-Math.hypot(b.q,b.r))[0];P.q=mid.q;P.r=mid.r;const at=(a,b)=>s.tiles.filter(t=>free(t)&&g.hexDist(P,t)>=a&&g.hexDist(P,t)<=b);
 const n=at(R,R)[1]||at(1,R)[0];A.q=n.q;A.r=n.r;const f=at(R+2,R+2);[f[0],f[Math.floor(f.length/2)]].forEach((t,i)=>t&&free(t)&&g.spawnSummon(g.SUMMON_DEFS[i],'ai',t.q,t.r,1));const far=s.tiles.filter(free).sort((a,b)=>g.hexDist(P,b)-g.hexDist(P,a))[0];g.spawnSummon(g.SUMMON_DEFS[2],'ai',far.q,far.r,1);
 g.camera.x=g.camera.targetX=0;g.camera.y=g.camera.targetY=0;g.selectActive();window.__P=P;window.__A=A;
 const bad=[];for(const e of s.units.filter(u=>u.team==='ai'&&u.hp>0)){const now=g.hexDist(P,e)<=g.getAttackRange(P),K=[...s.reachable.keys()].filter(k=>{const t=s.map.get(k);return!(t.q===P.q&&t.r===P.r)&&g.hexDist(t,e)<=g.getAttackRange({...P,q:t.q,r:t.r})});if(now!==s.attackable.has(e.id))bad.push('지금');if(!now&&(K.length>0)!==s.strike.has(e.id))bad.push('이동');if(!now&&K.length&&K.length!==s.strike.get(e.id).size)bad.push('칸')}
 return {bad,now:s.attackable.size,later:s.strike.size}}"""
XY="id=>{const g=__g,e=g.state.units.find(u=>u.id===id),c=g.unitCenter(e),r=document.getElementById('hexCanvas').getBoundingClientRect(),z=g.camera.zoom;return [r.left+r.width/2+g.camera.x+c.x*z,r.top+r.height/2+g.camera.y+c.y*z]}"
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':760},has_touch=True,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)));g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8163/hexa-aether/');g.wait_for_timeout(1500)
    def shot():g.screenshot(path='tg_.png');S.append(cv2.imread('tg_.png'))
    bad=[];n=l=0
    for w in('summoner','mage','eclipse','warlord','ranger'):
        for sd in range(1,9):
            r=g.evaluate(SET,[w,sd]);bad+=r['bad'];n+=r['now'];l+=r['later']
    chk('표시 = 실제 규칙',not bad and n>30 and l>30,(n,l,bad[:4]))
    for sd in range(3,40): # 전투 시작에 무작위가 섞여, 닿을 적이 있는 판을 고름
        if (r:=g.evaluate(SET,['mage',sd]))['later'] and r['now'] and g.evaluate("(()=>{const i=[...__g.state.strike.keys()][0],[x,y]=("+XY+")(i);return x>40&&x<350&&y>150&&y<350})()"):break
    g.wait_for_timeout(1800);shot();i=g.evaluate("[...__g.state.strike.keys()][0]");g.touchscreen.tap(*g.evaluate(XY,i));g.wait_for_timeout(500);shot()
    chk('적을 누르면 칠 수 있는 칸',g.evaluate("__g.state.aimId")==i and g.evaluate("__g.state.selectedId===__g.state.activeId&&__g.state.reachable.size>0"))
    g.touchscreen.tap(*g.evaluate(XY,i));g.wait_for_timeout(300);chk('한 번 더 누르면 정보',g.evaluate("__g.state.aimId")is None and g.is_visible('#infoCard'));g.touchscreen.tap(*g.evaluate(XY,i));g.wait_for_timeout(200)
    k=g.evaluate("[...__g.state.strike.get(__g.state.aimId)][0]");g.evaluate("k=>{__g.performMove(__P,__g.state.map.get(k))}",k);g.wait_for_timeout(1800);chk('그 칸으로 가면 닿음',g.evaluate("i=>__g.state.attackable.has(i)&&__g.state.aimId===null",i));shot()
    for w in('mage','eclipse','summoner'):
        g.evaluate(SET,[w,3]);g.wait_for_timeout(300);g.evaluate("()=>{window.__f=[];const t=setInterval(()=>{__g.state.fx.filter(f=>f.k==='magic').forEach(f=>__f.push([f.kind,f.arc||0]))},10);setTimeout(()=>clearInterval(t),1500);__g.performAttack(__P,__A)}")
        for _ in range(40):
            if g.evaluate("__g.state.fx.some(f=>f.k==='magic'&&f.t>0.08)"):break
            g.wait_for_timeout(15)
        shot();g.wait_for_timeout(1600);F=g.evaluate("__f");chk(w+' 곧게',F and all(x[1]==0 for x in F))
    chk('오류 없음',not E,E[:3]);cv2.imwrite('tg.png',np.hstack(S))
finally:srv.terminate()
