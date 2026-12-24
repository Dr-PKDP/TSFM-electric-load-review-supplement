import pandas as pd, numpy as np, json, sys, glob
from scipy.stats import binomtest
D='data/'
ev=pd.read_csv(D+'load_evidence_final.csv'); nu=pd.read_csv(D+'load_numeric_final.csv')
# eligibility audit: one study is excluded because its target data set is not identified
EXCLUDED=['R244']
ev=ev[~ev.sid.isin(EXCLUDED)].reset_index(drop=True); nu=nu[~nu.sid.isin(EXCLUDED)].reset_index(drop=True)
# one vote per study and regime: the two zero-shot rows of [16] (study R015; one win, one tie) count as one tie
def merge16(d):
    m=(d.sid=='R015')&(d.regime=='ZS-uni')
    one=d[m].iloc[[0]].assign(verdict='T')
    if 'ratio' in d: one=one.assign(ratio=float(np.exp(np.log(d[m].ratio).mean())))
    return pd.concat([d[~m],one],ignore_index=True)
ev=merge16(ev); nu=merge16(nu)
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
# Sensitivity of the univariate zero-shot result, and of its contrast with ZS-cov + FT.
# Every variant listed here is reported, whatever it shows. Run verify/sens.py first (recoding variants).
from scipy.stats import wilcoxon
rows=pd.read_pickle(D+'rows81b.pkl')[['study','regime','verdict','error_ratio','overlap3','origin','publication','tuning','baseline_class','load_level']]
rows=rows.rename(columns={'study':'sid','error_ratio':'ratio'}).reset_index(drop=True)
audit=pd.read_csv(D+'eligibility_audit.csv')
assert (audit.study.values==rows.sid.values).all() and (audit.regime.values==rows.regime.values).all()
for c in ['parity','base_config','pair_selection','overlap_class','n_tsfm','n_baseline','hclass','metric_class','eligible','test_window']: rows[c]=audit[c].values
all_rows=rows.copy()                     # including the excluded study, for one sensitivity variant
rows=rows[~rows.sid.isin(EXCLUDED)].reset_index(drop=True)
rows_split=rows.copy()                   # [16] entered as two rows, one sensitivity variant
rows=merge16(rows); all_rows=merge16(all_rows)
def boot(d):
    sids=np.array(sorted(d.sid.unique())); g=np.random.default_rng(20261218)
    m=np.stack([np.bincount(g.integers(0,len(sids),len(sids)),minlength=len(sids)) for _ in range(B)])
    return m[:,np.searchsorted(sids,d.sid.values)]          # B x rows: times each row is drawn
