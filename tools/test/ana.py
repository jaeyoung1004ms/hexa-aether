import json,sys,collections as C
D=lambda f:[json.loads(l) for l in open(f)]
pc=lambda w,n:f"{100*w/max(1,n):.0f}%({n})"
def duel(f):
  R=D(f);T=[x for x in R if x['win']];print(f,len(R),'판, 무승부(60R)',len(R)-len(T),'평균',round(sum(x['r'] for x in R)/len(R),1),'R')
  print('player쪽 승률',pc(sum(x['win']>0 for x in T),len(T)),'| 먼저 행동한 쪽',pc(sum((x['win']>0)==(x['first']=='p') for x in T),len(T)))
  for z in 'SM':q=[x['r'] for x in R if x['size']==z];print(z,'라운드 중앙',sorted(q)[len(q)//2],'무승부',sum(1 for x in R if x['size']==z and not x['win']))
  m=C.defaultdict(lambda:[0,0])
  for x in T:
    if x['p']==x['a']:continue
    m[x['p']][0]+=x['win']>0;m[x['p']][1]+=1;m[x['a']][0]+=x['win']<0;m[x['a']][1]+=1
  print('캐릭터',{k:pc(*v) for k,v in sorted(m.items(),key=lambda i:-i[1][0]/i[1][1])})
  K=[k for k in m];mu={}
  for a in K:
    for b in K:
      if a!=b:
        q=[x for x in T if {x['p'],x['a']}=={a,b}];mu[a,b]=sum((x['win']>0)==(x['p']==a) for x in q)/max(1,len(q))
  print('치우친 대결',[(a,b,f'{100*v:.0f}%') for (a,b),v in sorted(mu.items(),key=lambda i:-i[1])[:8]])
  s=C.defaultdict(lambda:[0,0]);d=C.defaultdict(lambda:[0,0]);n=C.Counter()
  for x in T:
    for t,i,_ in x['sum']:n[i]+=1
    for side,key in(('p','dp'),('a','da')):
      w=(x['win']>0)==(side=='p')
      for i in {i for t,i,_ in x['sum'] if t==side}:s[i][0]+=w;s[i][1]+=1
      for i in x.get(key) or []:d[i][0]+=w;d[i][1]+=1
  tot=sum(n.values());print('소환 비중',{k:f'{100*v/tot:.0f}%' for k,v in n.most_common()});print('부른 쪽 승률',{k:pc(*v) for k,v in sorted(s.items(),key=lambda i:-i[1][0]/i[1][1])})
  if d:print('덱에 있을 때 승률',{k:pc(*v) for k,v in sorted(d.items(),key=lambda i:-i[1][0]/i[1][1])})
  e=C.defaultdict(lambda:[0,0]);c=C.Counter(i for x in R for i in x['evs'])
  for x in T:
    for k,t in x['ev']:e[k][0]+=(x['win']>0)==(t=='p');e[k][1]+=t in 'pa'
  print('이벤트 발생',dict(c),'얻은 비율',{k:pc(v[1],c[k]) for k,v in e.items()},'얻은 쪽 승률',{k:pc(*v) for k,v in e.items()})
def camp(f):
  R=D(f)
  for h in('old','naive'):
    print('전략형' if h=='old' else '단순형',{i+1:pc(sum(x['win']>0 for x in q),len(q)) for i in range(12) for q in [[x for x in R if x['st']==i and x['how']==h]]})
  O=[x for x in R if x['how']=='old'];print('라운드',{i+1:sorted(x['r'] for x in O if x['st']==i)[sum(x['st']==i for x in O)//2] for i in range(12)},'무승부',{i+1:sum(x['st']==i and not x['win'] for x in O) for i in range(12)})
  for p in sorted({x['p'] for x in R},key=lambda p:-sum(x['win']>0 for x in O if x['p']==p)):print(f'{p:9}',pc(sum(x['win']>0 for x in O if x['p']==p),sum(x['p']==p for x in O)),' '.join(f"{100*sum(x['win']>0 for x in q)/max(1,len(q)):3.0f}" for i in range(12) for q in [[x for x in O if x['st']==i and x['p']==p]]))
  # 강화 효과: 같은 장 안에서 있을 때-없을 때
  ids={b for x in O for b in x['b']};res={}
  for b in ids:
    dsum=w=0
    for i in range(1,12):
      a=[x['win']>0 for x in R if x['st']==i and b in x['b']];c=[x['win']>0 for x in R if x['st']==i and b not in x['b']]
      if a and c:k=len(a)*len(c)/(len(a)+len(c));dsum+=k*(sum(a)/len(a)-sum(c)/len(c));w+=k
    res[b]=100*dsum/w
  print('강화별 승률 변화(%p)',{k:round(v,1) for k,v in sorted(res.items(),key=lambda i:-i[1])})
camp(sys.argv[2]) if sys.argv[1]=='camp' else duel(sys.argv[2])
