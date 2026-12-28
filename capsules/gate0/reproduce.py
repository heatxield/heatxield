"""reproduce.py — regenerate every computed figure of TechNote 1 (sections 5 and 6) with one command.

Usage:  python reproduce.py            (~2-4 min; add --fast for a reduced-trials run)
Then:   python validate_t2.py          (the full 400-case validation campaign)

Each block prints: the note's claim, the value computed here from the exact circuit model,
and PASS/FAIL against the note's own criterion. Truth generator = the same pair_Y model the
estimator fits (exactness claims are on-model by construction, as the note states).
"""
import sys, math, time
import numpy as np
from fitlib import reader_Y, pair_Y, blank_characterize, fit_element, TCR_PT

FAST = "--fast" in sys.argv
rng = np.random.default_rng(7)

# demonstrative design point (identical to validate_t2; fenced by the note's Sec. 3 footnote)
L1, L2 = 27.6e-6, 0.684e-6
f2n = 14.22e6
R2n, kn, Q1n = 8.07, 0.168, 20.0
Mn = kn*math.sqrt(L1*L2)
dR2dT = R2n*TCR_PT                       # ohm per kelvin
FS = lambda n=3001: np.linspace(0.55*f2n, 1.55*f2n, n)

def gen(f, R2=R2n, M=Mn, dC2=0.0, Q1=Q1n, gain=1.0, off=0.0, noise=0.0, r=rng):
    Y = pair_Y(f, R2, M, dC2, gain, off, (f2n, Q1, L1), L2, f2n)
    return Y*(1 + noise*r.standard_normal(len(f))) if noise else Y

def gen_blank(f, Q1=Q1n, gain=1.0, off=0.0, noise=0.0, r=rng):
    Y = reader_Y(f, f2n, Q1, L1, gain, off)
    return Y*(1 + noise*r.standard_normal(len(f))) if noise else Y

def single_width_K(f, Y):
    """The naive reading the note contrasts against: half-power width of the lower maximum,
    converted to kelvin via the element linewidth-temperature chain."""
    y = Y - np.min(Y)
    ip = [i for i in range(2, len(f)-2) if y[i] > y[i-1] and y[i] > y[i+1] and y[i] > 0.25*np.max(y)]
    iA = ip[0]
    half = y[iA]/np.sqrt(2)
    li, ri = iA, iA
    while li > 0 and y[li] > half: li -= 1
    while ri < len(f)-1 and y[ri] > half: ri += 1
    W = f[ri] - f[li]
    dWdT = 0.5*(dR2dT/(2*np.pi*L2))      # width of a maximum ~ (gamma1+gamma2)/2
    return W, dWdT

results = []
def report(tag, claim, value, ok):
    results.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}\n       note: {claim}\n       here: {value}\n")

print("="*100)
print("TECHNOTE 1 — REPRODUCTION RUN (Secs. 5-6). Design point:",
      f"L2={L2*1e6:.3f} uH, R2={R2n} ohm, k={kn}, f2n={f2n/1e6:.2f} MHz, Q1={Q1n}")
print("="*100, "\n")

# ---- Sec. 3 recitals as computed outputs -------------------------------------------------
gamma2 = R2n/(2*np.pi*L2)
Q2 = 2*np.pi*f2n*L2/R2n
dWdT_kHz = 0.5*(dR2dT/(2*np.pi*L2))/1e3
report("Sec.3 working point",
       '"working frequency of the order of fourteen megahertz"; width sensitivity "of the order of four kilohertz per kelvin"; Q of order unity',
       f"f2n = {f2n/1e6:.2f} MHz; d(width)/dT = {dWdT_kHz:.2f} kHz/K; element Q2 = {Q2:.2f}",
       13e6 < f2n < 15e6 and 2.0 < dWdT_kHz < 6.0 and 0.3 < Q2 < 30)

# ---- Sec. 5 noise law: 3 mK per sweep at 1e-4/pt, ~3000 points ---------------------------
f = FS()
b = blank_characterize(f, gen_blank(f), L1)
trials = 12 if FAST else 30
vals = [fit_element(f, gen(f, noise=1e-4), b, L2, f2n, noise_rel=1e-4).R2 for _ in range(trials)]
sT = np.std(vals)/dR2dT*1000
report("Sec.5 noise law",
       '"noise of one part in ten thousand per point over approximately three thousand points -> approximately three thousandths of a kelvin per sweep"',
       f"sigma_T = {sT:.2f} mK per sweep ({trials} trials, 3001 pts, 1e-4/pt)",
       sT < 2.5*3.0)   # the AT-5 acceptance bound

