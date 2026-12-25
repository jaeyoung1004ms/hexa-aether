import json
R=[json.loads(l) for l in open('pad.jsonl')];z=lambda v:0 if v<-.34 else 2 if v>.34 else 1
print(len(R),'승률',round(100*sum(o['win']>0 for o in R)/len(R)))
for y,n in((2,'공격'),(1,'중간'),(0,'방어')):
    print(n,[(round(100*sum(o['win']>0 for o in Q)/len(Q)),len(Q),round(sum(o['r'] for o in Q)/len(Q),1)) for x in range(3) for Q in [[o for o in R if z(o['pad']['x'])==x and z(o['pad']['y'])==y]]])
for k in('spirit','boss'):
    print(k,{v:round(100*sum(o['win']>0 for o in Q)/len(Q)) for v in {o['plan'][k] for o in R} for Q in [[o for o in R if o['plan'][k]==v]]})
if 'ord' in R[0]:
    A=lambda Q,k:round(sum(o[k] for o in Q)/len(Q),2)
    for k in('없음','land','line','weak','pack','flank'):
        Q=[o for o in R if (k in o['ord'] if k!='없음' else not o['ord'])];print(k,len(Q),'승률',round(100*sum(o['win']>0 for o in Q)/len(Q)),'뒤치기',A(Q,'sb'),'기둥',A(Q,'st'),'좋은 칸 공격',A(Q,'sf'),'처치',A(Q,'sk'),'밀쳐 피해',A(Q,'sp'))
