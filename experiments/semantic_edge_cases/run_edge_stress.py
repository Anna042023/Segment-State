#!/usr/bin/env python3
import argparse, numpy as np, pandas as pd
p=argparse.ArgumentParser(); p.add_argument('--per-family',type=int,default=10000); p.add_argument('--seed',type=int,default=20260928); p.add_argument('--csv',default='edge_stress.csv'); a=p.parse_args(); rng=np.random.default_rng(a.seed)
widths=[1,2,5,10,30]; origins=[-17,-7,0,3,11,29]
def direct(times,vals,o,w,b0,b1):
    s=0.0
    for b in range(b0,b1):
        t=o+b*w; idx=np.searchsorted(times,t,side='right')-1
        if idx>=0: s+=vals[idx]
    return s
def seg(times,vals,o,w,b0,b1):
    s=0.0
    for i,(t,v) in enumerate(zip(times,vals)):
        nxt=times[i+1] if i+1<len(times) else np.inf
        lo=max(b0,int(np.ceil((t-o)/w)))
        hi=b1 if not np.isfinite(nxt) else min(b1,int(np.ceil((nxt-o)/w)))
        if hi>lo:s+=(hi-lo)*v
    return s
families=['boundary_aligned','prequery_owner','single_owner','dense_jitter','shifted_long']
rows=[]; cid=0
for fam in families:
  for _ in range(a.per_family):
    w=int(rng.choice(widths)); o=int(rng.choice(origins)); b0=int(rng.integers(-30,31)); nb=int(rng.integers(4,81)); b1=b0+nb; qlo=o+b0*w; qhi=o+b1*w
    if fam=='boundary_aligned':
      n=int(rng.integers(2,min(50,nb+6)+1)); candidates=np.arange(b0-3,b1+3); picks=np.sort(rng.choice(candidates,size=min(n,len(candidates)),replace=False)); ts=o+picks*w
    elif fam=='prequery_owner':
      n=int(rng.integers(1,20)); ts=np.sort(rng.uniform(qlo-12*w,qlo-1e-4*w,size=n))
    elif fam=='single_owner':
      ts=np.array([qlo-rng.uniform(0.01*w,20*w)])
    elif fam=='dense_jitter':
      n=min(50,max(4,int(nb*0.75))); base=np.sort(rng.choice(np.arange(b0-2,b1+2),size=min(n,nb+4),replace=False)); ts=o+base*w+rng.uniform(-0.49*w,0.49*w,size=len(base)); ts=np.sort(ts)
    else: # shifted_long
      nb=int(rng.integers(61,121)); b1=b0+nb; qhi=o+b1*w; n=int(rng.integers(1,31)); ts=np.sort(rng.uniform(qlo-5*w,qhi+5*w,size=n))
    vals=rng.normal(0,100,size=len(ts)); d=direct(ts,vals,o,w,b0,b1); s=seg(ts,vals,o,w,b0,b1); diff=abs(d-s); norm=diff/(1+abs(d)+abs(s)); ok=norm<=1e-12
    rows.append((cid,fam,w,o,b1-b0,len(ts),d,s,diff,norm,int(ok))); cid+=1
out=pd.DataFrame(rows,columns=['case_id','family','width','origin','buckets','observations','direct_sum','segment_sum','abs_diff','normalized_diff','equality_pass'])
out.to_csv(a.csv,index=False)
print(out.groupby('family').agg(cases=('case_id','count'),passes=('equality_pass','sum'),p99=('normalized_diff',lambda x:np.quantile(x,.99)),maxdiff=('normalized_diff','max')).to_string())
print('total',len(out),'passes',int(out.equality_pass.sum()),'max',out.normalized_diff.max())
