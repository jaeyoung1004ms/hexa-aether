# 동료 모으기: 잠금·합류·부르기 8종(예상=실제)·그림자 전투·최종장. jn.png 생성
import subprocess,time
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace('KO_WAIT = 2700','KO_WAIT = 300').replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,camera,nextTurn,spawnSummon,SUMMON_DEFS,HEX_DIRS,settings,meta,CAMPAIGN_STAGES,CALLS,castCall,callable,joinedIds,skillForecast,openPick,stageBattle,openPage,chosenMaster,canLead,hurt,checkVictory,openCallMenu,updateHUD};\n    // 안전한 초기화",1)
fast=src.replace("const sleep = ms => new Promise(res => setTimeout(res, ms * slowK()));","const sleep = ms => Promise.resolve();").replace("      requestAnimationFrame(render);\n    }","    }")
RULE=r"""async()=>{const g=__g,s=g.state,o={bad:[],n:{}},all=g.CAMPAIGN_STAGES.map(x=>x.id);g.meta.cleared=all;g.settings.guardSeen=['call','block','pierce','back'];
const D=id=>g.SUMMON_DEFS.find(d=>d.id===id),dist=(a,b)=>(Math.abs(a.q-b.q)+Math.abs(a.r-b.r)+Math.abs(a.q+a.r-b.q-b.r))/2,rnd=a=>a[Math.floor(Math.random()*a.length)];
const M=['plains','canyon','sky_spire','glacial_cave','ember_crater'];
for(let i=0;i<240;i++){g.startBattle({mode:'campaign',mapId:M[i%5],size:'S',shapeId:'random',seed:i*7+1,foe:g.FOE_LEVELS.easy,playerMasterId:'summoner',aiMasterId:'warlord'});s.calls=1;s.battleId++;s.isBusy=false;
 const P=s.units.find(u=>u.isMaster&&u.team==='player'),id=g.callable()[i%7],sk=g.CALLS[id];
 const T=s.tiles.filter(t=>t.terrain!=='pillar'&&t.terrain!=='lava'&&dist(t,P)<=Math.max(2,sk.range)&&!s.units.some(u=>u.hp>0&&u.q===t.q&&u.r===t.r));if(T.length<4)continue;
 const a=rnd(T),e=g.spawnSummon(D(rnd(['golem','imp','harpy','gnome'])),'ai',a.q,a.r,0);P.oaTimer=0;s.units.forEach(u=>{if(u!==P)u.oaTimer=20});g.nextTurn();s.isBusy=false;
 if(dist(e,P)>sk.range&&sk.targetType==='enemy')continue;let tile=s.map.get(e.q+','+e.r);if(sk.targetType==='ally'){P.hp=5;tile=s.map.get(P.q+','+P.r)}if(id==='thief')tile=T.find(t=>t!==a);if(sk.targetType==='self')tile=null;
 const f=g.skillForecast(P,sk,e),h=e.hp,mp=s.playerMp,oa=e.oaTimer,act=P.hasActed,B=s.units.filter(u=>u!==e&&u.team==='player').map(u=>u.hp);await g.castCall(P,sk,tile);o.n[id]=(o.n[id]||0)+1;
 if(f&&Math.min(h,f.dmg)!==h-e.hp)o.bad.push([id,'예상',f.dmg,h-e.hp,M[i%5]]);if(!f&&['warlord','ranger','mage','assassin'].includes(id))o.bad.push([id,'예상 없음']);
 if(id==='paladin'&&P.hp!==15)o.bad.push(['치유',P.hp]);if(id==='thief'&&(P.q!==tile.q||P.r!==tile.r))o.bad.push('도약');if(id==='eclipse'&&e.oaTimer<=oa)o.bad.push('지연');
 if(s.calls!==0||P.hasActed!==act||(!s.gameOver&&s.isBusy)||s.ghost)o.bad.push([id,'상태',s.calls,P.hasActed,s.isBusy])}
g.meta.cleared=[];o.lock=g.joinedIds().join();g.startBattle({...g.stageBattle(g.CAMPAIGN_STAGES[1]),playerMasterId:'summoner'});o.first=g.callable().length;
g.meta.cleared=['stage_1'];o.second=g.callable().join();g.startBattle({mode:'free',mapId:'plains',size:'S',shapeId:'random',foe:g.FOE_LEVELS.easy});o.free=g.callable().length;
g.meta.cleared=all;g.startBattle({...g.stageBattle(g.CAMPAIGN_STAGES[11]),playerMasterId:'summoner'});o.last=[s.calls,g.callable().length,s.units.find(u=>u.isMaster&&u.team==='ai').name.split(' ')[0]];o.badn=o.bad.length;o.bad=o.bad.slice(0,5);return o}"""
srv=subprocess.Popen(['python3','-m','http.server','8155','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1);S=[];E=[]
def chk(n,v,x=''):print('ok  ' if v else 'FAIL',n,x)
def page(b,body):
    c=b.new_context(viewport={'width':390,'height':760},has_touch=True,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)))
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=body,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8155/hexa-aether/');g.evaluate("localStorage.setItem('hexa_aether_settings','{\"introSeen\":true,\"master\":\"mage\"}')");g.reload();g.wait_for_timeout(1300);return g
try:
  with sync_playwright() as p:
    b=p.chromium.launch();g=page(b,fast);r=g.evaluate(RULE);print(r);chk('부르기 규칙',r['badn']==0 and len(r['n'])==7)
    chk('잠금',r['lock']=='summoner' and r['first']==0 and r['second']=='warlord' and r['free']==0 and r['last'][:2]==[3,7],r['last'])
    g=page(b,src);shot=lambda:(g.screenshot(path='jn_.png'),S.append(cv2.imread('jn_.png')))
    g.evaluate("()=>{const g=__g;g.settings.guardSeen=[];g.meta.cleared=[];g.openPick(g.stageBattle(g.CAMPAIGN_STAGES[1]))}");g.wait_for_timeout(500);shot()
    chk('첫 장은 엘라만',g.evaluate("[__g.chosenMaster(),document.querySelectorAll('#masterThumbs button:disabled').length].join()")=='summoner,7')
    # 1장 승리 → 합류
    g.evaluate("()=>{const g=__g;document.getElementById('hubModal').classList.add('hidden');g.startBattle({...g.stageBattle(g.CAMPAIGN_STAGES[0]),playerMasterId:'summoner'})}");g.wait_for_timeout(300);g.tap('#dlgSkipBtn');g.wait_for_timeout(600)
    g.evaluate("()=>{const g=__g;g.hurt(g.state.units.find(u=>u.isMaster&&u.team==='ai'),99);g.checkVictory()}");g.wait_for_selector('#dialogueOverlay:not(.hidden)');g.wait_for_timeout(600);shot();g.tap('#dlgSkipBtn');g.wait_for_selector('#joinModal:not(.hidden)');g.wait_for_timeout(500);shot()
    g.tap('#joinOk');g.wait_for_timeout(300);chk('합류 뒤 강화로',g.is_visible('#boonModal') or g.is_visible('#resultModal'))
    # 그림자 전투에서 부르기
    g.evaluate("()=>{const g=__g;['boonModal','resultModal'].forEach(i=>document.getElementById(i).classList.add('hidden'));g.meta.cleared=g.CAMPAIGN_STAGES.slice(0,8).map(x=>x.id);g.startBattle({...g.stageBattle(g.CAMPAIGN_STAGES[8]),playerMasterId:'summoner'})}");g.wait_for_timeout(700);shot();g.tap('#dlgSkipBtn');g.wait_for_timeout(300)
    g.evaluate("()=>{const g=__g,s=g.state;s.battleId++;s.isBusy=false;const P=s.units.find(u=>u.isMaster&&u.team==='player'),A=s.units.find(u=>u.isMaster&&u.team==='ai');for(const d of g.HEX_DIRS){const t=s.map.get((P.q+2*d.q)+','+(P.r+2*d.r));if(t&&t.terrain!=='pillar'&&!s.units.some(u=>u.hp>0&&u.q===t.q&&u.r===t.r)){A.q=t.q;A.r=t.r;break}}s.units.forEach(u=>u.oaTimer=30);P.oaTimer=0;g.camera.zoom=1.3;g.nextTurn()}");g.wait_for_timeout(1500);shot()
    g.tap('#callBtn');g.wait_for_timeout(400);shot();g.tap('[data-call=assassin]');g.wait_for_timeout(500);shot()
    g.evaluate("()=>{const g=__g,s=g.state,A=s.units.find(u=>u.isMaster&&u.team==='ai'),P=s.units.find(u=>u.isMaster&&u.team==='player');g.castCall(P,g.CALLS.assassin,s.map.get(A.q+','+A.r))}");g.wait_for_timeout(420);shot();g.wait_for_timeout(820);shot();g.wait_for_timeout(1500);shot()
    chk('부른 뒤',g.evaluate("__g.state.calls===0&&!__g.state.isBusy") and not g.is_visible('#callBtn'))
    b.close()
finally:srv.kill()
print('pageerror' if E else '오류 없음',E[:2]);cv2.imwrite('jn.png',np.vstack([np.hstack(S[:5]),np.hstack(S[5:10])]))
