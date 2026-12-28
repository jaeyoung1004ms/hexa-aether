"""python3 sim.py <모드 duel|deck|camp> <판수/묶음> <출력.jsonl> [html]  — 판마다 한 줄 기록"""
import sys,json,time,random
from multiprocessing import Pool
from playwright.sync_api import sync_playwright
import os;NC=0;MODE,N,OUT=sys.argv[1],int(sys.argv[2]),sys.argv[3];F=sys.argv[4] if len(sys.argv)>4 else '/home/claude/hexa-aether/index.html'
src=open(F,encoding='utf-8').read()
old=open('/home/claude/t/prev7.html',encoding='utf-8').read()
OLD=old[old.index("    // 이동할 칸과 공격 대상을 점수로 비교해 선택."):old.index("    async function runAiUnit(u) {")]
for n in('planAction','planSkill','playUnit'):OLD=OLD.replace(n+'(',n+'Old(')
OLD=OLD.replace('SUMMON_DEFS','deckOf(u.team)')
import re
print('봇 소환 위치',OLD.count('spawnSummon('))if MODE=='camp' else None
OLD=re.sub(r'(spawnSummon\([^;]*\);)',r"\1 if (u.team === 'player') state.stats.summons++;",OLD)
def r(a,b,n=1):
    global src
    assert src.count(a)>=1,a[:90];src=src.replace(a,b,n)
