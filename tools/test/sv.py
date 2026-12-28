# 전투 자동 저장: 여러 시점에서 페이지를 새로 열어도 그대로 이어지고, 끝나면 지워짐
import subprocess,time,json
from playwright.sync_api import sync_playwright
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read();A="    // 안전한 초기화"
src=src.replace(A,"    window.__g={state,startBattle,resumeBattle,readSave,saveBattle,updateHUD,nextTurn,finishTurn,moveOptions,CAMPAIGN_STAGES,stageBattle,openPage,meta,settings,MAP_PRESETS,playUnit,performAttack,hurt,checkVictory,rot:()=>viewRot,rotateView,inBattle};\n"+A,1)
srv=subprocess.Popen(['python3','-m','http.server','8187','-d','www'],stdout=-3,stderr=-3);time.sleep(1);bad=0
def ck(n,v,x=''):
    global bad
    print('ok  ' if v else 'FAIL',n,x);bad+=not v
SNAP="""()=>{const s=__g.state;return JSON.stringify([s.mode,s.stageId,s.mapId,s.turn,s.timeOfDay,s.timeCounter,s.playerMp,s.aiMp,s.activeId,s.roundTimer,s.tasks.length,s.drill,s.rules&&[...s.rules].sort(),s.decks,s.boons,s.called,s.calls,s.wind,s.event,s.stats,s.units.filter(u=>u.hp>0).map(u=>[u.id,u.team,u.q,u.r,u.hp,u.maxHp,u.atk,u.def,u.oaTimer,u.hasMoved,u.hasActed,u.stance,u.facing,u.shadow,u.name,u.cooldowns,u.effects]),s.tiles.map(t=>[t.q,t.r,t.height,t.terrain,t.isCrystal,t.owner,t.isBridge])])}"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':375,'height':667},device_scale_factor=2,service_workers='block',has_touch=True);g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)))
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));U='http://localhost:8187/hexa-aether/';g.goto(U);g.evaluate("localStorage.setItem('hexa_aether_settings','{\"introSeen\":true,\"guardSeen\":[\"stance\",\"call\",\"block\",\"afloat\",\"perch\",\"assist\",\"topple\",\"split\",\"double\",\"lava\",\"tide\",\"wind\"]}')")
    def player():
        g.wait_for_function("()=>{const s=__g.state,u=s.units.find(x=>x.id===s.activeId);return s.gameOver||(u&&u.team==='player'&&!s.isBusy)}",timeout=60000)
    def cycle(name):
        g.wait_for_timeout(350);a=g.evaluate(SNAP);g.goto(U);g.wait_for_timeout(500)
        ck(name+': 다시 열면 버튼',g.evaluate("()=>{__g.openPage('menu');return !__g.inBattle()&&!document.getElementById('closeHubBtn').classList.contains('hidden')}"),g.inner_text('#closeHubBtn').strip())
        if name=='1장 중간':g.wait_for_timeout(700);g.screenshot(path='sv0.png')
        g.tap('#closeHubBtn');g.wait_for_timeout(250);z=g.evaluate(SNAP)
        same=a==z
        if not same:
            x,y=json.loads(a),json.loads(z);print([(i,str(m)[:300],str(n)[:300]) for i,(m,n) in enumerate(zip(x,y)) if m!=n][:3])
        ck(name+': 똑같이 이어짐',same)
    g.goto(U);g.wait_for_timeout(700)
    for name,js in (('1장 중간',"g.stageBattle(g.CAMPAIGN_STAGES[0])"),('8장',"(g.meta.cleared=g.CAMPAIGN_STAGES.slice(0,7).map(x=>x.id),g.stageBattle(g.CAMPAIGN_STAGES[7]))"),('프리 배틀',"{mode:'free',mapId:'gale_ridge',size:'S',aiMasterId:'ranger',foe:{lv:1}}")):
        g.evaluate("()=>{const g=__g;document.getElementById('hubModal').classList.add('hidden');g.startBattle({..."+js+",playerMasterId:'summoner',seed:9})}")
        for _ in range(4):
            g.wait_for_timeout(250)
            if g.is_visible('#dlgSkipBtn'):g.click('#dlgSkipBtn')
            if g.evaluate("!!__g.state.activeId"):break
            g.wait_for_timeout(2600)
        player();g.evaluate("async()=>{const g=__g,s=g.state,b=s.battleId;for(let k=0;k<3&&!s.gameOver;k++){const u=s.units.find(x=>x.id===s.activeId);if(u.team!=='player')break;await g.playUnit(u,true,()=>b!==s.battleId);if(s.gameOver)break;g.finishTurn(u.nextStance);await new Promise(r=>{const f=()=>{const v=s.units.find(x=>x.id===s.activeId);s.gameOver||(v&&v.team==='player'&&!s.isBusy)?r():setTimeout(f,80)};setTimeout(f,300)})}}");player()
        if g.evaluate("__g.state.gameOver"):print('일찍 끝남');continue
        if name=='프리 배틀':g.evaluate("__g.rotateView(2)");g.wait_for_timeout(500)
        cycle(name)
        # 이동까지 한 뒤
        g.evaluate("()=>{const g=__g,s=g.state,u=s.units.find(x=>x.id===s.activeId);u.hasMoved=true;s.playerMp+=1;g.updateHUD()}");cycle(name+' 이동 뒤')
    # 적 차례 도중에 끄기
    g.evaluate("()=>{const g=__g,s=g.state,e=s.units.find(u=>u.team==='ai'&&u.isMaster);s.units.forEach(u=>u.oaTimer=40);e.oaTimer=0;const me=s.units.find(x=>x.id===s.activeId);s.activeId=null;g.nextTurn()}");g.wait_for_timeout(120);t=g.evaluate("__g.state.currentTeam")
    g.goto(U);g.wait_for_timeout(500);g.evaluate("__g.openPage('menu')");g.tap('#closeHubBtn');player();ck('적 차례에 꺼도 이어짐',t=='ai' and g.evaluate("__g.state.currentTeam")=='player',t)
    g.wait_for_timeout(400);g.evaluate("()=>{const g=__g,e=g.state.units.find(u=>u.team==='ai'&&u.isMaster);g.hurt(e,999);g.checkVictory()}");g.wait_for_timeout(500);ck('전투가 끝나면 저장이 지워짐',g.evaluate("localStorage.getItem('hexa_aether_battle')===null"))
    g.evaluate("localStorage.setItem('hexa_aether_battle','{\"v\":1,\"s\":{\"units\":[]}}')");g.goto(U);g.wait_for_timeout(500);g.evaluate("__g.openPage('menu')");ck('망가진 저장은 무시',g.evaluate("document.getElementById('closeHubBtn').classList.contains('hidden')"))
    ck('오류 없음',not er,er[:3]);b.close()
finally:srv.kill()
raise SystemExit(bad>0)
