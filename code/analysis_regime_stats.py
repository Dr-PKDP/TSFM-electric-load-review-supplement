import pandas as pd, numpy as np, json, sys
from scipy.stats import binomtest
D='data/'
ev=pd.read_csv(D+'load_evidence_final.csv'); nu=pd.read_csv(D+'load_numeric_final.csv')
ev['grp']=np.where(ev.regime=='ZS-uni','ZS-uni','adapted'); nu['grp']=np.where(nu.regime=='ZS-uni','ZS-uni','adapted')
B=20000; rng=np.random.default_rng(20261218)
SIDS=np.array(sorted(ev.sid.unique())); NS=len(SIDS)
# multiplicity matrix: study-cluster bootstrap, shared across estimates
MULT=np.stack([np.bincount(rng.integers(0,NS,NS),minlength=NS) for _ in range(B)])  # B x NS
sidx={s:i for i,s in enumerate(SIDS)}
def per_study_counts(d,mask):
    a=np.zeros(NS); 
    for s,c in d[mask].groupby('sid').size().items(): a[sidx[s]]=c
    return a
def share_ci(d,val):
    num=per_study_counts(d,d.verdict==val); den=per_study_counts(d,d.verdict.notna())
    n=MULT@num; m=MULT@den; ok=m>0; return np.percentile(n[ok]/m[ok],[2.5,97.5])*100
def diff_ci(da,db,val='L'):
    na=MULT@per_study_counts(da,da.verdict==val); ma=MULT@per_study_counts(da,da.verdict.notna())
    nb=MULT@per_study_counts(db,db.verdict==val); mb=MULT@per_study_counts(db,db.verdict.notna())
    ok=(ma>0)&(mb>0); return np.percentile((na[ok]/ma[ok]-nb[ok]/mb[ok]),[2.5,97.5])*100
def med_boot(d):
    g=[np.log(d[d.sid==s].ratio.values) if s in set(d.sid) else np.array([]) for s in SIDS]
    out=np.empty(B)
    for b in range(B):
        arr=np.concatenate([np.tile(g[i],MULT[b,i]) for i in np.nonzero(MULT[b])[0] if len(g[i])]) if True else None
        out[b]=np.median(arr) if len(arr) else np.nan
    return out
def med_ci(d): 
    o=med_boot(d); return np.exp(np.nanpercentile(o,[2.5,97.5]))
def ratio_contrast_ci(da,db):
    oa=med_boot(da); ob=med_boot(db); return np.exp(np.nanpercentile(oa-ob,[2.5,97.5]))
def vc(d):
    c=d.verdict.value_counts(); return {k:int(c.get(k,0)) for k in 'WTML'}
def row(name,d,nd):
    n=len(d); c=vc(d); r=dict(name=name,n=n,studies=int(d.sid.nunique()),**c)
    if n:
        r['W%']=round(100*c['W']/n); r['L%']=round(100*c['L']/n)
        if n>=5: r['L_ci']=[int(round(x)) for x in share_ci(d,'L')]; r['W_ci']=[int(round(x)) for x in share_ci(d,'W')]
    if len(nd):
        r.update(ratios=len(nd),ratio_studies=int(nd.sid.nunique()),median=round(float(nd.ratio.median()),3))
        r['med_ci']=[round(float(x),2) for x in med_ci(nd)] if len(nd)>=5 else None
    return r
R={}
REG=[('ZS-uni',['ZS-uni']),('ZS-cov',['ZS-cov']),('FT',['FT']),('adapted',['ZS-cov','FT'])]
R['regimes']=[row(n,ev[ev.regime.isin(r)],nu[nu.regime.isin(r)]) for n,r in REG]
for r in R['regimes']: print(r); sys.stdout.flush()
R['contrasts']=[]
for nm,a,b in [('ZSuni-vs-adapted',['ZS-uni'],['ZS-cov','FT']),('ZSuni-vs-ZScov',['ZS-uni'],['ZS-cov']),('ZSuni-vs-FT',['ZS-uni'],['FT']),('ZScov-vs-FT',['ZS-cov'],['FT'])]:
    ea,eb=ev[ev.regime.isin(a)],ev[ev.regime.isin(b)]; na,nb=nu[nu.regime.isin(a)],nu[nu.regime.isin(b)]
    ld=(ea.verdict=='L').mean()-(eb.verdict=='L').mean(); rc=na.ratio.median()/nb.ratio.median()
    c=dict(name=nm,loss_diff=round(ld*100,1),loss_diff_ci=[round(float(x)) for x in diff_ci(ea,eb)],ratio_contrast=round(float(rc),2),ratio_contrast_ci=[round(float(x),2) for x in ratio_contrast_ci(na,nb)])
    R['contrasts'].append(c); print(c); sys.stdout.flush()
R['sign']={}
for reg in ['ZS-uni','ZS-cov','FT']:
    d=ev[ev.regime==reg]; w=int((d.verdict=='W').sum()); l=int((d.verdict=='L').sum()); R['sign'][reg]=[w,l,round(binomtest(w,w+l,.5).pvalue,3)]
