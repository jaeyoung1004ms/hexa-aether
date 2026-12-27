# 끝맺는 자세(방어·반격): 버튼, 예상=실제, 늦어지는 차례, 다음 차례에 풀림, 자동 종료 멈춤, AI도 사용
import subprocess,time
from playwright.sync_api import sync_playwright
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read()
A="    // 안전한 초기화";assert A in src
src=src.replace(A,"    window.__g={state,startBattle,nextTurn,performAttack,forecast,updateHUD,selectActive,FOE_LEVELS,STANCES,turnDelay,turnsUntil,previewTurnOrder,isTurnSpent,inReach,autoEnd,camera,settings,focusOnTile,playUnit,finishTurn};\n"+A,1)
srv=subprocess.Popen(['python3','-m','http.server','8171','-d','www'],stdout=-3,stderr=-3);time.sleep(1)
bad=0
def ck(n,v,x=''):
    global bad
    print('ok  ' if v else 'FAIL',n,x);bad+=not v
SET="""([cls])=>{const g=__g,s=g.state;g.settings.guardSeen=['stance'];g.startBattle({mode:'free',mapId:'plains',size:'S',shapeId:'corridor',seed:7,playerMasterId:cls,aiMasterId:'thief',foe:g.FOE_LEVELS.easy});s.battleId++;s.isBusy=false;
 const D=(a,b)=>(Math.abs(a.q-b.q)+Math.abs(a.r-b.r)+Math.abs(a.q-b.q+a.r-b.r))/2,m=s.units.find(u=>u.team==='player'&&u.isMaster),e=s.units.find(u=>u.team==='ai'&&u.isMaster);s.units=[m,e];
 const t=s.tiles.find(t=>D(t,m)===1&&t.terrain==='plain'&&t.height===s.map.get(m.q+','+m.r).height)||s.tiles.find(t=>D(t,m)===1&&t.terrain!=='pillar');e.q=t.q;e.r=t.r;m.oaTimer=0;e.oaTimer=20;s.playerMp=0;s.dlgQueue=[];document.getElementById('dialogueOverlay').classList.add('hidden');window.__m=m;window.__e=e;g.nextTurn();s.battleId++;g.camera.zoom=1.3;g.focusOnTile(m.q,m.r);g.updateHUD()}"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':375,'height':740},device_scale_factor=2,service_workers='block',has_touch=True);g=c.new_page();errs=[]
    g.on('pageerror',lambda e:errs.append(str(e)));g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8171/hexa-aether/');g.wait_for_timeout(1200)
    g.evaluate(SET,['paladin']);g.wait_for_timeout(500);g.screenshot(path='sg1.png')
    ck('공격 전에는 자세 버튼이 보임',g.is_visible('#stanceBar'),g.inner_text('footer').replace('\n',' '))
    w=g.evaluate("()=>[...document.querySelectorAll('footer button')].filter(b=>b.offsetParent).map(b=>{const r=b.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height),r.right<=innerWidth,b.scrollWidth<=b.clientWidth+1]})");ck('버튼 크기와 화면 안',all(x[2] and x[3] and x[1]>=44 for x in w),w)
    r=g.evaluate("()=>{const g=__g,f=k=>{__m.stance=k;const r=g.forecast(__e,__m);__m.stance=null;return [r.dmg,r.back]};return {n:f(null),g:f('guard'),c:f('counter')}}")
    ck('기본은 반격 없음, 방어는 피해 40%, 반격은 되갚음',r['n'][1]==0 and r['g'][1]==0 and r['g'][0]==max(1,round(r['n'][0]*.4)) and r['c'][1]>0 and r['c'][0]==r['n'][0],r)
    n=g.evaluate("()=>[__g.turnsUntil(__m,.6),__g.turnsUntil(__m,1.1)]");ck('자세를 잡으면 더 늦음',n[1]>=n[0],n)
    ck('맞을 자리면 자동 종료가 기다림',g.evaluate("()=>{__m.hasMoved=true;__g.updateHUD();const x=__g.autoEnd.timer;__m.hasMoved=false;return x===0}"))
    g.evaluate("()=>{__e.oaTimer=9999;window.__d=__g.turnDelay(__m,1.1)}")
    g.tap('.stance-btn[data-stance=counter]');g.wait_for_timeout(60)
    s=g.evaluate("()=>[__m.stance,__g.state.stats.counters]");ck('반격 버튼으로 차례를 마침',s[1]==1,s)
    g.evaluate(SET,['paladin']);g.wait_for_timeout(200)
    r=g.evaluate("async()=>{const g=__g;__m.stance='counter';__g.state.activeId=__e.id;__g.state.currentTeam='ai';const f=g.forecast(__e,__m),a=__e.hp,h=__m.hp;await g.performAttack(__e,__m);return [f.dmg,h-__m.hp,f.back,a-__e.hp]}");ck('반격 예상=실제',r[0]==r[1] and r[2]==r[3]>0,r)
    g.evaluate(SET,['paladin']);g.wait_for_timeout(200)
    g.evaluate("()=>{__e.stance='counter';__m.stance='guard';__g.updateHUD()}");g.wait_for_timeout(500);g.screenshot(path='sg2.png')
    ck('다음 내 차례에 자세가 풀림',g.evaluate("()=>{const s=__g.state;s.activeId=null;__m.oaTimer=0;__e.oaTimer=50;__g.nextTurn();return __m.stance===null&&s.activeId===__m.id}"))
    ck('공격하면 자세 버튼이 사라짐',g.evaluate("()=>{__m.hasActed=true;__g.updateHUD();return document.getElementById('stanceBar').classList.contains('hidden')}"))
    ck('AI도 자세를 씀',g.evaluate("""async()=>{const g=__g,s=g.state;let n=0;__m.atk=14;s.aiMp=0;for(let i=0;i<12&&!n;i++){__e.stance=null;s.activeId=__e.id;__e.hasMoved=true;__e.hasActed=false;__e.hp=__e.maxHp-i;__m.hp=__m.maxHp;const D=s.tiles.find(t=>t.terrain!=='pillar'&&(Math.abs(t.q-__m.q)+Math.abs(t.r-__m.r)+Math.abs(t.q-__m.q+t.r-__m.r))/2===2);__e.q=D.q;__e.r=D.r;await g.playUnit(__e,true,()=>false);n+=!!__e.nextStance}return n>0}"""))
    ck('오류 없음',not errs,errs[:2]);b.close()
finally:srv.kill()
raise SystemExit(bad>0)
