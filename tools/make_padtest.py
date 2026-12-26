# 작전판 짝지은 실험: 같은 맵·캐릭터·정령·난수로 점의 위치만 바꿔 대전. sim.py를 고쳐 padtest_run.py를 만듦
#   python3 make_padtest.py && python3 padtest_run.py duel <반복 수> 결과.jsonl [html]   → padtest_rep.py 결과.jsonl
s=open('/home/claude/t/sim.py',encoding='utf-8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
r("window.__g={CALLS,","window.__g={coachPower,planStyle,powerState,CALLS,")
r("for(const j of jobs){","const seedRnd=a=>{Math.random=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};\nfor(const j of jobs){seedRnd(j.sc*1000+7);")
r("{sum:[],ev:[],evs:[],f:[]};const o={","{sum:[],ev:[],evs:[],f:[]};const o={pad:j.pad,sc:j.sc,rep:j.rep,")
r("o.map=M[Math.floor(Math.random()*M.length)];o.size=Math.random()<.6?'S':'M';","o.map=M[j.sc%M.length];o.size=j.sc%2?'S':'M';")
r("aiMasterId:j.a};\n","aiMasterId:j.a,seed:j.sc*31+j.rep*7919+5};\n")
r(" g.startBattle({mode:'free',"," seedRnd(j.sc*1000+j.rep*17+99);g.startBattle({mode:'free',")
r(" const t=Date.now();while"," s.coach={style:g.planStyle({spirit:'match',boss:'back'},{x:0,y:0},[]),take:false,hands:0,manual:null,speed:1,paused:false,hold:false,told:''};const t=Date.now();while")
r("o.stats={...s.stats};","let B=0,D=0,L=0;for(const e of s.log)for(const h of e.hits)if(e.team==='player'){D+=h.n;if(h.boss)B+=h.n}else if(e.team==='ai')L+=h.n;o.boss=B;o.dealt=D;o.lost=L;o.sig=s.log.map(e=>e.b).join();o.gem=o.f.reduce((n,x)=>n+x[0][3]-x[1][3],0)/Math.max(1,o.f.length);delete o.f;delete o.ev;delete o.sum;delete o.evs;")
r("s.isBusy=true;await (how==='new'","""if(s.coach){const N={가운데:[0,0],공격:[0,1],총공격:[.7,.7],소환사:[1,0],빈틈:[.7,-.7],방어:[0,-1],진지:[-.7,-.7],마정석:[-1,0],영토:[-.7,.7]},k=window.__pad,w=g.powerState().pct,E=s.units.find(x=>x.isMaster&&x.team==='ai');
 const q=N[k]||N[k==='초반마정석후반소환사'?(s.turn<=6?'마정석':'소환사'):k==='밀리면방어앞서면공격'?(w<40?'진지':w>60?'총공격':'마정석'):k==='앞서면방어밀리면공격'?(w<40?'총공격':w>60?'진지':'마정석'):k==='반대로'?(E&&E.hp<=E.maxHp*.55?'마정석':'총공격'):k==='판읽기'?(E&&E.hp<=E.maxHp*.5?'소환사':s.turn<=8?'마정석':w<38?'진지':'영토'):k==='판읽기2'?(E&&E.hp<=E.maxHp*.5?'총공격':s.turn<=8?'마정석':w<38?'방어':'공격'):k==='아무때나'?['공격','총공격','소환사','방어','진지','마정석','영토'][(s.turn*5+(window.__sc|0))%7]:(E&&E.hp<=E.maxHp*.55?'총공격':'마정석')];s.coach.pad={x:q[0],y:q[1]};if(!s.coach.pw)g.coachPower();s.coach.style=g.planStyle({spirit:'match',boss:'back'},{x:q[0],y:q[1]},[])}
s.isBusy=true;await (how==='new'""")
r("seedRnd(j.sc*1000+7);","seedRnd(j.sc*1000+7);window.__pad=j.pad;window.__sc=j.sc;")
i=s.index("  J=[dict(p=p,st=st");j=s.index("\n",i)
s=s[:i]+"""  PAD=(os.environ.get('PADS') or '가운데 공격 총공격 소환사 빈틈 방어 진지 마정석 영토').split()
  J=[dict(p=p,a=a,sc=i,rep=k,pad=q) for i,(p,a) in enumerate((p,a) for p in C for a in C) for k in range(N) for q in PAD]+[dict(p=C[i%8],a=C[i%8],sc=i%8*9,rep=0,pad='가운데') for i in range(8)]"""+s[j:]
open('/home/claude/t/padtest_run.py','w',encoding='utf-8').write(s)
