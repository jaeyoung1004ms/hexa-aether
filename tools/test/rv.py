# 역전의 한 수(느려짐·띠)와 결과 화면의 판세 그래프. rv.png 생성
import subprocess,time
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,camera,nextTurn,spawnSummon,SUMMON_DEFS,HEX_DIRS,performAttack,finishTurn,powerState,keyMoment,checkVictory,settings,hurt};\n    // 안전한 초기화",1)
SET=r"""()=>{const g=__g,s=g.state;g.settings.guardSeen=['block','perch','topple','afloat','assist','pierce','back','split','double','lava','tide','wind'];g.startBattle({mode:'free',mapId:'plains',size:'S',shapeId:'round',seed:3,playerMasterId:'warlord',aiMasterId:'mage',foe:g.FOE_LEVELS.easy});s.battleId++;s.isBusy=false;
const P=s.units.find(u=>u.isMaster&&u.team==='player'),A=s.units.find(u=>u.isMaster&&u.team==='ai');s.units.forEach(u=>{u.oaTimer=30;if(!u.isMaster)u.hp=0});P.hp=13;A.hp=7;
for(const d of g.HEX_DIRS){const t=s.map.get((P.q+d.q)+','+(P.r+d.r));if(!t||t.terrain==='pillar')continue;const G=g.spawnSummon(g.SUMMON_DEFS.find(x=>x.id==='ifrit'),'ai',t.q,t.r,0);G.hp=3;G.atk=140;G.oaTimer=40;window.__G=G;break}
// 앞선 흐름을 흉내 낸 기록
let p=50;s.log=[];for(let i=0;i<26;i++){const b=Math.max(8,Math.min(80,p+Math.round(Math.sin(i*1.7)*5-1.2)));s.log.push({r:1+(i>>2),team:i%2?'ai':'player',who:i%2?'발타자르':'가렌',act:'공격',hits:[],a:p,b});p=b}
window.__P=P;window.__A=A;P.oaTimer=0;g.camera.zoom=1.2;g.nextTurn();s.menuId=null;return g.powerState().pct}"""
srv=subprocess.Popen(['python3','-m','http.server','8153','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1);S=[];E=[];ok=True
def chk(n,v):
    global ok;ok&=bool(v);print('ok  ' if v else 'FAIL',n)
try:
  with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in((390,760),(360,600)):
      c=b.new_context(viewport={'width':w,'height':h},has_touch=True,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)))
      g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8153/hexa-aether/');g.wait_for_timeout(1300)
      def shot():
          g.screenshot(path='rv_.png');i=cv2.imread('rv_.png');S.append(cv2.copyMakeBorder(i,0,760-h,0,390-w,cv2.BORDER_CONSTANT))
      a=g.evaluate(SET);g.evaluate("()=>{__g.performAttack(__P,__G)}");g.wait_for_timeout(1500);r=g.evaluate("()=>[__g.powerState().pct,__g.state.mark&&__g.state.mark.flip,document.getElementById('flipBanner').className]");print(a,r);chk('역전 띠',a<=42 and r[0]>=52 and r[2]=='on');shot()
      g.wait_for_timeout(1900);g.evaluate("()=>{const s=__g.state;s.isBusy=false;__g.finishTurn()}");g.wait_for_timeout(200)
      g.evaluate("()=>{const s=__g.state;s.battleId=s.battleId;__g.hurt(__A,99);__g.checkVictory()}");k=g.evaluate("()=>{const k=__g.keyMoment(true);return [k.who,k.act,k.a,k.b,k.hits.length]}");print(k);chk('결정적 한 수',k[1] in('밀쳐내기','공격','등 뒤 공격') and k[3]>=52)
      g.wait_for_selector('#resultModal:not(.hidden)',timeout=9000);g.wait_for_timeout(500);shot()
      bx=g.evaluate("()=>{const r=document.querySelector('#resultModal>div').getBoundingClientRect();return [r.top,r.bottom,innerHeight]}");chk('화면 안',bx[0]>=0 and bx[1]<=bx[2])
      if h==760:
        g.evaluate(SET);g.evaluate("()=>{const s=__g.state;document.getElementById('resultModal').classList.add('hidden');s.mark.team='ai';s.mark.who='발타자르';s.mark.act='에테르 폭발';s.mark.p=46;s.log[s.log.length-1].b=46;s.mark.hp=new Map([[__P,22]]);__g.nextTurn();__g.hurt(__P,99);__g.checkVictory()}")
        g.wait_for_selector('#resultModal:not(.hidden)',timeout=9000);g.wait_for_timeout(500);shot()
    b.close()
finally:srv.kill()
print('pageerror' if E else '오류 없음',E[:2]);cv2.imwrite('rv.png',np.hstack(S))
