# 작전판 짝지은 실험: 같은 맵·캐릭터·정령·난수로 점의 위치만 바꿔 대전. sim.py를 고쳐 cmdtest_run.py를 만듦
#   python3 make_padtest.py && python3 cmdtest_run.py duel <반복 수> 결과.jsonl [html]   → padtest_rep.py 결과.jsonl
s=open('/home/claude/t/sim.py',encoding='utf-8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
r("window.__g={CALLS,","window.__g={useCommand,planStyle,powerState,CALLS,")
r("for(const j of jobs){","const seedRnd=a=>{Math.random=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};\nfor(const j of jobs){seedRnd(j.sc*1000+7);")
r("{sum:[],ev:[],evs:[],f:[]};const o={","{sum:[],ev:[],evs:[],f:[]};const o={pad:j.pad,sc:j.sc,rep:j.rep,")
r("o.map=M[Math.floor(Math.random()*M.length)];o.size=Math.random()<.6?'S':'M';","o.map=M[j.sc%M.length];o.size=j.sc%2?'S':'M';")
r("aiMasterId:j.a};\n","aiMasterId:j.a,seed:j.sc*31+j.rep*7919+5};\n")
r(" g.startBattle({mode:'free',"," seedRnd(j.sc*1000+j.rep*17+99);g.startBattle({mode:'free',")
r(" const t=Date.now();while"," s.coach={style:g.planStyle({spirit:'match',boss:'back'},{x:0,y:0},[]),take:false,hands:0,manual:null,speed:1,paused:false,hold:false,told:'',used:[]};const t=Date.now();while")
r("o.stats={...s.stats};","let B=0,D=0,L=0;for(const e of s.log)for(const h of e.hits)if(e.team==='player'){D+=h.n;if(h.boss)B+=h.n}else if(e.team==='ai')L+=h.n;o.boss=B;o.dealt=D;o.lost=L;o.sig=s.log.map(e=>e.b).join();o.cmd=window.__cmd;o.gem=o.f.reduce((n,x)=>n+x[0][3]-x[1][3],0)/Math.max(1,o.f.length);delete o.f;delete o.ev;delete o.sum;delete o.evs;")
r("s.isBusy=true;await (how==='new'","""if(s.coach){const k=window.__pad,w=g.powerState().pct,A=s.units.filter(x=>x.hp>0),E=A.find(x=>x.isMaster&&x.team==='ai'),P=A.find(x=>x.isMaster&&x.team==='player'),M=A.filter(x=>x.team==='player'),F=A.filter(x=>x.team==='ai'),D=(a,b)=>(Math.abs(a.q-b.q)+Math.abs(a.r-b.r)+Math.abs(a.q+a.r-b.q-b.r))/2,hit=(a,b)=>D(a,b)<=(a.move||3)+(a.range||1);
 const use=id=>{if(g.useCommand(id))window.__cmd.push([id,s.turn,w])};
 if(E&&P){const canHit=M.filter(m=>F.some(f=>hit(m,f))).length,onBoss=M.filter(m=>hit(m,E)).length,onMe=F.filter(f=>hit(f,P)).length,weHit=F.filter(f=>M.some(m=>hit(f,m))).length;
 const good={charge:canHit>=3&&canHit>=weHit,hold:weHit>=3&&(w<46||onMe>=2),strike:onBoss>=2&&(E.hp<=E.maxHp*.75||onBoss>=3)},only=k.split('_')[1];
 const L=only?[only]:['strike','charge','hold'];
 if(k.startsWith('때맞춰')){for(const id of L)if(good[id])use(id)}
 else if(k.startsWith('엉뚱한때')){for(const id of L)if(!good[id]&&(id==='strike'?onBoss===0:id==='charge'?canHit===0:weHit===0))use(id)}
 else if(k.startsWith('바로'))L.forEach(id=>use(id));
 else if(k.startsWith('아무때나'))L.forEach((id,i)=>{const at=2+((window.__sc*7+j0*5+i*6)%16);if(s.turn>=at)use(id)})}}
s.isBusy=true;await (how==='new'""")
r("seedRnd(j.sc*1000+7);","seedRnd(j.sc*1000+7);window.__pad=j.pad;window.__sc=j.sc;window.j0=j.rep;window.__cmd=[];")
i=s.index("  J=[dict(p=p,st=st");j=s.index("\n",i)
s=s[:i]+"""  PAD=(os.environ.get('PADS') or '가운데 바로 아무때나 때맞춰 엉뚱한때').split()
  J=[dict(p=p,a=a,sc=i,rep=k,pad=q) for i,(p,a) in enumerate((p,a) for p in C for a in C) for k in range(N) for q in PAD]+[dict(p=C[i%8],a=C[i%8],sc=i%8*9,rep=0,pad='가운데') for i in range(8)]"""+s[j:]
open('/home/claude/t/cmdtest_run.py','w',encoding='utf-8').write(s)
