"""Fig. 6 — AT-4: detune channel and resistance channel during the perturbation window."""
from _common import *
rows=read_csv('at4_window.csv'); t=np.array([float(r['t_min']) for r in rows]); C=np.array([float(r['dC2_minus_cold_mean']) for r in rows]); R=np.array([float(r['R2_minus_cold_mean_Keq']) for r in rows]); blk=[r['block'] for r in rows]
B={b:[i for i,x in enumerate(blk) if x==b] for b in ('cold1','perturbed','cold2')}
fig,(ax2,ax2r)=plt.subplots(2,1,figsize=(3.5,3.6),gridspec_kw=dict(hspace=0.6,height_ratios=[1.3,1]))
p=B['perturbed']
for a in (ax2,ax2r): a.axvspan(t[p[0]]-0.5,t[p[-1]]+0.5,color='#f58518',alpha=0.15,lw=0); a.set_xlim(-0.5,9.5)
ax2.plot(t,C*1e4,'o',color='#4c78a8',ms=3.5)
for b in B.values(): ax2.hlines(C[b].mean()*1e4,t[b[0]]-0.3,t[b[-1]]+0.3,color='#4c78a8',lw=0.8)
ax2.set_ylabel('$\\delta C_2$ − cold mean (×10⁻⁴)'); ax2.set_ylim(-0.6,4.2); ax2.set_title('(a) detune channel; perturbation applied in the shaded window',fontsize=7.5,loc='left')
ax2r.axhline(0,color='#999',lw=0.5); ax2r.plot(t,R,'s',color='#7f7f7f',ms=3.5)
for b in B.values(): ax2r.hlines(R[b].mean(),t[b[0]]-0.3,t[b[-1]]+0.3,color='#7f7f7f',lw=0.8)
ax2r.set_ylabel('$R_2$ − cold mean\n(K equiv.)'); ax2r.set_ylim(-0.45,0.2); ax2r.set_xlabel('time (min)'); ax2r.set_title('(b) resistance channel in the same window',fontsize=7.5,loc='left')
for a in (ax2,ax2r): a.spines['top'].set_visible(False); a.spines['right'].set_visible(False)
fig.savefig(os.path.join(FIG,'fig_at4.png'),dpi=300,bbox_inches='tight')
print('fig_at4: perturbed-block dC2 term %+.2e, R2 term %+.3f K-eq'%(C[p].mean(),R[p].mean()))
