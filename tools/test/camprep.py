import json,sys
R=[json.loads(l) for l in open(sys.argv[1])]
for h in('old','naive'):
    print(h,[round(100*sum(o['win']>0 for o in Q)/max(1,len(Q))) for st in range(12) for Q in [[o for o in R if o['st']==st and o['how']==h and (st<11 or o['p']=='summoner' or 'all' in sys.argv)]]])
print('부르기/판',sum(e[0]=='call' for o in R for e in o['ev'])/len(R),'라운드',sum(o['r'] for o in R)/len(R))
