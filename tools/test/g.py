import subprocess,time
from playwright.sync_api import sync_playwright
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace('KO_WAIT = 1300','KO_WAIT = 0').replace("    // 안전한 초기화","    window.__g={state,startBattle,CAMPAIGN_STAGES,checkVictory,updateHUD,meta,selectActive,performMove,undoMove,getReachable,nextTurn};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8131','-d','www'],stdout=-3,stderr=-3);time.sleep(1)
import cv2,numpy as np
try:
  with sync_playwright() as p:
    b=p.chromium.launch();E=[];c=b.new_context(viewport={'width':390,'height':760},device_scale_factor=1.5,has_touch=True,service_workers='block');g=c.new_page()
    g.on('pageerror',lambda e:E.append(str(e)));g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8131/hexa-aether/');g.wait_for_timeout(1500)
    go="i=>{const s=__g.CAMPAIGN_STAGES.find(x=>x.id===i);__g.startBattle({boons:{},mode:'campaign',stageId:i,mapId:s.mapId,size:'S',shapeId:s.shapes,seed:5,foe:s.foe,playerMasterId:'summoner',aiMasterId:s.bossId})}"
    win="()=>{__g.state.units.find(u=>u.isMaster&&u.team==='ai').hp=0;__g.checkVictory()}"
    B=lambda:[g.tap('#boonCards button'),g.wait_for_timeout(150)] if g.is_visible('#boonModal') else None
    g.evaluate(go,'stage_9');g.tap('#dlgSkipBtn')
    # 마정석 점령 후 취소하면 기록도 되돌아감
    print('undo',g.evaluate("""async()=>{const g=__g,s=g.state;s.battleId++;s.isBusy=false;const u=s.units.find(u=>u.isMaster&&u.team==='player');s.units.forEach(x=>x.oaTimer=30);u.oaTimer=0;g.nextTurn();const t=[...g.getReachable(u).keys()].map(k=>s.map.get(k)).find(t=>t.q!==u.q||t.r!==u.r);t.isCrystal=true;await g.performMove(u,t);const a=s.stats.crystals;g.undoMove();return [a,s.stats.crystals]}"""))
    g.evaluate("()=>{__g.state.stats.crystals=5;__g.updateHUD()}");g.wait_for_timeout(300);g.tap('#goalBtn');g.wait_for_timeout(200);g.screenshot(path='g1.png');g.tap('#goalPanel');print('closed',not g.is_visible('#goalPanel'))
    g.evaluate("__g.state.stats.starved=1");g.evaluate(win);g.tap('#dlgSkipBtn');g.wait_for_timeout(300);B();g.screenshot(path='g2.png');print('첫 승리',g.evaluate("[JSON.stringify(__g.meta.goals),__g.meta.shards]"),'재도전 버튼',g.is_visible('#resAgainBtn'))
    g.tap('#resAgainBtn');g.tap('#dlgSkipBtn');g.wait_for_timeout(200);print('초기화',g.inner_text('#goalBtn'));g.evaluate(win);g.tap('#dlgSkipBtn');g.wait_for_timeout(200);B();print('두 번째',g.evaluate("[JSON.stringify(__g.meta.goals),__g.meta.shards]"))
    g.tap('#resHubBtn');g.wait_for_timeout(300);g.evaluate("document.querySelector('[data-stage=stage_9]').scrollIntoView({block:'center'})");g.wait_for_timeout(200);g.screenshot(path='g3.png');g.tap('[data-stage=stage_9]');g.wait_for_timeout(300);g.screenshot(path='g4.png')
    # 저장 유지, 예전 저장 데이터 호환, 패배, 프리 배틀
    g.reload();g.wait_for_timeout(1000);print('저장',g.evaluate("JSON.stringify(__g.meta.goals)"))
    g.evaluate("localStorage.setItem('hexa_aether_meta_v3',JSON.stringify({version:1,shards:7,cleared:['stage_1'],master:{hp:1}}))");g.reload();g.wait_for_timeout(1000);print('옛 데이터',g.evaluate("[JSON.stringify(__g.meta.goals),__g.meta.cleared.length,__g.meta.shards]"))
    g.evaluate(go,'stage_2');g.tap('#dlgSkipBtn');g.evaluate("()=>{__g.state.units.find(u=>u.isMaster&&u.team==='player').hp=0;__g.checkVictory()}");print('패배',g.evaluate("JSON.stringify(__g.meta.goals)"))
    g.evaluate("()=>__g.startBattle({mode:'free',mapId:'plains',size:'S'})");print('프리 배틀 숨김',not g.is_visible('#goalBtn'),E);b.close()
finally:srv.kill()
cv2.imwrite('g.png',np.hstack([cv2.resize(cv2.imread(f'g{i}.png'),(390,760),interpolation=cv2.INTER_AREA) for i in(1,2,3,4)]))
