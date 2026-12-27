"""Fig. 7 — Allan deviation of the fitted R2 against averaging time (unattended 30-read set; 16 baseline reads of the repeat set)."""
from _common import *
rows=read_csv('at5_series.csv'); S={}
for r in rows: S.setdefault(r['series'],[]).append(float(r['R2_minus_series_mean_Keq']))
def adev(x,m):
    x=np.array(x); n=len(x)//m; y=x[:n*m].reshape(n,m).mean(1); return np.sqrt(0.5*np.mean(np.diff(y)**2))*1e3
u=S['unattended_30_reads_20s']; b=S['repeat_set_16_baseline_reads']
mu=[1,2,3,5,6,10]; au=[adev(u,m) for m in mu]; mb=[1,2,4]; ab=[adev(b,m) for m in mb]
fig,ax=plt.subplots(figsize=(3.5,2.4))
ax.loglog(mu,au,'o-',color='#4c78a8',ms=4,lw=0.8,label='unattended set (30 reads, 20 s apart)'); ax.loglog(mb,ab,'s-',color='#7f7f7f',ms=4,lw=0.8,label='repeat set, 16 baseline reads')
m=np.array([1,10]); ax.loglog(m,au[0]/np.sqrt(m),'--',color='#4c78a8',lw=0.7,label='white, from the single-read value')
ax.axhline(52.3,color='#f58518',lw=0.7,ls=':',label='noise-law prediction from the measured per-point noise')
ax.set_xlabel('averaging time (reads)'); ax.set_ylabel('Allan deviation of $R_2$ (mK equiv.)'); ax.set_ylim(8,150); ax.set_xticks([1,2,3,5,10]); ax.set_xticklabels(['1','2','3','5','10'])
ax.legend(frameon=False,fontsize=6,loc='lower center',bbox_to_anchor=(0.5,1.0),ncol=1); ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
fig.savefig(os.path.join(FIG,'fig_adev.png'),dpi=300,bbox_inches='tight')
out='Allan deviation (mK-eq): unattended %s at %s reads; repeat set %s at %s reads'%([round(float(a),1) for a in au],mu,[round(float(a),1) for a in ab],mb)
open(os.path.join(OUT,'allan.txt'),'w').write(out+'\n'); print(out)
