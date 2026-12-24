import json,glob,pandas as pd,numpy as np,re
def cohen_kappa_score(a,b):
    a=list(a);b=list(b);n=len(a);cats=sorted(set(a)|set(b))
    po=sum(x==y for x,y in zip(a,b))/n
    pe=sum((a.count(c)/n)*(b.count(c)/n) for c in cats)
    return (po-pe)/(1-pe)
from scipy.stats import binomtest
exec(open('verify/sens.py').read().split("B=20000")[0])
O={o['ref']:o for o in out}
# agreement is between the two codings as first made, before the source check corrected the first one
f=pd.read_csv('data/first_coding.csv'); f=f[f.ref.isin(r.ref)]
b=pd.DataFrame([dict(ref=o['ref'],regime=g,verdict=v.get('verdict'),ratio=v.get('error_ratio')) for o in out for g,v in (o.get('regimes') or {}).items()])
f1=f.groupby(['ref','regime']).agg(verdict=('verdict','first'),ratio=('error_ratio',lambda x: np.exp(np.log(x.dropna()).mean()) if x.notna().any() else np.nan)).reset_index()
m=f1.merge(b,on=['ref','regime'],how='outer',suffixes=('_o','_b'),indicator=True)
both=m[m._merge=='both'].copy()
both['agree']=both.verdict_o==both.verdict_b
res={}
res['units_orig']=len(f1); res['units_blind']=len(b); res['units_both']=len(both)
res['only_orig']=int((m._merge=='left_only').sum()); res['only_blind']=int((m._merge=='right_only').sum())
res['verdict_agree']=int(both.agree.sum())
res['kappa']=round(cohen_kappa_score(both.verdict_o,both.verdict_b),3)
dec=both[both.verdict_o.isin(['W','L','T'])&both.verdict_b.isin(['W','L','T'])]
res['nonmixed_both']=len(dec); res['nonmixed_agree']=int((dec.verdict_o==dec.verdict_b).sum())
wl=both[both.verdict_o.isin(['W','L'])&both.verdict_b.isin(['W','L'])]
res['wl_both']=len(wl); res['wl_agree']=int((wl.verdict_o==wl.verdict_b).sum())
mixed_o=both[both.verdict_o=='M']; res['M_orig']=len(mixed_o); res['M_blind_M']=int((mixed_o.verdict_b=='M').sum())
rr=both.dropna(subset=['ratio_o','ratio_b']); d=(rr.ratio_o-rr.ratio_b).abs()
res['ratio_pairs']=len(rr); res['within05']=int((d<=.05).sum()); res['within10']=int((d<=.10).sum()); res['log_r']=round(float(np.corrcoef(np.log(rr.ratio_o),np.log(rr.ratio_b))[0,1]),3)
res['median_abs_logdiff']=round(float(np.median(np.abs(np.log(rr.ratio_o/rr.ratio_b)))),3)
# study level
cur=r.groupby('ref').tuning.first()
st=f.groupby('ref').agg(tuning=('tuning','first'),ov=('pretraining_overlap',lambda x:'documented dataset overlap' in set(x)),nt=('n_tsfm_candidates','max'),nb=('n_baseline_candidates','first'))
tm={'budget':'search budget reported','fixed':'fixed configuration','not_reported':'not reported'}
S=pd.DataFrame({ref:dict(access=o['access'],btun=tm[o['tuning']],bov=o['overlap'],bnt=o['n_tsfm'],bnb=o['n_baseline'],tsfm_list='; '.join(o['tsfm_list']),baseline_list='; '.join(o['baseline_list'])) for ref,o in O.items()}).T.join(st)
S.index.name='ref'
S['tun_agree']=S.btun==S.tuning
S['bovd']=S.bov=='documented'
res['tuning_agree']=int(S.tun_agree.sum()); res['tuning_blind_notrep']=int((S.btun=='not reported').sum()); res['tuning_orig_notrep']=int((S.tuning=='not reported').sum())
res['kappa_tuning']=round(cohen_kappa_score(S.tuning,S.btun),3)
res['overlap_agree_doc']=int((S.bovd==S.ov).sum()); res['blind_doc']=int(S.bovd.sum()); res['orig_doc']=int(S.ov.sum())
S['onb']=S.nb.map(lambda x: float(re.findall(r'\d+',str(x))[0]) if re.findall(r'\d+',str(x)) else np.nan)
c=S.dropna(subset=['nt']); res['nt_n']=len(c); res['nt_exact']=int((c.nt==c.bnt).sum()); res['nt_w1']=int(((c.nt-c.bnt).abs()<=1).sum())
c=S.dropna(subset=['onb']); res['nb_n']=len(c); res['nb_exact']=int((c.onb==c.bnb).sum()); res['nb_w1']=int(((c.onb-c.bnb).abs()<=1).sum())
res['bnt_median']=float(S.bnt.astype(float).median()); res['bnt_range']=[int(S.bnt.min()),int(S.bnt.max())]
res['bnb_median']=float(S.bnb.astype(float).median()); res['bnb_range']=[int(S.bnb.min()),int(S.bnb.max())]
res['access']=S.access.value_counts().to_dict()
# access-stratified verdict agreement
both['access']=both.ref.map(lambda x:O[x]['access'])
res['agree_by_access']={k:[int(g.agree.sum()),len(g)] for k,g in both.groupby('access')}
# same_conditions
res['same_conditions']=pd.Series({k:o['same_conditions'] for k,o in O.items()}).value_counts().to_dict()
# paired ZS-uni vs FT, blind merged
mg=merged(); p=mg.dropna(subset=['ratio']).pivot_table(index='ref',columns='regime',values='ratio')
for a,bb in [('ZS-uni','ZS-cov'),('ZS-uni','FT')]:
    q=p[[a,bb]].dropna(); k=int((q[bb]<q[a]).sum()); res['paired_'+a+'_'+bb]=[len(q),k,round(binomtest(k,len(q)).pvalue,3),round(float(np.exp(np.median(np.log(q[a]/q[bb])))),2)]
print(json.dumps(res,indent=1))
json.dump(res,open('verify/agree_out.json','w'),indent=1)
S['first_tuning']=S.tuning; S['tuning']=cur.reindex(S.index); S.to_pickle('data/studies.pkl'); m.to_pickle('data/units.pkl')
