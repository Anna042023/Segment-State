#!/usr/bin/env python3
import pandas as pd, numpy as np, matplotlib.pyplot as plt
from pathlib import Path
here=Path(__file__).resolve().parent
x=pd.read_csv(here/'edge_stress.csv')
s=x.groupby('family').agg(cases=('case_id','count'),passes=('equality_pass','sum'),p99=('normalized_diff',lambda v:np.quantile(v,.99)),maxdiff=('normalized_diff','max')).reset_index()
labels={
    'boundary_aligned':'boundary\naligned',
    'dense_jitter':'dense\njitter',
    'prequery_owner':'pre-query\nowner',
    'shifted_long':'shifted\nlong',
    'single_owner':'single\nowner',
}
fig,ax=plt.subplots(figsize=(3.35,2.28))
ax.bar(range(len(s)),s.maxdiff)
ax.axhline(1e-12,linestyle='--',linewidth=1)
ax.set_yscale('log')
ax.set_xticks(range(len(s)),[labels[v] for v in s.family],rotation=0,ha='center',fontsize=7.1)
ax.set_ylabel('Max normalized difference',fontsize=8)
ax.tick_params(axis='y',labelsize=7)
ax.tick_params(axis='x',pad=2)
fig.tight_layout(pad=.45)
out=here/'edge_stress_alternative.pdf'
fig.savefig(out,bbox_inches='tight')
print(s.to_string(index=False))
print(out)
