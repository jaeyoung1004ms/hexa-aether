# 세력 막대 가중치 맞추기: python3 fit.py <sim.py duel 결과.jsonl>
import json,numpy as np,sys
def load(f):return [json.loads(l) for l in open(f)]
C=['warlord','summoner','thief','paladin','mage','ranger','assassin','eclipse']
FS=sys.argv[1:] or ['new.jsonl']
for f in FS:
    R=load(f);w={c:[0,0] for c in C}
    for o in R:
        if o['p']==o['a'] or not o['win']:continue
        w[o['p']][o['win']>0]+=1;w[o['a']][o['win']<0]+=1
    print(f,len(R),'승률',{c:round(100*b/(a+b)) for c,(a,b) in w.items()},'라운드',np.mean([o['r'] for o in R]).round(1),'무승부%',round(100*np.mean([o['win']==0 for o in R]),1))
R=[o for o in load(FS[-1]) if o['win']];X=[];Y=[];G=[];T=[]
for i,o in enumerate(R):
    for k,(a,b) in enumerate(o['f']):
        X.append([a[0]-b[0],(a[2]-b[2])/100,a[3]-b[3],a[4]-b[4],(a[0]/a[1])-(b[0]/b[1]),a[5]-b[5]]);Y.append(o['win']>0);G.append(i);T.append(k)
X=np.array(X,float);Y=np.array(Y,float);G=np.array(G);T=np.array(T)
W=1/np.bincount(G)[G]
def fit(A,y,w):
    b=np.zeros(A.shape[1])
    for _ in range(40):
        p=1/(1+np.exp(-A@b));H=(A*(w*p*(1-p))[:,None]).T@A+1e-3*np.eye(len(b));b+=np.linalg.solve(H,A.T@(w*(y-p))-1e-3*b)
    return b
tr=G%4!=0
for cols in([0,1,2,3],[4,1,2,3],[0,1,5,3]):
    A=X[:,cols];b=fit(A[tr],Y[tr],W[tr]);p=1/(1+np.exp(-A@b));t=~tr
    print(cols,b.round(3),'맞춤',round(100*np.average((p>.5)==Y,weights=W*t),1),'logloss',round(-np.average(np.where(Y>0,np.log(p),np.log(1-p)),weights=W*t),3))
    if cols==[0,1,2,3]:
        for lo in np.arange(0,1,.1):
            m=t&(p>=lo)&(p<lo+.1);print(f'{lo:.1f}',m.sum(),round(Y[m].mean(),2) if m.sum() else '',end=' | ')
        print()
