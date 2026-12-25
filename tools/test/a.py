import subprocess,time
from playwright.sync_api import sync_playwright
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace('KO_WAIT = 1300','KO_WAIT = 0')
src=src.replace("    // 안전한 초기화","    window.__g={state,startBattle,nextTurn,finishTurn,performMove,performAttack,getReachable,isTurnSpent,updateHUD,selectActive,undoMove,autoEnd,FOE_LEVELS,summonCost,finishSkill,SKILL_REGISTRY,skillCtx};\n    // 안전한 초기화",1)
assert '__g=' in src
srv=subprocess.Popen(['python3','-m','http.server','8124','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1)
JS=r"""async()=>{const g=__g,s=g.state,W=ms=>new Promise(r=>setTimeout(r,ms)),o={};
const setup=async(master,mode)=>{g.startBattle({mode:'free',mapId:'plains',size:'S',shapeId:'corridor',seed:7,playerMasterId:master||'warlord',aiMasterId:'warlord',foe:g.FOE_LEVELS.easy});s.battleId++;s.isBusy=false;await W(100);
 s.units.forEach(u=>u.oaTimer=30);const u=mode==='m'?s.units.find(u=>u.isMaster&&u.team==='player'):s.units.find(u=>!u.isMaster&&u.team==='player');u.oaTimer=0;g.nextTurn();return u};
const armed=()=>!!g.autoEnd.timer, act=u=>s.activeId===u.id;
const far=u=>[...g.getReachable(u).keys()].filter(k=>k!==u.q+','+u.r).map(k=>s.map.get(k))[0];
let u=await setup(); o.start_not_armed=!armed();
await g.performMove(u,far(u)); o.moveonly_armed=armed()&&!!s.undo; await W(1000); o.still_at_1s=act(u);
g.undoMove(); o.undo_cancels=!armed()&&!u.hasMoved; await g.performMove(u,far(u)); await W(3300); o.moveonly_ended=!act(u);
u=await setup(); await g.performMove(u,far(u)); window.dispatchEvent(new PointerEvent('pointerdown')); await W(3400); o.touch_holds=act(u); document.getElementById('endTurnBtn').click(); o.manual=!act(u);
u=await setup('warlord','m'); s.playerMp=50; await g.performMove(u,far(u)); o.master_mp_waits=!armed(); 
u=await setup('warlord','m'); s.playerMp=0; await g.performMove(u,far(u)); o.master_nomp_armed=armed();
u=await setup('summoner','m'); s.playerMp=0; await g.performMove(u,far(u)); o.free_skill_waits=!armed(); document.getElementById('skillBtn').click(); o.after_skill_can_summon=s.playerMp===3&&!armed();
u=await setup(); u.hasMoved=true; const e=s.units.find(x=>x.team==='ai'&&x.isMaster); e.hp=e.maxHp=99; u.hp=u.maxHp=99; const n=[...s.map.values()].find(t=>(Math.abs(t.q-u.q)+Math.abs(t.r-u.r)+Math.abs(t.q-u.q+t.r-u.r))/2===1&&!s.units.some(x=>x.hp>0&&x.q===t.q&&x.r===t.r)); e.q=n.q;e.r=n.r; g.selectActive(); o.enemy_adjacent_waits=!armed();
await g.performAttack(u,e); o.after_attack_armed=armed(); await W(1300); o.attack_ended=!act(u);
u=await setup(); s.tutStep=2; await g.performMove(u,far(u)); o.tutorial_off=!armed();
return o}"""
SOAK=r"""async()=>{const g=__g,s=g.state,W=ms=>new Promise(r=>setTimeout(r,ms));const st=window.setTimeout;let stuck=0,auto=0,turns=0;
g.startBattle({mode:'free',mapId:'canyon',size:'S',shapeId:'random',seed:3,playerMasterId:'mage',aiMasterId:'ranger',foe:g.FOE_LEVELS.normal});
const t0=Date.now();let last=null,since=Date.now();while(Date.now()-t0<60000&&!s.gameOver){await W(60);if(s.currentTeam!=='player'||s.isBusy||!s.activeId){since=Date.now();continue}
 const u=s.units.find(x=>x.id===s.activeId);if(!u)continue;if(last!==u.id+':'+u.hasMoved+u.hasActed){last=u.id+':'+u.hasMoved+u.hasActed;since=Date.now()}
 if(!u.hasActed&&s.attackable.size){await g.performAttack(u,s.units.find(x=>s.attackable.has(x.id)));continue}
 if(!u.hasMoved){const e=s.units.find(x=>x.hp>0&&x.team==='ai');const d=t=>Math.abs(t.q-e.q)+Math.abs(t.r-e.r)+Math.abs(t.q-e.q+t.r-e.r);const k=[...g.getReachable(u).keys()].map(k=>s.map.get(k)).filter(t=>t.q!==u.q||t.r!==u.r).sort((a,b)=>d(a)-d(b))[0];if(k){turns++;await g.performMove(u,k);continue}}
 if(Date.now()-since>3500){if(g.isTurnSpent(u))stuck++;document.getElementById('endTurnBtn').click();since=Date.now()}else if(g.autoEnd.timer){auto++}}
return {over:s.gameOver,round:s.turn,turns,stuck}}"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':844},service_workers='block');g=c.new_page();errs=[]
    g.on('pageerror',lambda e:errs.append(str(e)))
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'))
    g.goto('http://localhost:8124/hexa-aether/');g.wait_for_timeout(1500)
    for k,v in g.evaluate(JS).items():print('OK ' if v else 'FAIL',k)
    print(g.evaluate(SOAK),errs)
    g.evaluate("()=>{}");b.close()
finally:srv.kill()
