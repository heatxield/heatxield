"""Fig. 2 — signature of each fitted parameter on the sweep (relative derivative, unit r.m.s.)."""
from _common import *
import pairmodel as pm
P=read_json('sens_params.json'); x=np.linspace(P['x_min'],P['x_max'],P['n_points'])
a=(P['rho'],P['k'],P['dC2'],P['gain'],P['offset'],P['Q1'],P['nu']); y0=pm.pair_y(x,*a); eps=1e-3
def J(i,rel=True):
    b=list(a); b[i]=b[i]*(1+eps) if rel else b[i]+eps; return (pm.pair_y(x,*b)-y0)/eps/y0
S={'$R_2$':(J(0),'#D9731A'),'$M$':(J(1),'#4c78a8'),'$\\delta C_2$':(J(2,False),'#54a24b'),'gain':(J(3),'#9aa5b1')}
fig,ax=plt.subplots(figsize=(3.5,2.4))
for n,(j,c) in S.items(): ax.plot(x,j/np.sqrt(np.mean(j**2)),'-',lw=1.3,color=c,label=n)
ax.axhline(0,color='#999',lw=0.6); ax.set_xlim(x[0],x[-1]); ax.set_xlabel('frequency / reader resonance $f_1$'); ax.set_ylabel('signature (normalised to unit r.m.s.)')
ax.legend(frameon=False,fontsize=6.5,ncol=4,loc='upper center',bbox_to_anchor=(0.5,1.12)); ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
fig.savefig(os.path.join(FIG,'fig_sens.png'),dpi=300,bbox_inches='tight')
r=np.sqrt(np.mean(J(0)**2)); print('fig_sens: r.m.s. signature ratios M/R2 = %.2f, dC2/R2 = %.2f'%(np.sqrt(np.mean(J(1)**2))/r,np.sqrt(np.mean(J(2,False)**2))/r))
