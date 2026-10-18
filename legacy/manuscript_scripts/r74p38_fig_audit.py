from pathlib import Path
import fitz, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize, LinearSegmentedColormap
from matplotlib import font_manager
import shutil
ROOT=Path(__file__).resolve().parents[1]; figs=ROOT/'figures'; data=ROOT/'data'
font_manager.fontManager.addfont('/usr/share/fonts/opentype/linux-libertine/LinLibertine_R.otf')
plt.rcParams.update({'font.family':'Linux Libertine O','font.size':8,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7,'pdf.fonttype':42,'ps.fonttype':42, 'axes.linewidth':.65})
# A5 matrix transcribed from *visible labels* of frozen original PDF, never fabricated raw samples.
a05=np.array([[1.05,1.07,1.09,1.02],[1.09,1.13,1.10,1.07],[1.15,1.11,1.08,1.13],[1.70,1.30,1.17,1.10],[4.60,2.83,1.88,1.39]])
fig=plt.figure(figsize=(180.75/72,132/72));ax=fig.add_axes([.20,.19,.64,.74]);norm=Normalize(vmin=1,vmax=4.65)
# All cells are >=1: eliminate deceptive below-parity half of an unused diverging bar.
im=ax.imshow(a05,cmap='Oranges',norm=norm,aspect='auto',interpolation='nearest')
ax.set_yticks(np.arange(5),[1024,256,64,16,4]);ax.set_xticks(np.arange(4),[2,4,8,16]);ax.set_xlabel('Lag bins');ax.set_ylabel('Groups');ax.tick_params(length=2,pad=2)
for (i,j),v in np.ndenumerate(a05):ax.text(j,i,f'{v:.2f}',ha='center',va='center',fontsize=7,color='white' if v>3.2 else 'black')
cax=fig.add_axes([.88,.19,.034,.74]);c=fig.colorbar(im,cax=cax,ticks=[1,1.5,2,2.5,3,3.5,4,4.5]);c.ax.tick_params(labelsize=6,length=1.5,pad=2);c.ax.set_title('ratio',fontsize=6,pad=2)
fig.savefig(figs/'A05.pdf');plt.close(fig)
# A8: both regimes include sub-unity cells; use linear quantitative axis with 1.00 marked at true value.
a08=np.array([[[1.44,1.08,.81,.65],[1.64,1.22,.94,.80],[1.89,1.46,1.13,1.07]],[[1.60,1.24,.92,.71],[2.17,1.58,1.18,.86],[3.36,2.54,1.91,1.44]]])
from matplotlib import cm
cmap=LinearSegmentedColormap.from_list('balanced_linear',[(0,'#3d73a5'),((1-.60)/(3.40-.60),'#fffaf3'),(1,'#ef8a18')])
fig=plt.figure(figsize=(180.75/72,170.25/72));norm=Normalize(vmin=.60,vmax=3.40)
for i in range(2):
 ax=fig.add_axes([.22,.59 if i==0 else .155,.64,.33]); im=ax.imshow(a08[i],aspect='auto',cmap=cmap,norm=norm,interpolation='nearest')
 ax.set_yticks(range(3),[2000,512,128]);ax.set_ylabel('Group limit',fontsize=7,labelpad=1);ax.set_xticks(range(4),[4,8,16,32] if i==1 else ['','','','']);ax.tick_params(length=1.5,pad=1.8)
 if i==1:ax.set_xlabel('Event stride',labelpad=1.5)
 ax.set_title('(a) Balanced' if i==0 else '(b) Hot-key skew',fontsize=8,pad=2)
 for (r,c),v in np.ndenumerate(a08[i]):
  ax.text(c,r,f'{v:.2f}',ha='center',va='center',fontsize=6.9,color='black' if v<=2.9 else 'white')
cax=fig.add_axes([.88,.155,.035,.765]); c=fig.colorbar(im,cax=cax,ticks=[.6,.8,1,1.5,2,2.5,3,3.4]);c.ax.tick_params(labelsize=6,length=1.5,pad=1.5);c.ax.set_title('ratio',fontsize=6,pad=2)
fig.savefig(figs/'A08.pdf');plt.close(fig)
# B6 original 1680 measured runs: ratio of per-route medians; linear ybar tick spacing.
runs=pd.read_csv(data/'B_phase_map_profile_runs.csv');g=runs.groupby(['threshold_width','window_width','route']).latency_ms.median().unstack('route');vals=(g['raw']/g['state']).unstack('window_width')
assert runs.shape[0]==1680 and vals.shape==(4,6)
b6cmap=LinearSegmentedColormap.from_list('actual_linear_ratio',[(0,'#164879'),((1-.4)/(.7),'#fffdfa'),(1,'#ba3b35')])
fig=plt.figure(figsize=(240.48/72,121.04/72));ax=fig.add_axes([.17,.24,.63,.70]);norm=Normalize(vmin=.4,vmax=1.1)
im=ax.imshow(vals.values,aspect='auto',cmap=b6cmap,norm=norm,interpolation='nearest');ax.set_xticks(range(6),[5,10,30,60,120,480]);ax.set_yticks(range(4),[300,600,1800,3600]);ax.set_xlabel('Window width (min)',labelpad=2);ax.set_ylabel('State-cell width (s)',labelpad=2);ax.tick_params(length=0,pad=2)
for (i,j),v in np.ndenumerate(vals.values):
 c=im.cmap(im.norm(v));lum=.2126*c[0]+.7152*c[1]+.0722*c[2];ax.text(j,i,f'{v:.2f}',ha='center',va='center',fontsize=7,color='white' if lum<.49 else 'black')
