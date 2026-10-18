from pathlib import Path
import fitz,json,shutil,re,subprocess
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import TwoSlopeNorm
R=Path(__file__).resolve().parents[1]; O=R/'figures'; data=R/'data'
font_manager.fontManager.addfont('/usr/share/fonts/opentype/linux-libertine/LinLibertine_R.otf')
plt.rcParams.update({'font.family':'Linux Libertine O','font.size':8,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7,'pdf.fonttype':42,'ps.fonttype':42})
adata=pd.read_csv(data/'A_deployment.csv'); hdata=pd.read_csv(data/'A_holdout.csv')
assert len(adata)==24 and len(hdata)==12
assert np.isclose(adata.speedup.min(),.653,atol=.0005) and np.isclose(adata.speedup.max(),3.359,atol=.0005)
assert (adata.speedup>1).sum()==17
for filename,df in [('A_deployment.csv',adata),('A_holdout.csv',hdata)]:
 (R/'data').mkdir(exist_ok=True);df.to_csv(R/'data'/filename,index=False)
def base(w,h):
 fig=plt.figure(figsize=(w,h)); ax=fig.add_axes([.16,.25,.80,.68]);ax.spines[['top','right']].set_visible(False);ax.tick_params(length=2,pad=2);return fig,ax
# A7a: every archived configuration at its unjittered native coordinate.
f,a=base(3.34,1.77)
for sk,m,lab in [(0,'o','Balanced'),(1,'s','Skewed')]:
 df=adata[adata['skew']==sk];a.plot(df.pair_proxy/1e6,df.speedup,linestyle='none',marker=m,fillstyle='none',markersize=3.6,label=lab)
a.axhline(1,ls='--',lw=.7);a.set_ylim(.45,3.7);a.set_xlim(0,8);a.set_xlabel('Candidate-pair capacity (millions)',labelpad=3);a.set_ylabel('Baseline/LagFuse latency',labelpad=3);a.legend(frameon=False,ncol=2,fontsize=7,loc='upper right',handletextpad=.2,columnspacing=.7)
f.text(.02,.97,'(a) Per-configuration ratios',va='top',fontsize=8)
f.savefig(O/'A07a.pdf');plt.close(f)
# A7b uses the frozen printed five-number summary, not inferred samples.
f=plt.figure(figsize=(3.34,1.03));a=f.add_axes([.16,.39,.80,.42]);a.bxp([dict(med=1.228,q1=.934,q3=1.609,whislo=.653,whishi=3.359,fliers=[])],vert=False,showfliers=False,positions=[0],widths=.45)
a.axvline(1,ls='--',lw=.7);a.set_xlim(.45,3.55);a.set_xticks([.5,1,1.5,2,2.5,3,3.5]);a.set_yticks([]);a.set_xlabel('Baseline/LagFuse latency',labelpad=2);a.tick_params(length=2,pad=2);a.spines[['top','left','right']].set_visible(False);f.text(.02,.98,'(b) Five-number summary',va='top',fontsize=8);f.savefig(O/'A07b.pdf');plt.close(f)
d=fitz.open();p=d.new_page(width=240.48,height=201.6)
for n,rect in [('A07a.pdf',(0,0,240.48,127.44)),('A07b.pdf',(0,127.44,240.48,201.6))]:
 t=fitz.open(O/n);p.show_pdf_page(fitz.Rect(rect),t,0)
d.save(O/'A07.pdf');d.close()
# A9 two diagnostics, each rendered independently then assembled.
for name,df,title in [('A09a',adata,'(a) Deployment grid'),('A09b',hdata,'(b) Held-out container trace')]:
 f,a=base(3.45,1.58)
 for sk,m,lab in [(0,'o','Balanced'),(1,'s','Skewed')]:
  v=df[df['skew']==sk];a.plot(v.pair_proxy/v.measurement_rows,v.speedup,linestyle='none',marker=m,fillstyle='none',markersize=3.6,label=lab)
 a.set_xscale('log');a.set_ylim(.45,4.5);a.axhline(1,ls='--',lw=.7);a.set_ylabel('Baseline/LagFuse latency',labelpad=2);a.set_xlabel('Candidate capacity/measurement',labelpad=3);a.set_title(title,fontsize=8,pad=4)
 if name=='A09a':a.legend(frameon=False,ncol=2,fontsize=7,loc='upper left',handletextpad=.2,columnspacing=.6)
 f.savefig(O/(name+'.pdf'));plt.close(f)
