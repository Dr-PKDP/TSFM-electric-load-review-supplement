import json,glob,pandas as pd,numpy as np
from scipy.stats import binomtest
r=pd.read_pickle('data/rows81b.pkl'); s2r=json.load(open('data/sid2ref.json'))
r=r[r.study!='R244']  # [R244] excluded: target data set not identified (data/eligibility_audit.csv)
r['ref']=r.study.map(lambda s: s2r[s][0])
out=[]
for f in sorted(glob.glob('verify/out_*.json')): out+=json.load(open(f))
out=[o for o in out if o['ref'] in set(r.ref)]  # studies removed at reference verification are not analyzed
rows=[]
for o in out:
    for g,v in (o.get('regimes') or {}).items():
        rows.append(dict(ref=o['ref'],regime=g,verdict=v.get('verdict'),ratio=v.get('error_ratio')))
b=pd.DataFrame(rows)
# two rows of one study and regime with different verdicts (study R015 only) count as one tie, as in the main analysis
o_=r.groupby(['ref','regime']).agg(verdict=('verdict',lambda v: v.iloc[0] if v.nunique()==1 else 'T'),ratio=('error_ratio',lambda x: np.exp(np.log(x.dropna()).mean()) if x.notna().any() else np.nan)).reset_index()
def merged():
    k=o_.merge(b,on=['ref','regime'],how='outer',suffixes=('_o','_b'))
    k['verdict']=k.verdict_b.fillna(k.verdict_o); k['ratio']=k.ratio_b.fillna(k.ratio_o); return k[['ref','regime','verdict','ratio']]
SETS={'original':o_[['ref','regime','verdict','ratio']],'blind only':b,'blind, original where blind absent':merged()}
B=20000; rng=np.random.default_rng(20261218)
refs=np.array(sorted(o_.ref.unique())); NS=len(refs); idx={x:i for i,x in enumerate(refs)}
MULT=np.stack([np.bincount(rng.integers(0,NS,NS),minlength=NS) for _ in range(B)])
def cnt(d,m):
    a=np.zeros(NS)
    for s,c in d[m].groupby('ref').size().items(): a[idx[s]]=c
    return a
def lci(d,v='L'):
    n=MULT@cnt(d,d.verdict==v); m=MULT@cnt(d,d.verdict.notna()); ok=m>0; return np.percentile(n[ok]/m[ok],[2.5,97.5])*100
def dci(da,db):
    na=MULT@cnt(da,da.verdict=='L'); ma=MULT@cnt(da,da.verdict.notna()); nb=MULT@cnt(db,db.verdict=='L'); mb=MULT@cnt(db,db.verdict.notna())
    ok=(ma>0)&(mb>0); return np.percentile(na[ok]/ma[ok]-nb[ok]/mb[ok],[2.5,97.5])*100
def medci(d):
    g=[np.log(d[d.ref==x].ratio.dropna().values) for x in refs]; res=np.empty(B)
    for i in range(B):
        arr=np.concatenate([np.tile(g[j],MULT[i,j]) for j in np.nonzero(MULT[i])[0] if len(g[j])]); res[i]=np.median(arr)
    return np.exp(np.percentile(res,[2.5,97.5]))
R={}
for nm,d in SETS.items():
    d=d.copy(); d['grp']=np.where(d.regime=='ZS-uni','ZS-uni','adapted'); res={}
    for reg,sub in [('ZS-uni',d[d.regime=='ZS-uni']),('ZS-cov',d[d.regime=='ZS-cov']),('FT',d[d.regime=='FT']),('adapted',d[d.grp=='adapted'])]:
        c=sub.verdict.value_counts(); n=int(sub.verdict.notna().sum()); rr=sub.ratio.dropna()
        w,l=int(c.get('W',0)),int(c.get('L',0))
        res[reg]=dict(n=n,W=w,T=int(c.get('T',0)),M=int(c.get('M',0)),L=l,loss_pct=round(100*l/n,1),loss_ci=[round(float(x)) for x in lci(sub)],nratio=len(rr),median=round(float(rr.median()),3),med_ci=[round(float(x),2) for x in medci(sub)] if len(rr)>=5 else None,sign_p=round(binomtest(w,w+l).pvalue,3) if w+l else None)
    a=d[d.grp=='ZS-uni']; bb=d[d.grp=='adapted']
    res['contrast']=dict(loss_diff=round(100*((a.verdict=='L').sum()/a.verdict.notna().sum()-(bb.verdict=='L').sum()/bb.verdict.notna().sum()),1),ci=[round(float(x)) for x in dci(a,bb)],ratio=round(float(a.ratio.median()/bb.ratio.median()),2))
    R[nm]=res; print(nm,json.dumps(res)); 
json.dump(R,open('verify/sens_out.json','w'),indent=1)
