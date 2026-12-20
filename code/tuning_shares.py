import json,numpy as np,pandas as pd
exec(open('verify/sens.py').read().split("B=20000")[0])
S=pd.read_pickle('data/studies.pkl').reset_index()
mg=merged()
tun=S.set_index('ref').btun
mg['tun']=mg.ref.map(tun)
B=20000; rng=np.random.default_rng(20261218)
refs=np.array(sorted(mg.ref.unique())); NS=len(refs); idx={x:i for i,x in enumerate(refs)}
MULT=np.stack([np.bincount(rng.integers(0,NS,NS),minlength=NS) for _ in range(B)])
def cnt(d,m):
    a=np.zeros(NS)
    for s,c in d[m].groupby('ref').size().items(): a[idx[s]]=c
    return a
out={}
for lab,sub in [('recoding',mg),('original-units',o_.assign(tun=o_.ref.map(S.set_index('ref').tuning)))]:
    for t in sorted(sub.tun.dropna().unique()):
        d=sub[sub.tun==t]; n=int(d.verdict.notna().sum()); w=int((d.verdict=='W').sum())
        num=MULT@cnt(d,d.verdict=='W'); den=MULT@cnt(d,d.verdict.notna()); ok=den>0
        ci=np.percentile(num[ok]/den[ok],[2.5,97.5])*100
        print(lab,t,n,w,round(100*w/n),[round(x) for x in ci],'studies',d.ref.nunique())
