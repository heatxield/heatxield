"""Fig. 3 — one reading on hardware: reader alone, coupled sweep, two-resonator fit, residual."""
from _common import *
import pairmodel as pm
from scipy.signal import find_peaks
rows=read_csv('split_reading.csv'); P=read_json('split_params.json'); L=P['ledger']
x=np.array([float(r['x_f_over_f1']) for r in rows]); y=np.array([float(r['y_coupled_norm']) for r in rows]); yb=np.array([float(r['y_reader_alone_model_norm']) for r in rows])
yf=pm.pair_y(x,L['rho'],L['k'],L['dC2'],L['gain'],L['offset'],P['Q1'],P['nu'])
Z=1/y; Zf=1/yf; Zb=1/yb; pk,_=find_peaks(Zf,prominence=0.01)
fig,(ax,ax2)=plt.subplots(2,1,figsize=(3.5,3.6),gridspec_kw=dict(height_ratios=[2.2,1],hspace=0.08),sharex=True)
ax.semilogy(x,Zb,'-',color='#9aa5b1',lw=1.4,label='reader alone (blank)')
ax.semilogy(x,Z,'o',ms=1.6,color='#152238',label='coupled sweep, %d points'%len(x))
ax.semilogy(x,Zf,'-',color='#D9731A',lw=1.2,label='two-resonator fit, reader held')
for p in pk: ax.annotate('',xy=(x[p],Zf[p]*1.15),xytext=(x[p],Zf[p]*2.6),arrowprops=dict(arrowstyle='->',color='#D9731A',lw=1))
ax.set_ylabel('|Z| / blank peak'); ax.legend(frameon=False,fontsize=6.5,loc='upper right')
ax2.plot(x,(y-yf)/y*100,'-',color='#152238',lw=0.6); ax2.axhline(0,color='#999',lw=0.6)
ax2.set_ylim(-10,10); ax2.set_ylabel('residual (% of signal)'); ax2.set_xlabel('frequency / reader resonance $f_1$'); ax2.set_xlim(x[0],x[-1])
for a in (ax,ax2): a.spines['top'].set_visible(False); a.spines['right'].set_visible(False)
fig.savefig(os.path.join(FIG,'fig_split.png'),dpi=300,bbox_inches='tight'); print('fig_split: maxima at x =',np.round(x[pk],3))