def med_interval(d):
    q=d.dropna(subset=['ratio'])
    if len(q)<5: return None
    o=np.argsort(q.ratio.values,kind='stable'); v=np.log(q.ratio.values[o]); c=np.cumsum(boot(d)[:,d.ratio.notna().values][:,o],axis=1)
    n=c[:,-1]; c,n=c[n>0],n[n>0]
    lo=v[(c<=((n-1)//2)[:,None]).sum(1)]; hi=v[(c<=(n//2)[:,None]).sum(1)]
    return [round(float(x),2) for x in np.exp(np.percentile((lo+hi)/2,[2.5,97.5]))]
def summary(name,d):
    z=d[d.regime=='ZS-uni']; a=d[d.regime!='ZS-uni']; c=vc(z); W,L=c['W'],c['L']
    m=boot(d); iz=(d.regime=='ZS-uni').values; il=(d.verdict=='L').values
    nz,na=m[:,iz].sum(1),m[:,~iz].sum(1); ok=(nz>0)&(na>0)
    df=m[:,iz&il].sum(1)[ok]/nz[ok]-m[:,~iz&il].sum(1)[ok]/na[ok]
    return dict(variant=name,comparisons=len(z),studies=int(z.sid.nunique()),**c,baseline_win_pct=round(100*L/len(z)),
        sign_p=round(binomtest(W,W+L,.5).pvalue,3),ratios=int(z.ratio.notna().sum()),median=round(float(z.ratio.median()),2) if z.ratio.notna().any() else None,
        median_ci=med_interval(z),contrast=round(100*float((z.verdict=='L').mean()-(a.verdict=='L').mean()),1),
        contrast_ci=[int(round(float(x))) for x in np.percentile(df,[2.5,97.5])*100])
def margin(t):
    # verdicts re-derived from the error ratio with tie margin t; mixed results, interval ties and
    # comparisons without a ratio, or whose ratio points against the verdict, keep their coded verdict
    d=rows.copy()
    for i,r in d.iterrows():
        x=r.ratio
        if pd.isna(x) or r.verdict=='M' or (r.verdict=='T' and abs(x-1)>0.02) or (r.verdict=='W' and x>1) or (r.verdict=='L' and x<1): continue
        d.loc[i,'verdict']='W' if x<1-t else ('L' if x>1+t else 'T')
    return d
def add(extra): return pd.concat([rows,pd.DataFrame(extra,columns=['sid','regime','verdict','ratio'])],ignore_index=True)
# parity 'B': the compared baseline uses inputs the foundation model did not receive (weather, holiday or
# calendar variables, survey attributes, metadata)
def history_only(): return rows[~((rows.regime=='ZS-uni')&(rows.parity=='B'))]
def operator_forecast():
    # [19] (study R479): the system operator's day-ahead forecast (700 MW) taken as the baseline
    d=rows.copy()
    for g,x in [('ZS-uni',1413/700),('ZS-cov',916/700)]: d.loc[(d.sid=='R479')&(d.regime==g),['verdict','ratio']]=['L',x]
    return d
def keep(mask): return rows[mask]
V=[('Main analysis',rows),
 ('Tie margin 0%',margin(0.0)),('Tie margin 1%',margin(0.01)),('Tie margin 5%',margin(0.05)),('Tie margin 10%',margin(0.10)),
 ('Study [16] entered as two rows',rows_split),
 ('Without documented pretraining overlap',keep(rows.overlap3!='documented dataset overlap')),
 ('Peer-reviewed only',keep(rows.publication=='peer-reviewed')),
 ('Preprints and reports only',keep(rows.publication!='peer-reviewed')),
 ('Reproducible-search studies only',keep(rows.origin=='reproducible search')),
 ('Baseline tuning reported',keep(rows.tuning!='not reported')),
 ('Baseline search budget reported',keep(rows.tuning=='search budget reported')),
 ('Neural or tree-ensemble baseline',keep(rows.baseline_class.isin(['NN','Tree']))),
 ('Statistical, linear or kernel baseline',keep(~rows.baseline_class.isin(['NN','Tree']))),
 ('End-use load only',keep(rows.load_level=='end-use')),
 ('System load only',keep(rows.load_level=='system')),
 ('Without the poster with ratio 42.3',keep(rows.sid!='R012')),
 ('Baselines given the target history only',history_only()),
 ('Operator forecast as baseline in [20]',operator_forecast()),
 ('With the excluded dissertation',add([('R093','ZS-uni','L',1.124),('R093','FT','W',0.885)])),
 ('[20] zero-shot with weather only (tie)',rows.assign(verdict=np.where((rows.sid=='R479')&(rows.regime=='ZS-cov'),'T',rows.verdict),ratio=np.where((rows.sid=='R479')&(rows.regime=='ZS-cov'),980/1014,rows.ratio))),
 ('Matched information only',keep(rows.parity=='M')),
 ('One foundation-model candidate (no selection on that side)',keep(rows.n_tsfm==1)),
 ('Verifiably no documented overlap',keep(rows.overlap_class=='none documented')),
 ('Baseline configured on validation data',keep(rows.base_config=='validation')),
 ('Test window wholly after 2023',keep(rows.test_window=='after 2023')),
 ('Horizon of at most 36 h',keep(rows.hclass=='D')),
 ('Horizon above 36 h',keep(rows.hclass.isin(['M','L']))),
 ('Including the excluded study (unidentified data set)',all_rows),
 ('Without study [6] (screened out, retained)',keep(rows.sid!='S15')),
 ('Univariate tie of [17] as a baseline win',rows.assign(verdict=np.where((rows.sid=='R171')&(rows.regime=='ZS-uni'),'L',rows.verdict))),
 ('Adding the three second-query studies',add([('Q58','ZS-uni','L',np.nan),('Q59','ZS-uni','L',np.nan),('Q60','ZS-uni','L',np.nan),('Q58','FT','W',np.nan),('Q59','FT','T',np.nan)])),
 ('Adding the two with point errors',add([('Q58','ZS-uni','L',np.nan),('Q59','ZS-uni','L',np.nan),('Q58','FT','W',np.nan),('Q59','FT','T',np.nan)]))]
R['zs_sensitivity']=[summary(n,d) for n,d in V]
S=json.load(open('verify/sens_out.json'))
for key,name in [('blind only','Second recoding alone'),('blind, original where blind absent','Recoding, corrected coding where absent')]:
    z,c=S[key]['ZS-uni'],S[key]['contrast']
    R['zs_sensitivity'].append(dict(variant=name,comparisons=z['n'],W=z['W'],T=z['T'],M=z['M'],L=z['L'],baseline_win_pct=round(z['loss_pct']),
        sign_p=z['sign_p'],ratios=z['nratio'],median=round(z['median'],2),median_ci=z['med_ci'],contrast=c['loss_diff'],contrast_ci=c['ci']))
for r in R['zs_sensitivity']: print(r)
# leave one study out
loo=[]
for s_ in sorted(rows.sid.unique()):
    z=rows[(rows.sid!=s_)&(rows.regime=='ZS-uni')]; c=vc(z)
    loo.append((c['W'],c['L'],binomtest(c['W'],c['W']+c['L'],.5).pvalue,100*c['L']/len(z),z.ratio.median()))
loo=np.array(loo)
R['leave_one_study_out']={k:[round(float(loo[:,i].min()),3),round(float(loo[:,i].max()),3)] for i,k in enumerate(['wins','losses','sign_p','baseline_win_pct','median'])}
print('leave one study out',R['leave_one_study_out'])
# tests on the size of the error ratio, one value per study (geometric mean)
pz=rows[(rows.regime=='ZS-uni')&rows.ratio.notna()]
R['zs_ratio_tests']=[]
for name,d in [('all studies',pz),('without the poster',pz[pz.sid!='R012'])]:
    y=d.groupby('sid').ratio.apply(lambda x:np.log(x).mean()).values
    g=np.random.default_rng(20261218); bs=y[g.integers(0,len(y),(B,len(y)))].mean(1)
    lo,hi=int((y<0).sum()),int((y>0).sum())
    t=dict(set=name,studies=len(y),lower=lo,higher=hi,sign_p=round(binomtest(lo,lo+hi,.5).pvalue,3),wilcoxon_p=round(float(wilcoxon(y).pvalue),3),
        geometric_mean=round(float(np.exp(y.mean())),2),ci=[round(float(x),2) for x in np.exp(np.percentile(bs,[2.5,97.5]))])
    R['zs_ratio_tests'].append(t); print(t)

# ---- breakdowns reported in the revision ----
def cell(d):
    c=vc(d); q=d.ratio.dropna(); w,l=c['W'],c['L']
    return dict(n=len(d),studies=int(d.sid.nunique()),**c,sign_p=round(binomtest(w,w+l,.5).pvalue,3) if w+l else None,
        ratios=len(q),median=round(float(q.median()),2) if len(q) else None,median_ci=med_interval(d) if len(d) else None)
for col in ['parity','overlap_class','base_config','hclass','pair_selection','metric_class','load_level','baseline_class','publication','test_window']:
    R['by_'+col]={f'{g}|{k}':cell(d) for g in ['ZS-uni','ZS-cov','FT'] for k,d in rows[rows.regime==g].groupby(col)}
    R['by_'+col].update({f'adapted|{k}':cell(d) for k,d in rows[rows.regime!='ZS-uni'].groupby(col)})
# the combined rows of Table IV
for col,src,mp in [('baseline_group','baseline_class',{'Stat':'statistical, linear or kernel','Lin':'statistical, linear or kernel','Kernel':'statistical, linear or kernel','Tree':'tree ensemble','NN':'neural'}),
                   ('setup_group','base_config',{'validation':'validation or training data','training data':'validation or training data'})]:
    g_=rows[src].map(lambda v: mp.get(v,v))
    R['by_'+col]={f'{g}|{k}':cell(d) for g in ['ZS-uni','ZS-cov','FT'] for k,d in rows[rows.regime==g].groupby(g_[rows.regime==g])}
    R['by_'+col].update({f'adapted|{k}':cell(d) for k,d in rows[rows.regime!='ZS-uni'].groupby(g_[rows.regime!='ZS-uni'])})
R['thresholds']=[]
for t_ in [0.0,0.01,0.02,0.05,0.10]:
    d=margin(t_) if t_!=0.02 else rows
    for g in ['ZS-uni','ZS-cov','FT']: R['thresholds'].append(dict(threshold=t_,regime=g,**{k:v for k,v in cell(d[d.regime==g]).items() if k in ('n','W','T','M','L','sign_p')}))
# within-study contrasts, one value per study, restricted to studies whose conditions the second coding found identical
V_={}
for f in sorted(glob.glob('verify/out_*.json')):
    for o in json.load(open(f)): V_[o['ref']]=o
s2r=json.load(open('data/sid2ref.json'))
same={s for s in rows.sid.unique() if V_.get(s2r[s][0],{}).get('same_conditions')=='yes'}
ps=rows.dropna(subset=['ratio']).groupby(['sid','regime']).ratio.apply(lambda x:np.exp(np.log(x).mean())).unstack()
R['within']={}
for a_,b_ in [('ZS-uni','ZS-cov'),('ZS-uni','FT')]:
    for lab,q in [('all pairs',ps[[a_,b_]].dropna()),('identical conditions',ps.loc[ps.index.isin(same),[a_,b_]].dropna())]:
        z=np.log(q[a_]/q[b_]).values; k=int((z>0).sum()); g=np.random.default_rng(20261218)
        bs=np.median(z[g.integers(0,len(z),(B,len(z)))],axis=1)
        R['within'][f'{a_}|{b_}|{lab}']=dict(studies=len(z),improved=k,worse=int((z<0).sum()),p=round(binomtest(k,len(z),.5).pvalue,4),
            median=round(float(np.exp(np.median(z))),3),ci=[round(float(v),2) for v in np.exp(np.percentile(bs,[2.5,97.5]))],
            improved_over_2pct=int((z>np.log(1/0.98)).sum()))
for k_ in ['by_parity','by_overlap_class','by_base_config','by_hclass','by_pair_selection','by_metric_class','by_load_level','by_baseline_class','by_publication','by_test_window','within']:
    print(k_); [print('   ',a_,b_) for a_,b_ in R[k_].items()]
for r in R['thresholds']: print(r)
json.dump(R,open('regime_stats_output.json','w'),indent=1,default=str)
