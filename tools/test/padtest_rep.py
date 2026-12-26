import json,sys,random
from collections import defaultdict
R=[json.loads(l) for l in open(sys.argv[1])];W=defaultdict(dict);same=defaultdict(list)
for o in R:
    k=(o['sc'],o['rep']);p=o['pad'];same[k,p].append(o['sig']);W[k][p]=o
print(len(R),'재현',sum(len(set(v))==1 for v in same.values() if len(v)>1),'/',sum(len(v)>1 for v in same.values()))
N=[]
for o in R:
    if o['pad'] not in N:N.append(o['pad'])
N.sort(key=lambda p:p!='가운데')
K=[k for k in W if len(W[k])==len(N)];A=lambda p,f:sum(f(W[k][p]) for k in K)/len(K)
print('짝지은 판',len(K))
for p in N:
    d=[(W[k][p]['win']>0)-(W[k]['가운데']['win']>0) for k in K];m=sum(d)/len(d);se=(sum((x-m)**2 for x in d)/len(d)/len(d))**.5
    print(f"{p:10} 승률 {100*A(p,lambda o:o['win']>0):.0f} 가운데와 차이 {100*m:+.0f}±{196*se:.0f} | 결과가 바뀐 판 {100*sum(x!=0 for x in d)/len(d):.0f}% | 라운드 {A(p,lambda o:o['r']):.1f} 마정석 차 {A(p,lambda o:o['gem']):+.2f} 소환사 피해 비율 {100*A(p,lambda o:o['boss']/max(1,o['dealt'])):.0f}% 받은 피해/R {A(p,lambda o:o['lost']/o['r']):.2f} 준 피해/R {A(p,lambda o:o['dealt']/o['r']):.2f}")
# 상황(상대·맵)마다 답이 다른가: 절반으로 제일 나은 위치를 고르고 나머지 절반으로 확인
sc=sorted({k[0] for k in K});reps=sorted({k[1] for k in K});G=B=0;T=60;random.seed(1)
for _ in range(T):
    h=set(random.sample(reps,len(reps)//2))
    for c in sc:
        s=lambda p,H:sum(W[c,q][p]['win']>0 for q in H if (c,q) in W and p in W[c,q])/len(H)
        o=[q for q in reps if q not in h];mx=max(s(p,h) for p in N);best=random.choice([p for p in N if s(p,h)==mx]);G+=s(best,o);B+=s('가운데',o)
print('상황별로 고른 위치',round(100*G/T/len(sc)),'% / 늘 가운데',round(100*B/T/len(sc)),'%')

if '때맞춰' in N and '아무때나' in N:
    d=[(W[k]['때맞춰']['win']>0)-(W[k]['아무때나']['win']>0) for k in K];m=sum(d)/len(d);se=(sum((x-m)**2 for x in d)/len(d)/len(d))**.5;print(f'때맞춰 - 아무때나 {100*m:+.0f}±{196*se:.0f}')
