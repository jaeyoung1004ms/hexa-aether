# 자세 실험 요약: python3 st_rep.py 결과.jsonl ...  (가운데=상황 보고 고름, 나머지와 짝지어 비교)
import json,sys
from collections import defaultdict,Counter
for fn in sys.argv[1:]:
    W=defaultdict(dict);C=defaultdict(Counter);ps=[]
    for l in open(fn):
        o=json.loads(l);p=o['pad'];W[o['sc'],o['rep']][p]=o
        if p not in ps:ps.append(p)
        for k,v in o['cmd'].items():C[p][k]+=v
    K=[k for k in W if len(W[k])==len(ps)];print(fn,'짝',len(K))
    w=lambda k,p:W[k][p]['win']>0
    for p in sorted(ps,key=lambda p:p!='가운데'):
        d=[w(k,'가운데')-w(k,p) for k in K];m=sum(d)/len(d);se=(sum((x-m)**2 for x in d)/len(d)/len(d))**.5;n=sum(C[p].values())
        print(f"  {p:6} 승률 {100*sum(w(k,p) for k in K)/len(K):.0f} | 잘 고른 쪽 - 이쪽 {100*m:+.0f}±{196*se:.0f} | 라운드 {sum(W[k][p]['r'] for k in K)/len(K):.1f} | 방어 {100*C[p]['guard']/n:.0f}% 반격 {100*C[p]['counter']/n:.0f}%")