cax=fig.add_axes([.825,.24,.028,.70]);c=fig.colorbar(im,cax=cax,ticks=np.arange(.4,1.101,.1));c.ax.tick_params(labelsize=6,length=1.5,pad=1.5);c.set_label('Raw/state latency',fontsize=7,labelpad=1)
fig.savefig(figs/'B06.pdf');plt.close(fig)
# A9: same exact values and positions as archived source script; add physical top margin so titles never clip.
a=pd.read_csv(data/'A_deployment.csv');h=pd.read_csv(data/'A_holdout.csv'); assert len(a)==24 and len(h)==12
for name,df,title in [('a',a,'(a) Deployment grid'),('b',h,'(b) Held-out container trace')]:
 fig=plt.figure(figsize=(3.45,1.73));ax=fig.add_axes([.16,.22,.81,.62]);ax.spines[['top','right']].set_visible(False)
 for skew,marker,label in [(0,'o','Balanced'),(1,'s','Skewed')]:
  v=df[df["skew"]==skew];ax.plot(v.pair_proxy/v.measurement_rows,v.speedup,linestyle='none',marker=marker,fillstyle='none',markersize=3.6,label=label)
 ax.set_xscale('log');ax.set_ylim(.45,4.5);ax.axhline(1,ls='--',lw=.7);ax.set_ylabel('Baseline/LagFuse latency',labelpad=1);ax.set_xlabel('Candidate capacity/measurement',labelpad=2);ax.tick_params(length=2,pad=2)
 fig.text(.5,.963,title,ha='center',va='top',fontsize=8)
 if name=='a':ax.legend(frameon=False,ncol=2,fontsize=7,loc='upper left',handletextpad=.2,columnspacing=.6)
 fig.savefig(figs/('A09'+name+'.pdf'));plt.close(fig)
out=fitz.open();p=out.new_page(width=504,height=127.2)
for n,rect in [('A09a.pdf',(0,0,248.4,124.5)),('A09b.pdf',(255.6,0,504,124.5))]:
 d=fitz.open(figs/n);p.show_pdf_page(fitz.Rect(rect),d,0)
out.save(figs/'A09.pdf');out.close()
# A10: preserve vector plot+bar entirely, crop away only separate math-font label.
orig=fitz.open(figs/'original/A10_R74P37.pdf');new=fitz.open();p=new.new_page(width=188.5,height=150)
p.show_pdf_page(fitz.Rect(0,0,161.0,150),orig,0,clip=fitz.Rect(0,0,161.0,150),keep_proportion=True)
p.insert_font(fontname='LinLib',fontfile='/usr/share/fonts/opentype/linux-libertine/LinLibertine_R.otf')
p.insert_text((179,110),'log10(capacity/probe)',fontname='LinLib',fontsize=6.8,rotate=90,color=(.1,.1,.1))
new.save(figs/'A10.pdf');new.close();orig.close()
# A11: three separate plotting panels in original, not two. preserve plot mark positions by source-vector clipping.
orig=fitz.open(figs/'original/A11_R74P37.pdf');out=fitz.open();p=out.new_page(width=504,height=127)
parts=[(fitz.Rect(0,0,145,88),fitz.Rect(0,16,193.1,126)),(fitz.Rect(145,12,252,88),fitz.Rect(193.1,16,335.5,117)),(fitz.Rect(252,12,378.75,88),fitz.Rect(335.5,16,504,117))]
for clip,dst in parts:p.show_pdf_page(dst,orig,0,clip=clip,keep_proportion=True)
p.insert_font(fontname='LinLib',fontfile='/usr/share/fonts/opentype/linux-libertine/LinLibertine_R.otf')
for x,title in [(6,'(a) Deployment boundary'),(199,'(b) Checkpointed margin'),(340,'(c) Held-out error')]:p.insert_text((x,11),title,fontname='LinLib',fontsize=8.4,color=(0,0,0))
out.save(figs/'A11.pdf');out.close();orig.close()
# B1: respect supplied typeset \ell and geometry, no attempt to recreate with plain l.
shutil.copyfile('/mnt/data/Figure1(8)(1).pdf',figs/'B01.pdf')
print('All targets emitted: A05 A08 A09 A10 A11 B01 B06')