d=fitz.open();p=d.new_page(width=504,height=115.4)
for n,rect in [('A09a.pdf',(0,0,248.4,113.76)),('A09b.pdf',(255.6,0,504,113.76))]:
 t=fitz.open(O/n);p.show_pdf_page(fitz.Rect(rect),t,0)
d.save(O/'A09.pdf');d.close()
# B6: reproduce ratio of route medians from all 1680 profiles. Not median paired ratio.
runs=pd.read_csv(data/'B_phase_map_profile_runs.csv')
g=runs.groupby(['threshold_width','window_width','route']).latency_ms.median().unstack('route')
v=(g['raw']/g['state']).unstack('window_width')
assert runs.shape[0]==1680 and v.shape==(4,6)
assert abs(v.values.min()-.457)<.001 and abs(v.values.max()-1.064)<.001
v.to_csv(R/'data/B06_ratio_of_medians.csv')
f=plt.figure(figsize=(3.34,1.82));a=f.add_axes([.16,.26,.67,.65]);im=a.imshow(v.values,aspect='auto',cmap='RdBu_r',norm=TwoSlopeNorm(vmin=.4,vcenter=1,vmax=1.1))
a.set_xticks(range(6),['5','10','30','60','120','480']);a.set_yticks(range(4),['300','600','1800','3600']);a.set_xlabel('Window width (min)',labelpad=3);a.set_ylabel('State-cell width (s)',labelpad=3);a.tick_params(length=0,pad=3)
for (i,j),x in np.ndenumerate(v.values):
 c=im.cmap(im.norm(x));lum=.2126*c[0]+.7152*c[1]+.0722*c[2]
 a.text(j,i,f'{x:.2f}',ha='center',va='center',fontsize=7,color='white' if lum<.52 else 'black')
c=f.colorbar(im,ax=a,fraction=.045,pad=.035);c.ax.tick_params(labelsize=6,length=2);c.set_label('Raw/state latency',fontsize=7,labelpad=2);f.savefig(O/'B06.pdf');plt.close(f)

from lxml import etree as E
# B3: replace the actual curve in its original paint order, not behind the background.
src=R/'data/B03_original_vector.pdf';p=fitz.open(src)[0];svg=E.fromstring(p.get_svg_image(text_as_path=True).encode());ns={'s':'http://www.w3.org/2000/svg'}
curve=[el for el in svg.xpath('.//s:path',namespaces=ns) if el.get('stroke-width')=='1.05'][0];parent=curve.getparent();ix=parent.index(curve);parent.remove(curve)
coords=p.get_drawings()[33]['items'];pts=[coords[0][1]]+[v[2] for v in coords]
path=E.Element('{http://www.w3.org/2000/svg}path',attrib={'d':' '.join(f'M{q.x} 102.088654 L{q.x} {q.y}' for q in pts),'fill':'none','stroke':'#a0a0a0','stroke-width':'.45'})
parent.insert(ix,path);(R/'figures/B03_native_stems.svg').write_bytes(E.tostring(svg));subprocess.run(['inkscape',str(R/'figures/B03_native_stems.svg'),'--export-type=pdf','--export-filename='+str(R/'figures/B03.pdf')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

print("Rebuilt A7, A9, B3, B6 from retained inputs; all other artwork is frozen.")

# Preserve font glyphs as outlines to avoid OTF/CFF-in-TrueType embedding warnings.
from outline_figure_fonts import outline_pdf
for name in ['A07.pdf','A09.pdf','B06.pdf']:
    outline_pdf(O/name)