print(R['sign'])
p=nu.groupby(['sid','regime']).ratio.apply(lambda x:np.exp(np.log(x).mean())).unstack()
R['paired']={}
for a,b in [('ZS-uni','ZS-cov'),('ZS-uni','FT')]:
    q=p[[a,b]].dropna(); k=int((q[b]<q[a]).sum()); R['paired'][a+'|'+b]=[len(q),k,round(binomtest(k,len(q),.5).pvalue,3),round(float(np.exp(np.median(np.log(q[a]/q[b])))),2)]
print(R['paired'])
# paired within-study ratio, zero-shot univariate against ZS-cov + FT, with a bootstrap over the paired studies
q=nu.groupby(['sid','grp']).ratio.apply(lambda x:np.exp(np.log(x).mean())).unstack().dropna()
z=np.log(q['ZS-uni']/q['adapted']).values; k=int((z>0).sum())
bs=np.median(z[np.random.default_rng(20261218).integers(0,len(z),(B,len(z)))],axis=1)
R['paired_adapted']=dict(studies=len(z),lower=k,p=round(binomtest(k,len(z),.5).pvalue,3),median=round(float(np.exp(np.median(z))),2),ci=[round(float(v),2) for v in np.exp(np.percentile(bs,[2.5,97.5]))])
print('paired adapted',R['paired_adapted'])
# sensitivity: without S15, the study screened out by both reviewers and retained
e=ev[ev.sid!='S15']; a=e[e.grp=='ZS-uni']; b=e[e.grp=='adapted']
R['without_S15']=dict(loss_diff=round(float((a.verdict=='L').mean()-(b.verdict=='L').mean())*100,1),ci=[round(float(x)) for x in diff_ci(a,b)])
print('without S15',R['without_S15'])
# sensitivity: strongest baseline with inputs matched to the foundation model (two studies change)
MATCHED={('R191','ZS-uni'):('W',0.732),('R191','FT'):('W',0.649),('R377','ZS-uni'):('L',1.153)}
me,mn=ev.copy(),nu.copy()
for (s,g),(v,x) in MATCHED.items():
    me.loc[(me.sid==s)&(me.regime==g),'verdict']=v
    mn.loc[(mn.sid==s)&(mn.regime==g),['verdict','ratio']]=[v,x]
R['matched_inputs']=[row(n,me[me.regime.isin(r)],mn[mn.regime.isin(r)]) for n,r in REG]
d=me[me.regime=='ZS-uni']; w=int((d.verdict=='W').sum()); l=int((d.verdict=='L').sum())
R['matched_inputs_sign_p']=round(binomtest(w,w+l,.5).pvalue,3)
for r in R['matched_inputs']: print('matched inputs',r)
print('matched inputs sign test p',R['matched_inputs_sign_p']); sys.stdout.flush()
# metric class
mc=nu.groupby(['mclass','grp']).agg(n=('ratio','size'),studies=('sid','nunique'),med=('ratio','median')).round(3).reset_index()
print(mc.to_string()); R['mclass']=mc.to_dict('records')
for pe in ['Peer','Pre']:
    for nm,reg in REG:
        d=ev[(ev.peer==pe)&ev.regime.isin(reg)]; n2=nu[(nu.peer==pe)&nu.regime.isin(reg)]
        print(pe,nm,len(d),d.sid.nunique(),vc(d),'ratios',len(n2),round(n2.ratio.median(),3) if len(n2) else None)
for t in ['NR','N','Y']:
    for g in ['ZS-uni','adapted']:
        d=ev[(ev.tuned==t)&(ev.grp==g)]; n2=nu[(nu.tuned==t)&(nu.grp==g)]
        print('tuned',t,g,len(d),d.sid.nunique(),vc(d),'ratios',len(n2),round(n2.ratio.median(),3) if len(n2) else None)
ext=nu[(nu.ratio>2)|(nu.ratio<0.5)].sort_values('ratio'); print(ext[['sid','regime','verdict','task','base','mclass','npairs','ratio']].round(3).to_string())
nm_=nu[nu.verdict!='M']; print('ratio&nonmixed',len(nm_),nm_.sid.nunique(),'| verdicts in ratio rows',nu.verdict.value_counts().to_dict())
print(ev.groupby('regime').sid.nunique().to_dict())
for t in ['Load-system','Load-end-use']:
    for g in ['ZS-uni','ZS-cov','FT']:
        d=ev[(ev.task==t)&(ev.regime==g)]; print(t,g,len(d),vc(d))
# TSFM win share by baseline-tuning category, corrected coding (NR not reported, N fixed configuration, Y search budget)
R['tuning']={}
for t,l in [('NR','not reported'),('N','fixed configuration'),('Y','search budget reported')]:
    d=ev[ev.tuned==t]
    R['tuning'][l]=dict(n=len(d),studies=int(d.sid.nunique()),W=int((d.verdict=='W').sum()),W_pct=round(100*float((d.verdict=='W').mean())),ci=[round(float(x)) for x in share_ci(d,'W')])
    print('tuning',l,R['tuning'][l])
json.dump(R,open('regime_stats_output.json','w'),indent=1,default=str)
