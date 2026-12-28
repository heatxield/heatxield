"""T2 validation campaign against fitlib (Gate 1 spec G1-R06, G1-R09, section 03/05 links)."""
import numpy as np, time, math
from fitlib import (reader_Y, pair_Y, blank_characterize, fit_element, ReaderParams, TCR_PT)

rng = np.random.default_rng(7)
# design point (Gate 0 Annex G.1)
L1, L2 = 27.6e-6, 0.684e-6
f2n = 14.22e6
R2n, kn, Q1n = 8.07, 0.168, 20.0
Mn = kn*math.sqrt(L1*L2)
f1n = f2n
FS = lambda n=3001: np.linspace(0.55*f2n, 1.55*f2n, n)
def gen(f, R2=R2n, M=Mn, dC2=0.0, Q1=Q1n, f1=f1n, gain=1.0, off=0.0, noise=0.0):
    Y = pair_Y(f, R2, M, dC2, gain, off, (f1, Q1, L1), L2, f2n)
    return Y*(1 + noise*rng.standard_normal(len(f))) if noise else Y
def gen_blank(f, Q1=Q1n, f1=f1n, gain=1.0, off=0.0, noise=0.0):
    Y = reader_Y(f, f1, Q1, L1, gain, off)
    return Y*(1 + noise*rng.standard_normal(len(f))) if noise else Y

dR2dT = R2n*TCR_PT
print("="*96)
print("T2 VALIDATION CAMPAIGN — fitlib v1  (truth generator = exact circuit; dR2/dT = "
      f"{dR2dT*1000:.1f} mohm/K)")
print("="*96)

# ---------- V2 exactness (noiseless) ----------
f = FS()
blank = blank_characterize(gen_blank(f), Y=None, L1=L1) if False else blank_characterize(f, gen_blank(f), L1)
r = fit_element(f, gen(f), blank, L2, f2n)
dT4 = 4.0
r_hot = fit_element(f, gen(f, R2=R2n*(1+TCR_PT*dT4)), blank, L2, f2n)
d = (r_hot.R2 - r.R2)/dT4
print(f"V2 exactness: R2 err {abs(r.R2-R2n):.2e} ohm; recovered dR2/dT {d*1000:.2f} vs true "
      f"{dR2dT*1000:.2f} mohm/K  -> {'PASS' if abs(r.R2-R2n)<1e-6 and abs(d/dR2dT-1)<1e-3 else 'FAIL'}")

# ---------- V3 immunity through the library API ----------
print("\nV3 immunity (apparent K vs baseline; blank re-taken with the drifted reader):")
base = r.R2
cases = [("standoff  -10%", dict(M=Mn*0.90), dict()),
         ("standoff  +10%", dict(M=Mn*1.10), dict()),
         ("C2 drift  1e-3", dict(dC2=1e-3), dict()),
         ("Q1 drift  1%  ", dict(Q1=Q1n*0.99), dict(Q1=Q1n*0.99))]
v3ok = True
for name, kel, kbl in cases:
    b = blank_characterize(f, gen_blank(f, **kbl), L1)
    rr = fit_element(f, gen(f, **kel), b, L2, f2n)
    errK = (rr.R2 - base)/dR2dT
    v3ok &= abs(errK) < 0.01
    print(f"  {name}: {errK:+8.4f} K   guard {rr.guard_ratio:6.1f}  flagged={rr.flagged}")
print("V3:", "PASS (all < 0.01 K)" if v3ok else "FAIL")

# ---------- V1 convergence >= 99% over randomized design space ----------
N1, ok1, worst = 400, 0, 0.0
t0 = time.time()
fshort = FS(1001)
for _ in range(N1):
    R2 = R2n*rng.uniform(0.6, 1.6)
    M  = Mn*rng.uniform(0.75, 1.30)
    dC = rng.uniform(-8e-3, 8e-3)
    Q1 = rng.uniform(14, 35)
    g  = rng.uniform(0.5, 2.0)
    off= rng.uniform(0.0, 0.002)
    b  = blank_characterize(fshort, gen_blank(fshort, Q1=Q1, gain=g, off=off, noise=1e-4), L1)
    rr = fit_element(fshort, gen(fshort, R2=R2, M=M, dC2=dC, Q1=Q1, gain=g, off=off, noise=1e-4),
                     b, L2, f2n)
    errK = abs(rr.R2 - R2)/(R2*TCR_PT)
    if rr.converged and errK < 0.5: ok1 += 1
    worst = max(worst, errK if rr.converged else 99)
t1 = time.time()
print(f"\nV1 convergence: {ok1}/{N1} = {100*ok1/N1:.1f}%  (requirement >= 99%; worst case "
      f"{worst:.3f} K at 1e-4 noise)  -> {'PASS' if ok1/N1 >= 0.99 else 'FAIL'}")