# ---- Sec. 5 sqrt-N aggregation ------------------------------------------------------------
rows = []
for npts in (301, 1001, 3001):
    fx = FS(npts)
    bx = blank_characterize(fx, gen_blank(fx), L1)
    v = [fit_element(fx, gen(fx, noise=1e-4), bx, L2, f2n, noise_rel=1e-4).R2
         for _ in range(8 if FAST else 20)]
    rows.append((npts, np.std(v)/dR2dT*1000, 3.0*math.sqrt(3001/npts)))
ok = all(m < 2.5*p + 0.5 for _, m, p in rows)
report("Sec.5 aggregation (reciprocal square root of the number of points combined)",
       '"the resolution improves as the reciprocal square root of the effective number..." (per-sweep analogue over points)',
       "; ".join(f"{n} pts: {m:.1f} mK (law {p:.1f})" for n, m, p in rows), ok)

# ---- Sec. 4.3 / AT-2..AT-4 immunity zeros, incl. the -1.2e-3 bench realisation ------------
base = fit_element(f, gen(f), blank_characterize(f, gen_blank(f), L1), L2, f2n)
cases = [("AT-3 standoff -10%", dict(M=Mn*0.90), dict()),
         ("AT-3 standoff +10%", dict(M=Mn*1.10), dict()),
         ("AT-4 detune -1.2e-3", dict(dC2=-1.2e-3), dict()),
         ("filed class detune +1e-3", dict(dC2=+1e-3), dict()),
         ("reader-Q drift 1% (blank re-pinned)", dict(Q1=Q1n*0.99), dict(Q1=Q1n*0.99))]
allok = True
lines = []
for name, kel, kbl in cases:
    bb = blank_characterize(f, gen_blank(f, **kbl), L1)
    rr = fit_element(f, gen(f, **kel), bb, L2, f2n)
    eK = (rr.R2 - base.R2)/dR2dT
    okc = abs(eK) < 0.01
    if "detune" in name and "dC2" in kel:
        det_ok = abs(rr.dC2/kel["dC2"] - 1) < 0.02
        okc = okc and det_ok
        lines.append(f"{name}: dT = {eK:+.4f} K, fitted detune/injected = {rr.dC2/kel['dC2']:.4f}")
    else:
        lines.append(f"{name}: dT = {eK:+.4f} K")
    allok &= okc
report("Sec.4.3 immunity / AT-3, AT-4 (bound: the filed 'one hundredth of a kelvin equivalent')",
       '"unchanged to better than one hundredth of a kelvin equivalent"; AT-4 detuning reported within 2%',
       " | ".join(lines), allok)

# ---- Sec. 5 uncorrected contrast: single width vs 10% standoff ----------------------------
f0 = FS()
W_a, dWdT = single_width_K(f0, gen(f0))
W_b, _    = single_width_K(f0, gen(f0, M=Mn*1.10))
contrastK = (W_b - W_a)/dWdT
report("Sec.5 uncorrected contrast (what the fit removes)",
       '"a single width displaced by an amount equivalent to about ten kelvin per ten per cent of standoff"',
       f"naive single-width displacement = {abs(contrastK):.1f} K per +10% standoff (fit above: <0.01 K)",
       3.0 < abs(contrastK) < 40.0)

# ---- AT-1 premise (simulated form) --------------------------------------------------------
b1 = blank_characterize(f, gen_blank(f, noise=1e-4, r=np.random.default_rng(11)), L1)
b2 = blank_characterize(f, gen_blank(f, noise=1e-4, r=np.random.default_rng(12)), L1)
drift = max(abs(b2.f1/b1.f1 - 1), abs(b2.Q1/b1.Q1 - 1), abs(b2.gain/b1.gain - 1))
report("AT-1 blank premise (simulated: two independent noisy blanks, stable reader)",
       "reader-parameter drift <= 1% between blanks (hardware criterion; here the recovery floor)",
       f"max relative parameter difference = {drift:.2e}", drift < 0.01)

