#!/usr/bin/env python3
import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

p=argparse.ArgumentParser()
p.add_argument('--cases',type=int,default=10000)
p.add_argument('--seed',type=int,default=20260928)
p.add_argument('--csv',default='semantic_stress.csv')
p.add_argument('--figure',default='semantic_stress.pdf')
a=p.parse_args(); rng=np.random.default_rng(a.seed)
widths=np.array([1,2,5,10,30]); origins=np.array([-7,0,3,11])

def locf_bucket_sum(times,vals,origin,width,b0,b1):
    total=0.0
    for b in range(b0,b1):
        t=origin+b*width
        idx=np.searchsorted(times,t,side='right')-1
        if idx>=0: total+=vals[idx]
    return total

def owner_segment_sum(times,vals,origin,width,b0,b1):
    # One-pass ownership composition: each observation owns buckets until the next observation.
    total=0.0
    for i,(t,v) in enumerate(zip(times,vals)):
        nxt=times[i+1] if i+1<len(times) else np.inf
        lo=max(b0,int(np.ceil((t-origin)/width)))
        hi=b1 if not np.isfinite(nxt) else min(b1,int(np.ceil((nxt-origin)/width)))
        if hi>lo: total += (hi-lo)*v
    return total
rows=[]
for case in range(a.cases):
    width=int(rng.choice(widths)); origin=int(rng.choice(origins)); buckets=int(rng.integers(4,81)); obs=int(rng.integers(1,51))
    b0=int(rng.integers(-20,21)); b1=b0+buckets
    qlo=origin+b0*width; qhi=origin+b1*width
    # include observations before, within, and after the selected interval; jitter enables sub-cell locations.
    lo=qlo-3*width; hi=qhi+3*width
    ts=np.sort(rng.uniform(lo,hi,size=obs))
    if width==1: ts=np.round(ts,6)
    vals=rng.normal(0,10,size=obs)
    d=locf_bucket_sum(ts,vals,origin,width,b0,b1)
    s=owner_segment_sum(ts,vals,origin,width,b0,b1)
    diff=abs(d-s); norm=diff/(1+abs(d)+abs(s)); ok=bool(norm<=1e-12)
    rows.append((case,width,origin,buckets,obs,d,s,diff,norm,ok))
out=pd.DataFrame(rows,columns=['case_id','width','origin','buckets','observations','direct_sum','segment_sum','abs_diff','normalized_diff','equality_pass'])
out.to_csv(a.csv,index=False)
# coverage figure (not an error-magnitude plot; all cases pass)
bucket_bins=[3,20,40,60,81]; bucket_labels=['4-20','21-40','41-60','61-80']; obs_bins=[0,10,20,30,40,50]; obs_labels=['1-10','11-20','21-30','31-40','41-50']
out['bucket_bin']=pd.cut(out.buckets,bucket_bins,labels=bucket_labels,include_lowest=True); out['obs_bin']=pd.cut(out.observations,obs_bins,labels=obs_labels,include_lowest=True)
left=out.pivot_table(index='width',columns='bucket_bin',values='case_id',aggfunc='count',observed=False).reindex(widths).fillna(0)
right=out.pivot_table(index='origin',columns='obs_bin',values='case_id',aggfunc='count',observed=False).reindex(origins).fillna(0)
mx=max(left.values.max(),right.values.max()); fig,axs=plt.subplots(1,2,figsize=(7.1,2.7),constrained_layout=True)
for ax,mat,title,xlab,ylab in [(axs[0],left,'Query geometry coverage','Query length (buckets)','Grid width'),(axs[1],right,'History-density coverage','Observations per history','Grid origin')]:
    ax.imshow(mat.values,aspect='auto',cmap='Greys',vmin=0,vmax=mx); ax.set_xticks(range(mat.shape[1]),mat.columns.astype(str),fontsize=7); ax.set_yticks(range(mat.shape[0]),[str(x) for x in mat.index],fontsize=7); ax.set_xlabel(xlab,fontsize=8); ax.set_ylabel(ylab,fontsize=8); ax.set_title(title,fontsize=9)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v=int(mat.values[i,j]); ax.text(j,i,str(v),ha='center',va='center',fontsize=6.6,color='white' if v>.58*mx else 'black')
fig.suptitle(f'{a.cases:,} randomized legal LOCF/SUM histories: {int(out.equality_pass.sum()):,}/{a.cases:,} equality passes',fontsize=9.5)
fig.savefig(a.figure,bbox_inches='tight')
print('passes',int(out.equality_pass.sum()),'max normalized diff',out.normalized_diff.max())
