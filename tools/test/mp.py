# MP 줄과 미니맵: 숫자·수입·부를 수 있는 정령, 자세히 보기, 두 번 톡톡 회전, 좌우 위치
import subprocess,time
from playwright.sync_api import sync_playwright
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read();A="    // 안전한 초기화"
src=src.replace(A,"    window.__g={state,startBattle,updateHUD,nextTurn,mpIncome,camera,settings,focusOnTile,CAMPAIGN_STAGES,stageBattle,startRound,hexToPixel,meta,rot:()=>viewRot,bark};\n"+A,1)
srv=subprocess.Popen(['python3','-m','http.server','8186','-d','www'],stdout=-3,stderr=-3);time.sleep(1);bad=0
def ck(n,v,x=''):
    global bad
    print('ok  ' if v else 'FAIL',n,x);bad+=not v
SET="""i=>{const g=__g,s=g.state;g.meta.cleared=g.CAMPAIGN_STAGES.slice(0,i).map(x=>x.id);g.settings.guardSeen=['stance','call','block','afloat'];document.getElementById('hubModal').classList.add('hidden');g.startBattle({...g.stageBattle(g.CAMPAIGN_STAGES[i]),playerMasterId:'summoner',seed:8});s.battleId++;document.getElementById('dialogueOverlay').classList.add('hidden');s.dlgQueue=[];s.isBusy=false;const m=s.units.find(u=>u.team==='player'&&u.isMaster);s.units.forEach(u=>u.oaTimer=30);m.oaTimer=0;s.activeId=null;g.nextTurn();s.battleId++;s.isBusy=false;g.focusOnTile(m.q,m.r);g.updateHUD()}"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_context(viewport={'width':375,'height':667},device_scale_factor=2,service_workers='block',has_touch=True).new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)))
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8186/hexa-aether/');g.wait_for_timeout(1200)
    g.evaluate(SET,0);g.wait_for_timeout(2500);g.screenshot(path='mp0.png')
    r=g.evaluate("()=>[__g.state.playerMp,__g.mpIncome('player'),document.getElementById('mpNum').textContent,document.getElementById('mpInc').textContent,[...document.querySelectorAll('#mpBuy button')].map(b=>[parseInt(b.textContent),b.className==='can',b.getBoundingClientRect().right<=innerWidth])]")
    ck('MP와 수입이 맞음',r[2]==f'MP{r[0]}' and r[3].startswith(('+' if r[1]>=0 else '')+str(r[1])),r[:4]);ck('부를 수 있는 정령만 불이 켜짐',len(r[4])>=5 and all(c==(x<=r[0]) and o for x,c,o in r[4]),r[4])
    ck('줄이 겹치지 않음',g.evaluate("document.getElementById('mpInfo').getBoundingClientRect().right<=document.querySelector('#mpBuy').getBoundingClientRect().left"))
    g.tap('#mpInfo');g.wait_for_timeout(200);ck('누르면 내역',g.is_visible('#mpPanel') and '유지비' in g.inner_text('#mpPanel'));g.screenshot(path='mp1.png');g.tap('#mpPanel');ck('다시 누르면 닫힘',not g.is_visible('#mpPanel'))
    g.evaluate("()=>{const s=__g.state,m=s.units.find(u=>u.team==='player'&&u.isMaster);s.tiles.filter(t=>t.isCrystal).sort((a,b)=>Math.hypot(a.q-m.q,a.r-m.r)-Math.hypot(b.q-m.q,b.r-m.r)).slice(0,3).forEach(t=>t.owner='player');s.playerMp=4;__g.updateHUD()}");i0=g.evaluate("__g.mpIncome('player')")
    g.evaluate("()=>{__g.startRound();__g.updateHUD()}");n=g.evaluate("[document.querySelectorAll('.mp-fly').length,__g.state.playerMp]");g.wait_for_timeout(420);g.screenshot(path='mp2.png');ck('마정석에서 MP가 날아옴',n==[3,4+i0],n);g.wait_for_timeout(1300);ck('날아온 뒤 사라짐',g.evaluate("document.querySelectorAll('.mp-fly').length")==0)
    g.evaluate("()=>{const s=__g.state;s.playerMp=0;s.tiles.forEach(t=>t.owner=null);for(let k=0;k<4;k++)s.units.push({...s.units.find(u=>u.team==='player'&&!u.isMaster),id:900+k,q:99,r:99});__g.updateHUD()}");ck('바닥나기 전에 붉은 경고',g.evaluate("document.getElementById('mpBar').classList.contains('low')"))
    g.evaluate(SET,1);g.wait_for_timeout(2300);c0=g.evaluate("[__g.rot(),__g.camera.targetX]");B=g.locator('#minimapCanvas').bounding_box();x,y=B['x']+12,B['y']+12
    g.touchscreen.tap(x,y);g.wait_for_timeout(500);c1=g.evaluate("[__g.rot(),__g.camera.targetX]");ck('한 번 누르면 이동만',c1[0]==c0[0] and c1[1]!=c0[1],[c0,c1])
    g.touchscreen.tap(x,y);g.touchscreen.tap(x,y);g.wait_for_timeout(700);ck('두 번 톡톡 누르면 회전',g.evaluate("__g.rot()")==(c0[0]+1)%6)
    g.evaluate("()=>document.getElementById('mapSideBtn').click()");g.wait_for_timeout(200)
    v=g.evaluate("()=>{const r=i=>document.getElementById(i).getBoundingClientRect(),m=r('minimapWrap'),t=r('tutorialCard');return [m.left<20,t.left>=m.right,t.right<=innerWidth,JSON.parse(localStorage.getItem('hexa_aether_settings')).mapSide]}");ck('왼쪽으로 옮기고 카드는 겹치지 않음',v==[True,True,True,'left'],v);g.screenshot(path='mp3.png')
    ck('오류 없음',not er,er[:2]);b.close()
finally:srv.kill()
raise SystemExit(bad>0)