# ---- AT-6 band plan: threshold inputs + mechanism demonstration --------------------------
gamma2_Hz = R2n/(2*np.pi*L2)
def gen_chain(f, dT_neigh, off_lw, k23, noise=1e-4, r=rng):
    """Neighbour island loading the addressed element (chain topology): reader--element (Mn),
    element--neighbour (k23). Demonstration at an ASSUMED k23; the AT-6 bench criterion is
    evaluated at the fixture's measured coupling, per the pre-registered test."""
    w = 2*np.pi*f
    f3 = f2n + off_lw*gamma2_Hz
    R3 = R2n*(1 + TCR_PT*dT_neigh)
    C2 = 1/((2*np.pi*f2n)**2*L2); C3 = 1/((2*np.pi*f3)**2*L2)
    M23 = k23*L2
    Z3 = R3 + 1j*w*L2 + 1/(1j*w*C3)
    Z2 = R2n + 1j*w*L2 + 1/(1j*w*C2) + (w*M23)**2/Z3
    R1 = 2*np.pi*f2n*L1/Q1n; C1 = 1/((2*np.pi*f2n)**2*L1)
    Zin = R1 + 1j*w*L1 + 1/(1j*w*C1) + (w*Mn)**2/Z2
    Y = np.abs(1/Zin)
    return Y*(1 + noise*r.standard_normal(len(f))) if noise else Y

bb = blank_characterize(f, gen_blank(f, noise=1e-4), L1)
k23_demo = 0.05
lines, disp = [], {}
for off_lw in (0, 1, 2, 3):
    rc = fit_element(f, gen_chain(f, 0.0, off_lw, k23_demo), bb, L2, f2n, noise_rel=1e-4)
    rh = fit_element(f, gen_chain(f, 10.0, off_lw, k23_demo), bb, L2, f2n, noise_rel=1e-4)
    d = (rh.R2 - rc.R2)/dR2dT/10.0*1000
    disp[off_lw] = abs(d)
    lines.append(f"off {off_lw} lw: {d:+7.1f} mK/K (guard {rh.guard_ratio:.0f}, flagged={rh.flagged})")
monotone = disp[1] > disp[2] > disp[3]
same_band_class = 20.0 < disp[0] < 500.0        # the filed same-band example class (~150 mK/K)
ok6 = same_band_class and monotone and disp[3] < disp[0]/10
report("AT-6 band plan: threshold inputs regenerate; mechanism demonstrated (non-normative k23)",
       'threshold inputs: AT-5 floor (above) and the element linewidth (the band quantum); '
       'filed same-band class ~0.15 K/K; suppression grows with offset (filed: offset "at least one '
       'resonance linewidth", preferably one to three)',
       f"linewidth = {gamma2_Hz/1e6:.2f} MHz (band quantum); demo at k23={k23_demo}: " + " | ".join(lines)
       + f"; AT-5 floor {sT:.1f} mK. Same-band in filed class: {same_band_class}; suppression "
         f"monotone for >=1 lw: {monotone}. Note: the same-band neighbour is also VISIBLE to the "
         f"guard -- band-planned operation removes both the displacement and the flag; the bench "
         f"pass point within the filed one-to-three-linewidth range is a fixture-geometry choice, "
         f"and the coupling-matrix correction of the filed sets remains combinable (P3 claim 11).",
       ok6)

# ---- AT-7 guard ---------------------------------------------------------------------------
def gen_parasitic(f, noise=1e-4, r=rng):
    w = 2*np.pi*f
    f3, Q3, L3 = 13.4e6, 30.0, 0.4e-6
    M13 = 0.06*math.sqrt(L1*L3)
    C3 = 1/((2*np.pi*f3)**2*L3)
    Z3 = (2*np.pi*f3*L3/Q3) + 1j*w*L3 + 1/(1j*w*C3)
    R1 = 2*np.pi*f2n*L1/Q1n; C1 = 1/((2*np.pi*f2n)**2*L1)
    C2 = 1/((2*np.pi*f2n)**2*L2)
    Z2 = R2n + 1j*w*L2 + 1/(1j*w*C2)
    Zin = R1 + 1j*w*L1 + 1/(1j*w*C1) + (w*Mn)**2/Z2 + (w*M13)**2/Z3
    Y = np.abs(1/Zin)
    return Y*(1 + noise*r.standard_normal(len(f)))
bcl = blank_characterize(f, gen_blank(f, noise=1e-4), L1)
clean = fit_element(f, gen(f, noise=1e-4), bcl, L2, f2n, noise_rel=1e-4)
par = fit_element(f, gen_parasitic(f), bcl, L2, f2n, noise_rel=1e-4)
report("AT-7 guard (foreign conductor flagged, never silently accepted)",
       "residual >> threshold on a foreign resonator; clean sweep not flagged",
       f"clean guard {clean.guard_ratio:.1f} flagged={clean.flagged} | parasitic guard {par.guard_ratio:.1f} flagged={par.flagged}",
       (not clean.flagged) and par.flagged)

print("="*100)
print("REPRODUCTION VERDICT:", "ALL PASS" if all(results) else "FAILURES PRESENT",
      f"({sum(results)}/{len(results)})")
print("Full 400-case validation: python validate_t2.py")
print("="*100)
