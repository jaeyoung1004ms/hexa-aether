import subprocess,time
from playwright.sync_api import sync_playwright
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace('KO_WAIT = 1300','KO_WAIT = 0').replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,SUMMON_DEFS,spawnSummon,nextTurn,buildThreat,planAction,planSummon,chooseFacing,threatAt,makeBudget,playUnit,getDirIndex,hexDist,getEffectiveStat,mpIncome,performAttack,camera,focusOnTile,rivals,MASTER_CLASSES,ELEMENTS,trace:()=>aiTrace,updateHUD,settings,forecast,openSummonMenu,showUnitInfo};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8132','-d','www'],stdout=-3,stderr=-3);time.sleep(1)
import cv2,numpy as np
try:
  with sync_playwright() as p:
    b=p.chromium.launch();E=[];c=b.new_context(viewport={'width':390,'height':760},device_scale_factor=2,has_touch=True,service_workers='block');g=c.new_page()
    g.on('pageerror',lambda e:E.append(str(e)));g.route(lambda u:'hexa-aether/' in u and u.split('?')[0].endswith('hexa-aether/'),lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8132/hexa-aether/?ai');g.wait_for_timeout(1500)
    print(g.evaluate("""async()=>{const g=__g,s=g.state,o={};const D=g.hexDist,W=ms=>new Promise(r=>setTimeout(r,ms));
    const setup=(m='warlord',map='plains',size='S')=>{g.startBattle({mode:'free',mapId:map,size,shapeId:'corridor',seed:7,foe:g.FOE_LEVELS.easy,playerMasterId:'summoner',aiMasterId:m});s.decks={player:g.SUMMON_DEFS.map(d=>d.id),ai:g.SUMMON_DEFS.map(d=>d.id)};s.battleId++;s.isBusy=true;s.activeId=null;s.units.forEach(u=>{if(!u.isMaster)u.hp=0});return[s.units.find(u=>u.isMaster&&u.team==='player'),s.units.find(u=>u.isMaster&&u.team==='ai')]};
    const near=(c,d,ok=()=>true)=>s.tiles.filter(t=>t.terrain!=='pillar'&&D(t,c)===d&&!s.units.some(u=>u.hp>0&&u.q===t.q&&u.r===t.r)&&ok(t))[0];const def=id=>g.SUMMON_DEFS.find(d=>d.id===id);
    const plan=async u=>{const B=g.makeBudget(),th=await g.buildThreat(u.team,B);return[await g.planAction(u,true,th,B),th]};
    // 1 킬각: 빈사 적과 건강한 적이 나란히 있으면 빈사 적 마무리
    let [P,A]=setup();let c=near(A,3);const w=g.spawnSummon(def('imp'),'ai',c.q,c.r,0);let t1=near(w,1),h=g.spawnSummon(def('nix'),'player',t1.q,t1.r,0);let t2=near(w,1),l=g.spawnSummon(def('nix'),'player',t2.q,t2.r,0);l.hp=1;let[pl]=await plan(w);o.kill=pl.target===l;
    // 2 마스터가 위협을 피함: 강한 적 셋이 다가온 상황
    [P,A]=setup('mage');A.hp=10;for(let i=0;i<3;i++){const t=near(A,4);g.spawnSummon(def('ifrit'),'player',t.q,t.r,0)}const[pm,th]=await plan(A);const here=s.map.get(A.q+','+A.r);o.master=[g.threatAt(th,A,here).raw,g.threatAt(th,A,pm.tile).raw];
    // 3 방향: 적 하나가 가까이 있으면 그쪽을 봄
    [P,A]=setup();c=near(A,3);const f=g.spawnSummon(def('golem'),'ai',c.q,c.r,0);o.face=0;for(const t of s.tiles.filter(t=>D(t,f)===1&&t.terrain!=='pillar')){const e=g.spawnSummon(def('imp'),'player',t.q,t.r,0);f.facing=(g.getDirIndex(f,e)+3)%6;g.chooseFacing(f,await g.buildThreat('ai',g.makeBudget()));const k=Math.abs(f.facing-g.getDirIndex(f,e));o.face+=Math.min(k,6-k);e.hp=0}
    // 4 카운터 소환
    o.summon={};for(const id of ['ifrit','undine','griffin','golem']){let hit=0;for(let i=0;i<20;i++){[P,A]=setup();s.aiMp=30;s.turn=6;const t=near(A,4);g.spawnSummon(def(id),'player',t.q,t.r,0);const r=g.planSummon(A,await g.buildThreat('ai',g.makeBudget()));if(r&&g.ELEMENTS[r.def.element].beats===def(id).element)hit++}o.summon[id]=hit+'/20'}
    // 5 유지비 안전선: MP와 수입이 없으면 비싼 정령을 부르지 않음
    [P,A]=setup();for(let i=0;i<3;i++){const t=near(A,2+i);g.spawnSummon(def('nix'),'ai',t.q,t.r,0)}s.aiMp=12;const r5=g.planSummon(A,await g.buildThreat('ai',g.makeBudget()));o.safe=[g.mpIncome('ai'),r5&&r5.def.cost];
    // 6 노움: 방어·유지비·넉백
    [P,A]=setup();const cr=s.tiles.find(t=>t.isCrystal);const n=g.spawnSummon(def('gnome'),'player',cr.q,cr.r,0);const d1=g.getEffectiveStat(n,'def'),i1=g.mpIncome('player');const off=near(cr,1);n.q=off.q;n.r=off.r;o.gnome=[d1,i1,g.getEffectiveStat(n,'def'),g.mpIncome('player')];
    // 7 성격
    return o}"""))
    # 계산 시간: 초대형 맵, 유닛 14명, CPU 4배 느리게
    cdp=c.new_cdp_session(g);cdp.send('Emulation.setCPUThrottlingRate',{'rate':4})
    print('성능(4배 느린 기기)',g.evaluate("""async()=>{const g=__g,s=g.state;g.startBattle({mode:'free',mapId:'sky_spire',size:'XL',shapeId:'wild',seed:3,foe:g.FOE_LEVELS.easy,playerMasterId:'summoner',aiMasterId:'mage'});s.battleId++;s.isBusy=true;s.activeId=null;
     const mid=s.tiles[Math.floor(s.tiles.length/2)];for(let i=0;i<12;i++){const t=s.tiles.filter(t=>t.terrain!=='pillar'&&!s.units.some(u=>u.q===t.q&&u.r===t.r)).sort((a,b)=>g.hexDist(a,mid)-g.hexDist(b,mid))[i%3];g.spawnSummon(g.SUMMON_DEFS[[6,7,5,3,2,4][i%6]],i%2?'ai':'player',t.q,t.r,0)}
     let gaps=[],last=performance.now(),run=true;const tick=()=>{const n=performance.now();gaps.push(n-last);last=n;if(run)requestAnimationFrame(tick)};requestAnimationFrame(tick);await new Promise(r=>setTimeout(r,600));const base=Math.max(...gaps);gaps=[];const T=[];
     for(const u of s.units.filter(u=>u.team==='ai')){const B=g.makeBudget(),th=await g.buildThreat('ai',B);await g.planAction(u,true,th,B);T.push(B.total());await new Promise(r=>setTimeout(r,40))}run=false;return {평소최대프레임:Math.round(base),계산중최대프레임:Math.round(Math.max(...gaps)),유닛당계산ms:T.map(x=>Math.round(x))}}"""));cdp.send('Emulation.setCPUThrottlingRate',{'rate':1})
    # 실제 진행 + 화면
    g.evaluate("()=>{const g=__g;g.startBattle({mode:'free',mapId:'plains',size:'S',shapeId:'corridor',seed:7,foe:{lv:1,hp:0,mp:0,units:1},playerMasterId:'summoner',aiMasterId:'mage'})}");g.wait_for_timeout(5000);g.screenshot(path='k1.png');print(g.inner_text('#selectedInfo'))
    g.goto('http://localhost:8132/hexa-aether/');g.wait_for_timeout(1500);print('이미지',g.inner_text('#assetCountMini') or g.evaluate("document.getElementById('assetCountMini').textContent"))
    ST="""()=>{const g=__g,s=g.state;g.startBattle({mode:'free',mapId:'plains',size:'S',shapeId:'corridor',seed:7,foe:g.FOE_LEVELS.easy,playerMasterId:'summoner',aiMasterId:'mage'});s.battleId++;s.isBusy=false;s.units.forEach(u=>u.oaTimer=30);const u=s.units.find(u=>u.team==='player'&&!u.isMaster),e=s.units.find(u=>u.team==='ai'&&!u.isMaster);const t=s.tiles.filter(t=>g.hexDist(t,u)===1&&t.terrain!=='pillar'&&!s.units.some(x=>x.q===t.q&&x.r===t.r))[0];e.q=t.q;e.r=t.r;e.hp=e.maxHp=40;u.oaTimer=0;g.nextTurn();g.camera.zoom=1.9;g.focusOnTile(u.q,u.r);window.__u=u;window.__e=e}"""
    g.evaluate(ST);g.wait_for_timeout(1200);g.screenshot(path='k2.png');g.evaluate("()=>{__g.performAttack(__u,__e)}");g.wait_for_function("()=>__u.striking&&__g.state.freezeUntil>performance.now()",polling=5);g.screenshot(path='k3.png');g.wait_for_timeout(1500);print('자세 해제',not g.evaluate("!!__u.striking"))
    g.evaluate("()=>{const s=__g.state;s.units.find(u=>u.isMaster&&u.team==='player').oaTimer=0;__g.openSummonMenu('gnome')}");g.wait_for_timeout(300);g.screenshot(path='k4.png');print(E);b.close()
finally:srv.kill()
cv2.imwrite('k.png',np.hstack([cv2.resize(cv2.imread(f'k{i}.png'),(585,1140),interpolation=cv2.INTER_AREA) for i in(1,2,3,4)]))
