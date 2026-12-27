"""Fig. 4 — the resistance channel over two decades: recovered step vs DC step, three ladders."""
from _common import *
rows=read_csv('at2_ladders.csv'); dc=np.array([float(r['dc_step_Keq']) for r in rows]); rung=[r['rung'] for r in rows]
fig,ax=plt.subplots(figsize=(3.4,2.7)); xx=np.array([0.03,14]); ax.plot(xx,xx,color='k',lw=0.6,ls=':',label='slope 1')
for n,c,mk in (('ladder_1','#7f7f7f','s'),('ladder_2','#f58518','^'),('ladder_3','#4c78a8','o')):
    m=np.array([float(r[n+'_recovered_Keq']) for r in rows]); s=np.array([float(r[n+'_sd_Keq']) for r in rows]); ok=m>0
    ax.errorbar(dc[ok],m[ok],yerr=s[ok],fmt=mk,color=c,ms=4,lw=0.8,capsize=2,label=n.replace('_',' '))
    for i in np.where(~ok)[0]:
        ax.plot([dc[i]],[abs(m[i])],mk,mfc='none',mec=c,ms=4); ax.annotate('%s, %s: wrong sign\n(|value| shown hollow)'%(rung[i],n.replace('_',' ')),xy=(dc[i],abs(m[i])),xytext=(0.07,0.5),fontsize=6.5,arrowprops=dict(arrowstyle='-',lw=0.5))
ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlim(0.06,14); ax.set_ylim(0.035,14)
ax.set_ylabel('recovered step (K equivalent)'); ax.set_xlabel('DC-pure step of the resistance standard (K equivalent)'); ax.legend(fontsize=6,frameon=False,loc='lower right')
for i,r in enumerate(rung): ax.text(dc[i],14*0.75,r,ha='center',fontsize=7,color='#555')
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
fig.savefig(os.path.join(FIG,'fig_at2_ladder.png'),dpi=300,bbox_inches='tight'); print('fig_at2_ladder ok')
