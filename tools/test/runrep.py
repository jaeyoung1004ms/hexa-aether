import json,sys
R=[json.loads(l) for l in open('run.jsonl')];T=sum(o['win']>0 for o in R)/len(R);P=[]
for w in range(13):
    Q=[o for o in R if o['w']==w];P.append(sum(o['win']>0 for o in Q)/len(Q))
print(len(R),'승수별 승률',[round(100*p) for p in P]);S=1;E=0
for p in P:S*=p;E+=S
print('평균 연승',round(E,2))
base={w:P[w] for w in range(13)};D={}
for o in R:
    for c,n in o['b'].items():D.setdefault(c,[0,0]);D[c][0]+=1;D[c][1]+=(o['win']>0)-base[o['w']]
print('카드 효과(%p)',{c:(round(100*b/a),a) for c,(a,b) in sorted(D.items(),key=lambda x:-x[1][1]/x[1][0])})
