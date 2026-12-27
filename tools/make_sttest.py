# 끝맺는 자세 짝지은 실험: 같은 판에서 내 편의 자세 고르는 법만 바꿈(가운데=상황 보고 고름). sim.py를 고쳐 sttest_run.py를 만듦
#   python3 make_sttest.py && python3 sttest_run.py duel <반복 수> 결과.jsonl [html]   → padtest_rep.py 결과.jsonl
s=open('/home/claude/t/sim.py',encoding='utf-8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
r("window.__g={CALLS,","window.__g={CALLS,")
r("for(const j of jobs){","const seedRnd=a=>{Math.random=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};\nfor(const j of jobs){seedRnd(j.sc*1000+7);")
r("{sum:[],ev:[],evs:[],f:[]};const o={","{sum:[],ev:[],evs:[],f:[]};const o={pad:j.pad,sc:j.sc,rep:j.rep,")
r("o.map=M[Math.floor(Math.random()*M.length)];o.size=Math.random()<.6?'S':'M';","o.map=M[j.sc%M.length];o.size=j.sc%2?'S':'M';")
r("aiMasterId:j.a};\n","aiMasterId:j.a,seed:j.sc*31+j.rep*7919+5};\n")
r(" g.startBattle({mode:'free',"," seedRnd(j.sc*1000+j.rep*17+99);g.startBattle({mode:'free',")
r(" const t=Date.now();while"," const t=Date.now();while")
r("o.stats={...s.stats};","let B=0,D=0,L=0;for(const e of s.log)for(const h of e.hits)if(e.team==='player'){D+=h.n;if(h.boss)B+=h.n}else if(e.team==='ai')L+=h.n;o.boss=B;o.dealt=D;o.lost=L;o.sig=s.log.map(e=>e.b).join();o.cmd=window.__cmd.reduce((n,x)=>(n[x]=(n[x]||0)+1,n),{});o.gem=o.f.reduce((n,x)=>n+x[0][3]-x[1][3],0)/Math.max(1,o.f.length);delete o.f;delete o.ev;delete o.sum;delete o.evs;")
r("g.finishTurn(u.nextStance)};","""{let k=window.__pad,z=u.nextStance;if(u.team==='player'){const can=!u.hasActed,P=()=>{u.__r=(u.__r||window.__sc*7+j0*13+u.id*31)*48271%2147483647;return u.__r/2147483647};if(k==='없음')z=null;else if(k==='늘방어')z='guard';else if(k==='늘반격')z='counter';else if(k==='아무렇게나')z=[null,'guard','counter'][Math.floor(P()*3)];else if(k==='거꾸로')z=z==='guard'?'counter':z==='counter'?'guard':null;else if(k==='방어만')z=z==='guard'?z:null;else if(k==='반격만')z=z==='counter'?z:null;if(can)window.__cmd.push(z||'-')}g.finishTurn(z)}};""")
r("seedRnd(j.sc*1000+7);","seedRnd(j.sc*1000+7);window.__pad=j.pad;window.__sc=j.sc;window.j0=j.rep;window.__cmd=[];")
r('r("    // 안전한 초기화",','r("!u.hasActed && u.team !== \'wild\';","!u.hasActed && u.team !== \'wild\' && !(window.__pad === \'없음\' && u.team === \'player\');")\nr("    // 안전한 초기화",')
i=s.index("  J=[dict(p=p,st=st");j=s.index("\n",i)
s=s[:i]+"""  PAD=(os.environ.get('PADS') or '가운데 없음 아무렇게나 늘방어 늘반격 거꾸로').split()
  J=[dict(p=p,a=a,sc=i,rep=k,pad=q) for i,(p,a) in enumerate((p,a) for p in C for a in C) for k in range(N) for q in PAD]+[dict(p=C[i%8],a=C[i%8],sc=i%8*9,rep=0,pad='가운데') for i in range(8)]"""+s[j:]
open('/home/claude/t/sttest_run.py','w',encoding='utf-8').write(s)