r("    async function runAiUnit(u) {",OLD+"    async function runAiUnit(u) {")
r("const sleep = ms => new Promise(res => setTimeout(res, ms * slowK()));","const sleep = ms => Promise.resolve();")
r("      requestAnimationFrame(render);\n    }","    }")
r("    function updateHUD() {\n","    function updateHUD() { return;\n")
r("        if (u.team === 'player' && state.coach) {","        if (u.team === 'player') window.__bot(u);\n        else if (u.team === 'player' && state.coach) {")
r("      spawnSummon(def, u.team, tile.q, tile.r, u.facing);","      spawnSummon(def, u.team, tile.q, tile.r, u.facing); if (u.team === 'player') state.stats.summons++; __L.sum.push([u.team[0], def.id, state.turn]);")
r("        t.spring = false; u.hp =","        __L.ev.push(['spring', u.team[0]]); t.spring = false; u.hp =")
r("          skillCtx.gainMp(by, 6);","          skillCtx.gainMp(by, 6); __L.ev.push(['guard', by[0]]);")
r("      const bid = state.battleId, o = toppleLine(u, p), d","      __L.ev.push(['topple', u.team[0], toppleLine(u, p).hits.length, state.turn]); const bid = state.battleId, o = toppleLine(u, p), d")
r("        h.assistTurn = state.turn;","        __L.ev.push(['assist', h.team[0], state.turn]); h.assistTurn = state.turn;")
r("    function showDialogue(lines, after = null) {","    function showDialogue(lines, after = null) { if (after) after(); return;")
r("      state.lastEvent = id;","      __L.evs.push(id); state.lastEvent = id;")
r("    function startRound() {","    const __pw = t => state.units.reduce((n, u) => n + (u.hp > 0 && u.team === t && !u.isMaster ? u.hp * (u.atk + u.def * 0.5) : 0), 0);\n    function startRound() { __L.f.push(['player', 'ai'].map(t => { const m = masterUnit(t); return [m ? m.hp : 0, m ? m.maxHp : 1, __pw(t), countCrystals(t), mpOf(t), mpIncome(t)]; }));")
r("    // 안전한 초기화","    window.__g={CALLS,castCall,callable,skillForecast,BOONS,playUnitOld,playUnit,state,startBattle,finishTurn,CAMPAIGN_STAGES,MASTER_CLASSES,SUMMON_DEFS,MAP_PRESETS,MASTER_KIT,meta};window.__L={sum:[],ev:[],evs:[],f:[]};\n    // 안전한 초기화")
JS=r"""async([mode,jobs])=>{const g=__g,s=g.state,out=[];const pickN=(a,n)=>a.map(x=>[Math.random(),x]).sort((x,y)=>x[0]-y[0]).slice(0,n).map(x=>x[1]);
const base={};for(const k in g.MASTER_KIT)base[k]=g.MASTER_KIT[k].deck;let how='new';
window.__bot=async u=>{if(s.turn>=60){s.battleId++;s.isBusy=false;window.__stop=true;return}const b=s.battleId,stale=()=>b!==s.battleId;if(u.isMaster&&u.team==='player'&&s.calls>0&&s.callTurn!==s.turn&&how!=='nocall'){let B=null;const D=(a,b)=>(Math.abs(a.q-b.q)+Math.abs(a.r-b.r)+Math.abs(a.q+a.r-b.q-b.r))/2;for(const id of g.callable()){const k=g.CALLS[id];if(id==='paladin'){const v=u.hp<u.maxHp*.5?40:0;if(v&&(!B||v>B.v))B={v,k,t:u}}else if(k.targetType==='enemy'||id==='mage')for(const e of s.units)if(e.hp>0&&e.team==='ai'&&D(u,e)<=k.range){const f=g.skillForecast(u,k,e);if(!f)continue;const v=f.dmg*(e.isMaster?4:1)+(f.ko?(e.isMaster?999:14):0);if(v>=16&&(!B||v>B.v))B={v,k,t:e}}}if(B){window.__L.ev.push(['call',B.k.call,s.turn]);await g.castCall(u,B.k,s.map.get(B.t.q+','+B.t.r));if(stale()||s.gameOver)return}}
s.isBusy=true;await (how==='new'?g.playUnit(u,true,stale):g.playUnitOld(u,how==='old',stale));if(s.activeId===u.id)s.isBusy=false;if(!stale()&&!s.gameOver&&s.activeId===u.id&&u.hp>0)g.finishTurn(u.nextStance)};
for(const j of jobs){g.meta.master={hp:0,mp:0,spd:0};g.meta.elements={};g.meta.equippedRelic=null;window.__stop=false;window.__L={sum:[],ev:[],evs:[],f:[]};const o={p:j.p,a:j.a,st:j.st,b:{}};
 for(const k in base)g.MASTER_KIT[k].deck=base[k];let cfg;
 if(mode==='camp'){const st=g.CAMPAIGN_STAGES[j.st];how=j.how;o.how=how;for(let k=0;k<j.st;){const x=g.BOONS[Math.floor(Math.random()*g.BOONS.length)];if((o.b[x.id]||0)<x.max){o.b[x.id]=(o.b[x.id]||0)+1;k++}}cfg={mapId:st.mapId,size:st.size,shapeId:st.shapes,foe:st.foe,aiMasterId:st.bossId,mode:'campaign',stageId:st.id};o.a=st.bossId;g.meta.cleared=g.CAMPAIGN_STAGES.slice(0,j.st+1).map(x=>x.id)}
 else{how='new';const M=Object.keys(g.MAP_PRESETS);o.map=M[Math.floor(Math.random()*M.length)];o.size=Math.random()<.6?'S':'M';cfg={mapId:o.map,size:o.size,shapeId:'random',foe:{lv:1,hp:0,mp:0,units:0},aiMasterId:j.a};
  if(mode==='deck'){const ids=g.SUMMON_DEFS.map(d=>d.id);cfg.deck=pickN(ids,5);g.MASTER_KIT[j.a].deck=pickN(ids,5);if(j.a===j.p)cfg.deck=cfg.deck;o.dp=cfg.deck;o.da=g.MASTER_KIT[j.a].deck}}
 g.startBattle({mode:'free',...cfg,boons:o.b,playerMasterId:j.p});const first=s.activeId&&s.units.find(u=>u.id===s.activeId);o.first=first&&first.team[0];
 const t=Date.now();while(!s.gameOver&&!window.__stop&&Date.now()-t<30000)await new Promise(r=>setTimeout(r,0));
 o.win=!s.gameOver?0:s.units.some(u=>u.hp>0&&u.isMaster&&u.team==='player')?1:-1;o.r=s.turn;Object.assign(o,window.__L);o.stats={...s.stats};s.battleId++;out.push(o)}return out}"""
def run(jobs):
  with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_context(service_workers='block').new_page();errs=[]
    g.on('pageerror',lambda e:errs.append(str(e)));g.set_default_timeout(0)
    g.route('**/*',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8') if r.request.url.endswith('/hx/') else r.abort())
    g.goto('http://localhost/hx/');R=g.evaluate(JS,[MODE,jobs]);b.close();return R,errs[:3]
if __name__=='__main__':
  C=['warlord','summoner','thief','paladin','mage','ranger','assassin','eclipse'];t=time.time()
  J=[dict(p=p,st=st,how=h) for st in (map(int,os.environ['ST'].split()) if 'ST' in os.environ else range(12)) for p in C for h in (('old','naive') if not NC else ('old',)) for _ in range(N)] if MODE=='camp' else [dict(p=p,a=a) for p in C for a in C for _ in range(N)]
  random.shuffle(J);B=[J[i:i+40] for i in range(0,len(J),40)];E=set();n=0
  with Pool(3) as P,open(OUT,'w') as f:
    for R,e in P.imap_unordered(run,B):
      E|=set(e);n+=len(R)
      for o in R:f.write(json.dumps(o)+'\n')
  print(MODE,n,'판',round(time.time()-t),'초 오류',list(E))
