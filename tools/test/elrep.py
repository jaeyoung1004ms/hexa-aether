import json,sys
C=['warlord','summoner','thief','paladin','mage','ranger','assassin','eclipse'];R=[json.loads(l) for l in open(sys.argv[1])]
for m in sorted({o['map'] for o in R}):
    Q=[o for o in R if o['map']==m];w={c:[0,0] for c in C}
    for o in Q:
        if o['p']==o['a'] or not o['win']:continue
        w[o['p']][o['win']>0]+=1;w[o['a']][o['win']<0]+=1
    print(m,len(Q),{c:round(100*b/max(1,a+b)) for c,(a,b) in w.items()},'라운드',round(sum(o['r'] for o in Q)/len(Q),1),'무승부',sum(o['win']==0 for o in Q),'선공승',round(100*sum((o['win']>0)==(o['first']=='p') for o in Q if o['win'])/len(Q)))
