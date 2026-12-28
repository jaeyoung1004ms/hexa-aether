# 튜토리얼 캠페인: 규칙이 배우는 장부터 열리는지, 적의 시범 → 설명 → 실습 카드·화살표 → 완료. cp.png 생성
import subprocess,time,json
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace("    // 안전한 초기화","    window.__g={state,startBattle,CAMPAIGN_STAGES,RULES,ruleOn,rulesFor,stageBattle,generateMap,meta,settings,openPage,openPick,camera,nextTurn,selectActive,getReachable,HEX_DIRS,updateHUD,drill:()=>drillSpots.list.length};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8150','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1);S=[];E=[];bad=0
def ck(n,v,x=''):
    global bad;bad+=not v;print('ok  ' if v else 'FAIL',n,x)
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':760},has_touch=True,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)))
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8150/hexa-aether/')
    g.evaluate("localStorage.setItem('hexa_aether_settings','{\"introSeen\":true}')");g.reload();g.wait_for_timeout(1200)
    shot=lambda:(g.screenshot(path='cp_.png'),S.append(cv2.imread('cp_.png')))
    R=g.evaluate("()=>{const g=__g;g.meta.cleared=[];return g.CAMPAIGN_STAGES.map(s=>[...g.rulesFor(s.id)].length)}");ck('장마다 열리는 규칙 수',R==[1,2,3,3,4,4,4,4,4,5,5,5],R)
    ck('깬 규칙은 앞 장에서도 열림',g.evaluate("()=>{const g=__g;g.meta.cleared=['stage_2'];const r=[...g.rulesFor('stage_1')].join();g.meta.cleared=[];return r}")=='afloat,guard')
    # 지형이 실습에 충분한지
    T=g.evaluate("""()=>{const g=__g,D=(a,b)=>(Math.abs(a.q-b.q)+Math.abs(a.r-b.r)+Math.abs(a.q-b.q+a.r-b.r))/2,o={};for(const [id,f] of [['stage_3',t=>t.height>=2&&t.terrain!=='pillar'],['stage_5',t=>t.terrain==='pillar'],['stage_8',t=>t.terrain==='water']]){const s=g.CAMPAIGN_STAGES.find(x=>x.id===id);const L=[];for(let k=0;k<60;k++){const m=g.generateMap(s.mapId,s.shapes[k%s.shapes.length],s.size,k*7+1);L.push(Math.min(...m.tiles.filter(f).map(t=>D(t,m.player)),99))}L.sort((a,b)=>a-b);o[id]=[L[30],L[54],L[59]]}return o}""");print('내 시작점에서 가까운 배울 칸(중간값·90%·최대)',T)
    g.evaluate("__g.openPage('campaign')");g.wait_for_timeout(300);shot()
    for n in(2,3,5,10):
      sid=f'stage_{n}';i=n-1
      g.evaluate("i=>{const g=__g;g.meta.cleared=g.CAMPAIGN_STAGES.slice(0,i).map(s=>s.id);g.settings.guardSeen=[];g.openPick(g.stageBattle(g.CAMPAIGN_STAGES[i]))}",i);g.wait_for_timeout(250)
      if n==5:shot()
      g.evaluate("i=>{const g=__g;document.getElementById('hubModal').classList.add('hidden');g.startBattle({...g.stageBattle(g.CAMPAIGN_STAGES[i]),playerMasterId:'summoner'})}",i);g.wait_for_timeout(300);g.tap('#dlgSkipBtn');g.wait_for_timeout(1250);shot()
      g.wait_for_selector('#dialogueOverlay:not(.hidden)',timeout=9000);g.wait_for_timeout(700)
      if n==5:shot()
      g.tap('#dlgSkipBtn');g.wait_for_timeout(1700)
      rule=g.evaluate("__g.state.drill");pal=g.evaluate("i=>{const g=__g,s=g.state;const id=g.CAMPAIGN_STAGES[i].gift[0];const u=s.units.find(u=>u.team==='player'&&u.defId===id);return !!u}",i)
      # 동료 차례로 만들어 실습 화살표 확인
      g.evaluate("i=>{const g=__g,s=g.state;s.battleId++;const u=s.units.find(u=>u.team==='player'&&u.defId===g.CAMPAIGN_STAGES[i].gift[0]);s.isBusy=false;s.units.forEach(x=>x.oaTimer=30);u.oaTimer=0;s.menuId=null;g.nextTurn();g.updateHUD()}",i);g.wait_for_timeout(1500);shot()
      ck(sid,rule==g.evaluate("i=>__g.CAMPAIGN_STAGES[i].rule",i) and pal and g.is_visible('#tutorialCard'),[rule,'화살표',g.evaluate("__g.drill()")])
      n0=g.evaluate("()=>{const g=__g,n=g.state.tasks.length;g.state.stats[g.RULES[g.state.drill].k]=1;g.updateHUD();return n}");ck(' 완료',g.evaluate("__g.state.drill")==('afloat' if n==2 else None) and g.evaluate("__g.state.tasks.length")==n0-1,g.inner_text('#eventBanner').split('\n')[0])
    g.evaluate("()=>{const g=__g;g.meta.cleared=['stage_1','stage_2'];g.meta.goals={stage_1:[0]};g.meta.boons={hp:1};g.meta.shards=77;g.state.gameOver=true;document.getElementById('hubModal').classList.remove('hidden');g.openPage('settings')}");g.wait_for_timeout(300)
    g.tap('#resetCampBtn');ck('초기화 확인 단계',g.evaluate("__g.meta.cleared.length")==2 and g.inner_text('#resetCampBtn')=='지우기');g.screenshot(path='rs.png');g.tap('#resetCampBtn')
    ck('초기화 실행',g.evaluate("(()=>{const m=JSON.parse(localStorage.getItem('hexa_aether_meta_v3'));return [m.cleared.length,Object.keys(m.goals).length,Object.keys(m.boons).length,m.shards].join()})()")=='0,0,0,77')
    b.close()
finally:srv.kill()
print('pageerror' if E else '오류 없음',E[:3]);S=S[:14]+[S[0]*0]*(14-len(S[:14]));cv2.imwrite('cp.png',np.vstack([np.hstack(S[:7]),np.hstack(S[7:14])]))
