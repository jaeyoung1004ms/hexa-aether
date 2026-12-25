import subprocess,time,json
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace('KO_WAIT = 1300','KO_WAIT = 0').replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,CAMPAIGN_STAGES,SUMMON_DEFS,MASTER_CLASSES,MASTER_KIT,BOONS,EVENTS,meta,settings,openPage,startEvent,startRound,nextTurn,performMove,undoMove,performAttack,spawnSummon,hexDist,camera,focusOnTile,updateHUD,showUnitInfo,checkVictory,getEffectiveStat,spdOf,moveOf,mpIncome,summonCost,getReachable,boonsOwed,wildTarget};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8136','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch();E=[];c=b.new_context(viewport={'width':390,'height':760},device_scale_factor=2,has_touch=True,service_workers='block');g=c.new_page()
    g.on('pageerror',lambda e:E.append(str(e)));g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8136/hexa-aether/')
    g.evaluate("localStorage.setItem('hexa_aether_meta_v3',JSON.stringify({version:1,shards:140,cleared:['stage_1','stage_2'],goals:{}}));localStorage.setItem('hexa_aether_settings','{\"introSeen\":true}')");g.reload();g.wait_for_timeout(1500)
    # 이미 깬 장 수만큼 고르기
    g.evaluate("__g.openPage('campaign')");g.wait_for_timeout(300);g.screenshot(path='e1.png');print('밀린 강화',g.evaluate("__g.boonsOwed()"));g.tap('#boonPick');g.wait_for_timeout(300);g.screenshot(path='e2.png');a=g.evaluate("JSON.stringify(__g.meta.boonOffer)")
    g.reload();g.wait_for_timeout(1000);g.evaluate("__g.openPage('campaign')");g.tap('#boonPick');print('제시 유지',a==g.evaluate("JSON.stringify(__g.meta.boonOffer)"))
    for _ in range(2):g.tap('#boonCards button:nth-child(1)');g.wait_for_timeout(150)
    print('고른 뒤',g.evaluate("[JSON.stringify(__g.meta.boons),__g.boonsOwed()]"),'닫힘',not g.is_visible('#boonModal'))
    # 덱
    g.tap('[data-stage=stage_3]');g.wait_for_timeout(300);g.screenshot(path='e3.png');g.tap('[data-deck=nix]');print(g.inner_text('#pageGo'),g.is_disabled('#pageGo'));g.tap('[data-deck=golem]');print(g.inner_text('#pageGo'),g.evaluate("JSON.stringify(__g.settings.decks)"));g.tap('[data-deck=imp]');print('6종 막힘',g.inner_text('#deckBox')[:12])
    g.locator('#masterPicker').scroll_into_view_if_needed();g.evaluate("document.getElementById('pageScroll').scrollTop=520");g.wait_for_timeout(200);g.screenshot(path='e4.png')
    g.tap('#pageGo');g.wait_for_timeout(300);print('덱 전투 반영',g.evaluate("[__g.state.decks.player.join(),__g.state.decks.ai.join(),JSON.stringify(__g.state.boons)]"));g.tap('#dlgSkipBtn')
    # 승리 → 대화 → 강화 → 결과
    g.evaluate("()=>{__g.state.units.find(u=>u.isMaster&&u.team==='ai').hp=0;__g.checkVictory()}");g.wait_for_timeout(200);g.tap('#dlgSkipBtn');g.wait_for_timeout(300);g.tap('#joinOk');g.wait_for_timeout(300);print('승리 강화창',g.is_visible('#boonModal'),'결과창',g.is_visible('#resultModal'));g.tap('#boonCards button:nth-child(2)');g.wait_for_timeout(200);print('고른 뒤 결과창',g.is_visible('#resultModal'))
    print(json.dumps(g.evaluate("""async()=>{const g=__g,s=g.state,o={};const D=g.hexDist;
     // 캐릭터마다 동료·속성
     o.mates={};for(const m of g.MASTER_CLASSES){g.startBattle({mode:'free',mapId:'plains',size:'S',playerMasterId:m.id,aiMasterId:m.id,foe:g.FOE_LEVELS.easy});o.mates[m.id]=s.units.map(u=>u.team[0]+':'+(u.defId||u.element)).join(' ')}
     // 각 속성기
     o.traits={};for(const m of g.MASTER_CLASSES){g.startBattle({mode:'free',mapId:'plains',size:'S',shapeId:'corridor',seed:7,playerMasterId:m.id,aiMasterId:'warlord',foe:g.FOE_LEVELS.easy});s.battleId++;s.isBusy=true;s.activeId=null;const u=s.units.find(u=>u.isMaster&&u.team==='player'),e=s.units.find(u=>u.isMaster&&u.team==='ai');s.units.forEach(x=>{if(!x.isMaster)x.hp=0});const t=s.tiles.find(t=>t.terrain!=='pillar'&&D(t,u)===1);e.q=t.q;e.r=t.r;e.hp=e.maxHp=60;u.hp=u.maxHp=60;const mp=[s.playerMp,s.aiMp];await g.performAttack(u,e);
      const h=e.hp,eff=e.effects.map(x=>x.id).join();const st=[g.getEffectiveStat(e,'def')-e.def,g.moveOf(e)-e.move,g.spdOf(e)-e.spd,g.getEffectiveStat(u,'def')-u.def,s.playerMp-mp[0],s.aiMp-mp[1]];s.nextEvent=0;g.startRound();const d1=h-e.hp;g.startRound();const d2=h-e.hp;g.startRound();g.startRound();o.traits[m.id]=[eff,st.join(),'화상',d1,d2,h-e.hp,'끝',e.effects.length]}
     // 화상은 1을 남김
     const e=s.units.find(u=>u.isMaster&&u.team==='ai');e.hp=1;e.effects=[{id:'burn',dot:2,turns:2}];g.startRound();o.burnFloor=e.hp;
     // 이벤트
     o.ev={};for(let i=0;i<60;i++){g.startBattle({mode:'free',mapId:['plains','twin_bridges','sky_spire','canyon','crystal_altar','eclipse_ruins','glacial_cave'][i%7],size:'SML'[i%3],playerMasterId:'thief',aiMasterId:'mage',foe:g.FOE_LEVELS.easy});s.battleId++;s.isBusy=true;s.turn=3;g.startEvent();const v=s.event;o.ev[v.id]=(o.ev[v.id]||0)+1;if(v.q!==undefined){const P=s.units.find(u=>u.isMaster&&u.team==='player'),A=s.units.find(u=>u.isMaster&&u.team==='ai');o.gap=Math.max(o.gap||0,Math.abs(D(v,P)-D(v,A)))}
       if(v.id==='surge'){const a=g.mpIncome('player');s.tiles.filter(t=>t.isCrystal)[0].owner='player';o.surge=[a,g.mpIncome('player')];s.nextEvent=0;g.startRound();o.surge.push(g.mpIncome('player'),!!s.event)}
       if(v.id==='spring'){const P=s.units.find(u=>u.isMaster&&u.team==='player');s.units.forEach(x=>x.oaTimer=30);P.oaTimer=0;s.isBusy=false;const t=s.tiles.find(t=>t.spring);const n=s.tiles.find(x=>D(x,t)===1&&x.terrain!=='pillar'&&Math.abs(x.height-t.height)<2&&!x.isCrystal);P.q=n.q;P.r=n.r;P.hp=5;s.nextEvent=0;s.playerMp=0;g.nextTurn();s.battleId++;s.isBusy=false;await g.performMove(P,t);const got=[P.hp,s.playerMp,!!t.spring];g.undoMove();o.spring=[got.join(),[P.hp,s.playerMp,!!t.spring].join()]}
       if(v.id==='guard'){const w=s.units.find(u=>u.team==='wild'),P=s.units.find(u=>u.isMaster&&u.team==='player');o.idle=!g.wildTarget(w);w.hp=1;const t=s.tiles.find(x=>D(x,w)===1&&x.terrain!=='pillar');P.q=t.q;P.r=t.r;P.hp=5;s.currentTeam='player';const mp=s.playerMp,k=s.stats.kos;await g.performAttack(P,w);o.guard=[w.hp,s.playerMp-mp,P.hp,s.stats.kos-k,s.event]}}
     return o}"""),ensure_ascii=False,indent=0))
    # 화면: 이벤트 배너 + 중립 + 효과
    V="""([k])=>{const g=__g,s=g.state;for(let i=0;i<40;i++){g.startBattle({mode:'free',mapId:'plains',size:'M',shapeId:'wild',seed:5,playerMasterId:'warlord',aiMasterId:'summoner',foe:g.FOE_LEVELS.easy});s.turn=3;s.nextEvent=3;s.lastEvent=null;g.startEvent();if(s.event.id===k)break}s.battleId++;s.isBusy=false;const w=s.event,P=s.units.find(u=>u.isMaster&&u.team==='player');s.units.forEach(u=>u.oaTimer=40);P.oaTimer=0;const T=s.tiles.filter(t=>t.terrain!=='pillar'&&g.hexDist(t,w)===1);P.q=T[0].q;P.r=T[0].r;const e=s.units.find(u=>u.isMaster&&u.team==='ai');e.q=T[2].q;e.r=T[2].r;e.effects=[{id:'burn',icon:'🔥',name:'화상',dot:1,turns:3},{id:'poison',icon:'☠️',name:'중독',stat:'def',value:-3,turns:2}];g.camera.zoom=1.3;g.nextTurn();document.getElementById('modeBanner').style.opacity=0}"""
    g.evaluate("document.getElementById('resultModal').classList.add('hidden')")
    g.evaluate(V,['guard']);g.wait_for_timeout(1300);g.screenshot(path='e5.png');g.evaluate("()=>__g.showUnitInfo(__g.state.units.find(u=>u.isMaster&&u.team==='ai'))");g.wait_for_timeout(3200);g.screenshot(path='e6.png')
    g.evaluate(V,['spring']);g.wait_for_timeout(4500);g.tap('#eventPill');g.wait_for_timeout(700);g.screenshot(path='e7.png');g.tap('#infoClose');g.evaluate("()=>{__g.state.units.find(u=>u.isMaster&&u.team==='player');document.getElementById('summonBtn').click()}");g.wait_for_timeout(300);g.screenshot(path='e8.png');print('오류',E);b.close()
finally:srv.kill()
W=[cv2.resize(cv2.imread(f'e{i}.png'),(390,760),interpolation=cv2.INTER_AREA) for i in range(1,9)];cv2.imwrite('eA.png',np.hstack(W[:4]));cv2.imwrite('eB.png',np.hstack(W[4:]))
