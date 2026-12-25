import json
from collections import defaultdict
R=[json.loads(l) for l in open('plan.jsonl')];print(len(R),'승률',round(100*sum(o['win']>0 for o in R)/len(R)),'라운드',round(sum(o['r'] for o in R)/len(R),1),'무승부',sum(o['win']==0 for o in R))
W=defaultdict(lambda:[0,0,0])
for o in R:
    for k,v in o['plan'].items():W[k,v][0]+=1;W[k,v][1]+=o['win']>0;W[k,v][2]+=o['r']
for k,(n,w,r) in sorted(W.items()):print(*k,n,round(100*w/n),'% 라운드',round(r/n,1))
V=defaultdict(lambda:[0,0])
for o in R:x=V[o['plan']['goal'],o['p']];x[0]+=1;x[1]+=o['win']>0
print({k:round(100*w/n) for k,(n,w) in V.items()})