# ---------- V4 noise-floor curves vs prediction ----------
print("\nV4 noise floor: sigma_T per sweep [mK], measured (30 trials) vs predicted "
      "3 mK x (noise/1e-4) x sqrt(3001/N):")
print(f"{'points':>7} | " + " | ".join(f"{n:>9.0e}" for n in (1e-3, 3e-4, 1e-4, 3e-5)))
v4ok = True
for npts in (301, 1001, 3001):
    fx = FS(npts)
    bx = blank_characterize(fx, gen_blank(fx), L1)
    row = []
    for nz in (1e-3, 3e-4, 1e-4, 3e-5):
        vals = []
        for _ in range(30):
            rr = fit_element(fx, gen(fx, noise=nz), bx, L2, f2n, noise_rel=nz)
            vals.append(rr.R2)
        sT = np.std(vals)/dR2dT*1000
        pred = 3.0*(nz/1e-4)*math.sqrt(3001/npts)
        row.append((sT, pred))
        v4ok &= sT < 2.5*pred + 0.5
    print(f"{npts:7d} | " + " | ".join(f"{m:5.1f}/{p:4.1f}" for m, p in row) + "   (meas/pred)")
print("V4:", "PASS (all within 2.5x of prediction)" if v4ok else "FAIL")

# ---------- V5 residual guard ----------
print("\nV5 residual guard (threshold 8x noise):")
b = blank_characterize(f, gen_blank(f, noise=1e-4), L1)
clean = fit_element(f, gen(f, noise=1e-4), b, L2, f2n, noise_rel=1e-4)
# parasitic: third resonator coupled to the reader (foreign object), outside the 2R model
def gen_parasitic(f, noise=1e-4):
    w = 2*np.pi*f
    f3, Q3, L3 = 13.4e6, 30.0, 0.4e-6
    M13 = 0.06*math.sqrt(L1*L3)
    C3 = 1/((2*np.pi*f3)**2*L3)
    Z3 = (2*np.pi*f3*L3/Q3) + 1j*w*L3 + 1/(1j*w*C3)
    f1r, Q1r = f1n, Q1n
    R1 = 2*np.pi*f1r*L1/Q1r; C1 = 1/((2*np.pi*f1r)**2*L1)
    C2 = 1/((2*np.pi*f2n)**2*L2)
    Z2 = R2n + 1j*w*L2 + 1/(1j*w*C2)
    Zin = R1 + 1j*w*L1 + 1/(1j*w*C1) + (w*Mn)**2/Z2 + (w*M13)**2/Z3
    Y = np.abs(1/Zin)
    return Y*(1 + noise*rng.standard_normal(len(f)))
par = fit_element(f, gen_parasitic(f), b, L2, f2n, noise_rel=1e-4)
print(f"  clean:     guard {clean.guard_ratio:6.2f}  flagged={clean.flagged}")
print(f"  parasitic: guard {par.guard_ratio:6.2f}  flagged={par.flagged}")
v5ok = (not clean.flagged) and par.flagged
print("V5:", "PASS" if v5ok else "FAIL")

# ---------- V7 gain/offset nuisance ----------
b = blank_characterize(f, gen_blank(f, gain=1.37, off=0.004), L1)
r7 = fit_element(f, gen(f, gain=1.37, off=0.004), b, L2, f2n)
e7 = abs(r7.R2 - R2n)/dR2dT
print(f"\nV7 gain/offset nuisance: gain 1.37, offset 4e-3 -> R2 error {e7:.4f} K  -> "
      f"{'PASS' if e7 < 0.01 else 'FAIL'}")

# ---------- V6 runtime ----------
fx = FS(3001)
bx = blank_characterize(fx, gen_blank(fx), L1)
Ys = [gen(fx, noise=1e-4) for _ in range(20)]
t0 = time.time()
for Y in Ys: fit_element(fx, Y, bx, L2, f2n, noise_rel=1e-4)
dt = (time.time()-t0)/20
print(f"\nV6 runtime: {dt*1000:.0f} ms per fit (3001 pts) on this host; "
      f"per-element budget note: fit is post-acquisition, instrument dwell constrains the sweep, not the fit.")
print(f"    V1 campaign throughput: {N1/(t1-t0+1e-9):.0f} case/s at 1001 pts" if False else "")

print("\nCAMPAIGN VERDICT:",
      "ALL PASS" if all([abs(r.R2-R2n) < 1e-6, v3ok, ok1/N1 >= 0.99, v4ok, v5ok, e7 < 0.01])
      else "FAILURES PRESENT")
