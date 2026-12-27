"""Fig. 5 — AT-3: coupling channel and cold-R2 offset against standoff."""
from _common import *
rows=read_csv('at3_standoff.csv'); g=np.array([float(r['standoff_over_nominal']) for r in rows]); mm=np.array([float(r['M_over_Mn']) for r in rows]); sm=np.array([float(r['sd']) for r in rows]); pred=np.array([float(r['as_built_prediction']) for r in rows])
fig,(ax,axr)=plt.subplots(2,1,figsize=(3.5,3.4),gridspec_kw=dict(hspace=0.6)); o=np.argsort(g)
ax.plot(g[o],pred[o],'x',color='k',ms=6,mew=1.2,label='as-built prediction'); ax.errorbar(g,mm,yerr=sm,fmt='o',color='#4c78a8',ms=4,capsize=2,lw=0.7,label='fitted $M/M_n$')
ax.set_ylabel('$M$ / $M_n$'); ax.set_ylim(0.85,1.17); ax.legend(fontsize=6.5,frameon=False,loc='lower center',bbox_to_anchor=(0.5,1.0),ncol=2); ax.set_title('(a) coupling channel against standoff',fontsize=7.5,loc='left',pad=14)
have=[i for i,r in enumerate(rows) if r['cold_R2_offset_Keq']!='']
axr.axhline(0,color='#999',lw=0.5); axr.plot(g[have],[float(rows[i]['cold_R2_offset_Keq']) for i in have],'s',color='#7f7f7f',ms=4)
axr.set_ylabel('cold $R_2$ offset\n(K equiv.)'); axr.set_ylim(-3,1); axr.set_xlabel('standoff / nominal standoff'); axr.set_title('(b) resistance channel against standoff',fontsize=7.5,loc='left')
for a in (ax,axr): a.set_xlim(0.8,1.2); a.spines['top'].set_visible(False); a.spines['right'].set_visible(False)
fig.savefig(os.path.join(FIG,'fig_at3.png'),dpi=300,bbox_inches='tight'); print('fig_at3 ok')
