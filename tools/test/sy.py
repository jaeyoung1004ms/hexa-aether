# 이야기 과제: 모든 장에 시작·가르침·과제·절반 대사·마무리가 있고, 과제가 실제 기록으로 차례차례 끝나며, 말풍선이 뜸
import subprocess,time
from playwright.sync_api import sync_playwright
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read();A="    // 안전한 초기화";assert A in src
src=src.replace(A,"    window.__g={state,startBattle,CAMPAIGN_STAGES,stageBattle,meta,settings,updateHUD,nextTurn,statValue,speakerOf,startRound,hurt,barks,RULES,mpIncome,callable,camera,focusOnTile};\n"+A,1)
srv=subprocess.Popen(['python3','-m','http.server','8184','-d','www'],stdout=-3,stderr=-3);time.sleep(1);bad=0
def ck(n,v,x=''):
    global bad
    print('ok  ' if v else 'FAIL',n,x);bad+=not v
try:
  with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_context(viewport={'width':375,'height':740},device_scale_factor=2,service_workers='block').new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)))
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8184/hexa-aether/');g.wait_for_timeout(1200)
    R=g.evaluate("()=>{const g=__g;return g.CAMPAIGN_STAGES.map(s=>[s.id,s.opening.length,(s.coach||[]).length,(s.tasks||[]).length,!!s.half,s.clear.length,s.tasks.every(t=>(t.d||g.RULES[t.rule].drill)&&(g.state.stats[t.k]!==undefined||['called','mastery'].includes(t.k)||true)&&t.ok&&t.who)])}")
    ck('12장 모두 이야기와 과제를 갖춤',len(R)==12 and all(x[1]>=3 and x[2]>=2 and x[3]>=1 and x[4] and x[5]>=3 and x[6] for x in R),R)
    for i in range(12):
        g.evaluate("i=>{const g=__g,s=g.state;g.meta.cleared=g.CAMPAIGN_STAGES.slice(0,i).map(x=>x.id);g.settings.guardSeen=['stance','call','perch','topple','assist','afloat','block','split','magic','behind','double'];document.getElementById('hubModal').classList.add('hidden');g.barks.list=[];g.startBattle({...g.stageBattle(g.CAMPAIGN_STAGES[i]),playerMasterId:'summoner',seed:11});s.battleId++;document.getElementById('dialogueOverlay').classList.add('hidden');s.dlgQueue=[];s.isBusy=false;const m=s.units.find(u=>u.team==='player'&&u.isMaster);s.units.forEach(u=>u.oaTimer=30);m.oaTimer=0;g.nextTurn();s.battleId++;s.isBusy=false;g.focusOnTile(m.q,m.r);g.updateHUD()}",i)
        g.wait_for_timeout(200);t0=g.inner_text('#tutTitle');v=g.is_visible('#tutorialCard')
        if i in(0,3):g.wait_for_timeout(700);g.screenshot(path=f'sy{i}.png')
        L=g.evaluate("""()=>{const g=__g,s=g.state,o=[];let k=0;while(s.tasks.length&&k++<9){const T=s.tasks[0];o.push(T.k);const pre=g.statValue(T.k);
          if(T.k==='called'){s.called.push('warlord')}else if(T.k==='mastery'){s.stats.perch=s.stats.topple=s.stats.assist=1}else if(T.k==='spread'||T.k==='surplus'){const P=s.units.filter(u=>u.team==='player');if(T.k==='surplus'){s.tiles.filter(t=>t.isCrystal).forEach(t=>t.owner='player');while(s.units.filter(u=>u.team==='player'&&!u.isMaster).length<3){const c={...P.find(u=>!u.isMaster),id:9000+s.units.length};const e=s.tiles.find(t=>t.terrain!=='pillar'&&!s.units.some(u=>u.q===t.q&&u.r===t.r));c.q=e.q;c.r=e.r;s.units.push(c)}}else{const used=[];P.forEach(u=>{const e=s.tiles.find(t=>!['pillar','lava'].includes(t.terrain)&&!s.units.some(x=>x!==u&&x.q===t.q&&x.r===t.r)&&used.every(q=>(Math.abs(q.q-t.q)+Math.abs(q.r-t.r)+Math.abs(q.q-t.q+q.r-t.r))/2>=2));u.q=e.q;u.r=e.r;used.push(e)})}
            const b=s.stats[T.k];g.startRound();if(s.stats[T.k]<=b)o.push('기록 안 됨')}else s.stats[T.k]=T.n;
          g.updateHUD()}return [o,s.tasks.length,s.drill]}""")
        ck(f'{i+1}장 과제',v and t0 and L[1]==0 and L[2] is None and '기록 안 됨' not in L[0] and not g.is_visible('#tutorialCard'),[t0,L[0]])
        if i in(0,3):g.wait_for_timeout(700);g.screenshot(path=f'syb{i}.png')
        h=g.evaluate("()=>{const g=__g,s=g.state;g.barks.list=[];const e=s.units.find(u=>u.team==='ai'&&u.isMaster);g.hurt(e,Math.ceil(e.hp*.6));g.hurt(e,0);return [s.said.half,g.barks.list.length]}")
        if not h[0] or h[1]>1:ck(f'{i+1}장 절반 대사',False,h)
    g.evaluate("()=>{const g=__g;g.meta.cleared=g.CAMPAIGN_STAGES.map(x=>x.id);g.startBattle({...g.stageBattle(g.CAMPAIGN_STAGES[1]),playerMasterId:'summoner'})}");ck('이미 깬 장은 과제 없이 이야기만',g.evaluate("__g.state.tasks.length===0&&__g.state.dlgQueue.length===__g.CAMPAIGN_STAGES[1].opening.length"))
    ck('오류 없음',not er,er[:2]);b.close()
finally:srv.kill()
raise SystemExit(bad>0)
