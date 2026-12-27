"""Refits the Fig. 3 reading from data/split_reading.csv with the dimensionless blank-pinned fit
and compares with the parameters of record. Writes outputs/refit_split.txt."""
from _common import *
import pairmodel as pm
rows=read_csv('split_reading.csv'); P=read_json('split_params.json')
x=np.array([float(r['x_f_over_f1']) for r in rows]); y=np.array([float(r['y_coupled_norm']) for r in rows])
(rho,k,dC2,g,o),rel=pm.fit_pair(x,y,P['Q1'],P['nu'],p0=[0.2,0.35,0.0,P['reader_alone']['gain'],P['reader_alone']['offset']])
L=P['ledger']
lines=['Fig. 3 reading — dimensionless blank-pinned fit (Q1 = %.3f and nu = %.4f held from the blank)'%(P['Q1'],P['nu']),
       '%-8s %12s %12s %12s'%('param','ledger','refit','refit/ledger-1'),
       *('%-8s %12.6f %12.6f %+12.2e'%(n,L[n],v,v/L[n]-1) for n,v in zip(['rho','k','dC2','gain','offset'],[rho,k,dC2,g,o])),
       'r.m.s. residual / r.m.s. signal = %.4f  (the static fixture misfit; the per-point noise is ~1e-3)'%rel,
       'kelvin-equivalent of the rho difference: %+.3f K'%pm.kelvin_equivalent(rho,L['rho']),
       'Note: the implementation of record stops short of the least-squares minimum along a flat direction by a',
       'factor that is constant within a data set (see README, "Reproduction"); differences and ratios are unaffected.']
open(os.path.join(OUT,'refit_split.txt'),'w').write('\n'.join(lines)+'\n'); print('\n'.join(lines))
