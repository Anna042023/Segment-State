#!/usr/bin/env python3
import pandas as pd, numpy as np, matplotlib.pyplot as plt
from pathlib import Path
here=Path(__file__).resolve().parent
x=pd.read_csv(here/'edge_stress.csv')
s=x.groupby('family').agg(cases=('case_id','count'),passes=('equality_pass','sum'),p99=('normalized_diff',lambda v:np.quantile(v,.99)),maxdiff=('normalized_diff','max')).reset_index()
s.to_csv(here/'edge_stress_summary.csv',index=False)
fig,ax=plt.subplots(figsize=(3.35,2.35))
ax.bar(range(len(s)),s.maxdiff)
ax.axhline(1e-12,linestyle='--',linewidth=1)
ax.set_yscale('log')
ax.set_xticks(range(len(s)),['boundary','dense','pre-query','shifted-long','single'],rotation=25,ha='right',fontsize=7)
ax.set_ylabel('Max normalized difference',fontsize=8)
ax.tick_params(axis='y',labelsize=7)
fig.tight_layout(); fig.savefig(here/'edge_stress.pdf',bbox_inches='tight')
print(s.to_string(index=False))
