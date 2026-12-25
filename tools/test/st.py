# 연승 도전: 카드 고르기, 저장, 캐릭터 고정, 강적, 기록, 카드 효과(예상=실제). st.png 생성
import subprocess,time
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace('KO_WAIT = 2700','KO_WAIT = 300').replace("    // 안전한 초기화","    window.__g={state,startBattle,meta,settings,CAMPAIGN_STAGES,openPage,hurt,checkVictory,RUN_CARDS,runFoe,MASTER_CLASSES,MAP_PRESETS,SUMMON_DEFS,spawnSummon,HEX_DIRS,forecast,performAttack,chosenMaster,saveMeta};\n    // 안전한 초기화",1)
fast=src.replace("const sleep = ms => new Promise(res => setTimeout(res, ms * slowK()));","const sleep = ms => Promise.resolve();").replace("      requestAnimationFrame(render);\n    }","    }")
RULE=r"""async()=>{const g=__g,s=g.state,o={n:0,bad:[]},rnd=a=>a[Math.floor(Math.random()*a.length)];
for(let i=0;i<260;i++){const B={};for(let k=0;k<8;k++){const c=rnd(g.RUN_CARDS);B[c.id]=Math.min(c.max,(B[c.id]||0)+1)}
 g.startBattle({mode:'coach',streak:true,mapId:rnd(Object.keys(g.MAP_PRESETS)),size:'S',shapeId:'random',foe:g.runFoe(i%12),boons:B,playerMasterId:rnd(g.MASTER_CLASSES).id,aiMasterId:rnd(g.MASTER_CLASSES).id});s.battleId++;s.isBusy=false;s.activeId=null;
 const P=s.units.find(u=>u.isMaster&&u.team==='player');if(i%2)P.hp=5;const F=s.tiles.filter(t=>t.terrain!=='pillar'&&t.terrain!=='lava'&&!s.units.some(u=>u.q===t.q&&u.r===t.r));
 const t=rnd(F),a=g.spawnSummon(rnd(g.SUMMON_DEFS),i%3?'player':'ai',t.q,t.r,0);let e=null;for(const d of g.HEX_DIRS){const n=s.map.get((t.q+d.q)+','+(t.r+d.r));if(n&&F.includes(n)&&Math.abs(n.height-t.height)<2){if(!e)e=g.spawnSummon(rnd(g.SUMMON_DEFS),i%3?'ai':'player',n.q,n.r,i%6);else if(Math.random()<.5)g.spawnSummon(g.SUMMON_DEFS[0],'player',n.q,n.r,0)}}
 if(!e)continue;const f=g.forecast(a,e),eh=e.hp,ah=a.hp;await g.performAttack(a,e);o.n++;if(eh-e.hp!==Math.min(eh,f.dmg)||ah-a.hp!==Math.min(ah,f.back))o.bad.push([a.defId,e.defId,f.dmg,eh-e.hp,f.back,ah-a.hp,Object.keys(B).join()])}
o.badn=o.bad.length;o.bad=o.bad.slice(0,3);return o}"""
srv=subprocess.Popen(['python3','-m','http.server','8159','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1);S=[];E=[]
def chk(n,v,x=''):print('ok  ' if v else 'FAIL',n,x)
def page(b,body):
    c=b.new_context(viewport={'width':390,'height':760},has_touch=True,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)))
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=body,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8159/hexa-aether/');g.evaluate("localStorage.setItem('hexa_aether_settings','{\"introSeen\":true,\"coachFast\":true}')");g.reload();g.wait_for_timeout(1300)
    g.evaluate("()=>{const g=__g;g.meta.cleared=g.CAMPAIGN_STAGES.map(x=>x.id);g.saveMeta();g.settings.guardSeen=['block','perch','topple','afloat','assist','pierce','back','split','double','lava','tide','wind']}");return g
WIN="t=>{const g=__g;g.hurt(g.state.units.find(u=>u.isMaster&&u.team===t),99);g.checkVictory()}"
try:
  with sync_playwright() as p:
    b=p.chromium.launch();g=page(b,fast);r=g.evaluate(RULE);print(r);chk('카드 효과 예상=실제',r['badn']==0 and r['n']>150)
    g=page(b,src);shot=lambda:(g.screenshot(path='st_.png'),S.append(cv2.imread('st_.png')))
    g.evaluate("__g.openPage('coach')");g.wait_for_timeout(500);shot();chk('0연승 시작',g.evaluate("__g.meta.run.wins")==0)
    g.tap('#pageGo');g.wait_for_timeout(300);g.tap('#masterThumbs button:nth-child(6)');g.tap('#pageGo');g.wait_for_timeout(900);chk('캐릭터 고정',g.evaluate("[__g.meta.run.master,__g.state.playerMasterId].join()")=='ranger,ranger')
    for n in range(1,6):
        g.evaluate(WIN,'ai');g.wait_for_selector('#joinModal:not(.hidden)',timeout=9000);g.wait_for_timeout(350)
        if n in(1,5):shot()
        if n==1: # 고르기 전에 앱을 껐다 켬
            of=g.evaluate("__g.meta.run.offer.join()");g.reload();g.wait_for_timeout(1300);g.evaluate("__g.openPage('coach')");g.wait_for_timeout(400);chk('껐다 켜도 같은 카드',of==g.evaluate("__g.meta.run.offer.join()") and g.is_visible('#joinModal'));g.tap('[data-run-card]');g.wait_for_timeout(200)
        else:
            g.tap('[data-run-card]')
            if n==5:g.wait_for_timeout(200);chk('강적 보상 두 장',g.is_visible('#joinModal'));g.tap('[data-run-card]')
            g.wait_for_selector('#resultModal:not(.hidden)');g.wait_for_timeout(300)
            if n==5:shot()
            g.tap('#resNextBtn')
        g.wait_for_timeout(300)
        if n in(4,5):shot()
        if n<5:g.tap('#pageGo');g.wait_for_timeout(250);chk('잠금',g.evaluate("__g.chosenMaster()")=='ranger') if n==2 else 0;g.tap('#pageGo');g.wait_for_timeout(700)
    c=g.evaluate("Object.values(__g.meta.run.cards).reduce((a,b)=>a+b,0)");chk('카드 6장',c==6,c);g.tap('#pageGo');g.wait_for_timeout(250);g.tap('#pageGo');g.wait_for_timeout(700)
    chk('카드가 전투에 반영',g.evaluate("JSON.stringify(__g.state.boons)===JSON.stringify(__g.meta.run.cards)"));g.evaluate(WIN,'player');g.wait_for_selector('#resultModal:not(.hidden)',timeout=9000);g.wait_for_timeout(400);shot()
    chk('기록',g.evaluate("__g.meta.bestRun")==5 and '5연승에서' in g.inner_text('#resTitle'));g.tap('#resNextBtn');g.wait_for_timeout(300);chk('새 도전',g.evaluate("[__g.meta.run.wins,Object.keys(__g.meta.run.cards).length,__g.meta.run.master].join()")=='0,0,')
    b.close()
finally:srv.kill()
print('pageerror' if E else '오류 없음',E[:2]);cv2.imwrite('st.png',np.hstack(S))
