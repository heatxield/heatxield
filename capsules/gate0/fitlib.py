"""fitlib — Gate 1 T2 production fit library (v1).

Implements the estimator of Gate 0 Annex G.3 / Gate 1 spec section 01:
  blank_characterize : reader parameters from a blank sweep (position 94)
  fit_element        : blank-pinned fit of the coupled pair; params (R2, M, dC2, gain, offset)
  Residual guard     : flag when the model does not represent the arrangement (G1-R09)

Conventions: magnitude fit on |Y| = gain*|1/Zin| + offset; frequencies in Hz, SI throughout.
Temperature chain: dR2/dT = R2_path * TCR (caller supplies TCR; default platinum 3600 ppm/K).
"""
from dataclasses import dataclass, field
import numpy as np
from scipy.optimize import least_squares

TCR_PT = 3600e-6

# ----------------------------- models -----------------------------
def reader_Y(f, f1, Q1, L1, gain=1.0, offset=0.0):
    w = 2*np.pi*f
    w1 = 2*np.pi*f1
    R1 = w1*L1/Q1
    C1 = 1.0/(w1*w1*L1)
    Z = R1 + 1j*w*L1 + 1.0/(1j*w*C1)
    return gain*np.abs(1.0/Z) + offset

def pair_Y(f, R2, M, dC2, gain, offset, reader, L2, f2n):
    """|Y| of the coupled pair. reader = (f1, Q1, L1) pinned. f2n = nominal island frequency;
    dC2 = relative tuning-capacitance deviation from the value resonating at f2n."""
    f1, Q1, L1 = reader
    w = 2*np.pi*f
    w1 = 2*np.pi*f1
    R1 = w1*L1/Q1
    C1 = 1.0/(w1*w1*L1)
    C2 = (1.0/((2*np.pi*f2n)**2 * L2))*(1.0 + dC2)
    Z2 = R2 + 1j*w*L2 + 1.0/(1j*w*C2)
    Zin = R1 + 1j*w*L1 + 1.0/(1j*w*C1) + (w*M)**2/Z2
    return gain*np.abs(1.0/Zin) + offset

# ----------------------------- results -----------------------------
@dataclass
class ReaderParams:
    f1: float; Q1: float; L1: float; gain: float; offset: float
    residual_rms: float
    def tuple3(self): return (self.f1, self.Q1, self.L1)

@dataclass
class FitResult:
    R2: float; M: float; dC2: float; gain: float; offset: float
    residual_rms: float; noise_est: float; guard_ratio: float
    flagged: bool; converged: bool; nfev: int
    cov: np.ndarray = field(default=None, repr=False)
    def temperature_delta(self, R2_ref, tcr=TCR_PT):
        """Kelvin equivalent of (R2 - R2_ref)."""
        return (self.R2 - R2_ref)/(R2_ref*tcr)

# ----------------------------- blank -----------------------------
def blank_characterize(f, Y, L1, guard_threshold=8.0):
    """Fit (f1, Q1, gain, offset) of the reader alone; L1 held at the design value."""
    i0 = int(np.argmax(Y))
    f1_0 = f[i0]
    half = (Y[i0] + np.median(Y))/2
    above = Y > half
    W0 = (f[np.max(np.where(above))] - f[np.min(np.where(above))]) or (f[1]-f[0])*10
    Q1_0 = max(2.0, f1_0/max(W0, 1.0))
    g0 = (Y[i0] - np.median(Y))/max(reader_Y(np.array([f1_0]), f1_0, Q1_0, L1)[0], 1e-12)
    p0 = [f1_0, Q1_0, max(g0, 1e-6), float(np.median(Y))*0.5]
    def resid(p):
        return reader_Y(f, p[0], abs(p[1]), L1, abs(p[2]), p[3]) - Y
    sol = least_squares(resid, p0, xtol=1e-14, ftol=1e-14, max_nfev=4000)
    rms = float(np.sqrt(np.mean(sol.fun**2)))
    return ReaderParams(sol.x[0], abs(sol.x[1]), L1, abs(sol.x[2]), sol.x[3], rms)

# ----------------------------- element fit -----------------------------
def _init_from_peaks(f, Y, reader, L2, f2n):
    """Peak-based initialisation per G1-R06: separation -> M, widths (2W-W1 rule) -> R2."""
    y = Y - np.min(Y)
    ip = [i for i in range(2, len(f)-2)
          if y[i] > y[i-1] and y[i] > y[i+1] and y[i] > 0.25*np.max(y)]
    f1r, Q1, L1 = reader
    if len(ip) >= 2:
        iA, iB = ip[0], ip[-1]
        sep = f[iB] - f[iA]
        fc = 0.5*(f[iA] + f[iB])
        k0 = max(sep/fc, 1e-3)
        M0 = k0*np.sqrt(L1*L2)
        halfA = y[iA]/np.sqrt(2)
        li, ri = iA, iA
        while li > 0 and y[li] > halfA: li -= 1
        while ri < len(f)-1 and y[ri] > halfA: ri += 1
        W = f[ri] - f[li]
        W1 = f1r/Q1
        gam2 = max(2*W - W1, 0.2*W)          # 2W - W1 seed (biased but adequate as init)
        R2_0 = 2*np.pi*L2*gam2
    else:                                     # unresolved: modest coupling seed
        M0 = 0.05*np.sqrt(L1*L2)
        R2_0 = 2*np.pi*L2*(f2n/8.0)
    g0 = np.max(y)/max(np.max(pair_Y(f, R2_0, M0, 0.0, 1.0, 0.0, reader, L2, f2n)), 1e-12)
    return [R2_0, M0, 0.0, max(g0, 1e-6), float(np.min(Y))]

def fit_element(f, Y, reader: ReaderParams, L2, f2n, noise_rel=None,
                guard_threshold=8.0, p0=None):
    """Blank-pinned fit. Fitted: (R2, M, dC2, gain, offset). Residual guard per G1-R09.
    noise_rel: relative per-point amplitude noise (e.g. 1e-4). If None, estimated from
    second differences (adequate at >=1000 points; prefer the AT-5-measured value)."""
    rd = reader.tuple3()
    if p0 is None:
        p0 = _init_from_peaks(f, Y, rd, L2, f2n)
    def resid(p):
        return pair_Y(f, abs(p[0]), abs(p[1]), p[2], abs(p[3]), p[4], rd, L2, f2n) - Y
    sol = least_squares(resid, p0, xtol=1e-14, ftol=1e-14, max_nfev=6000,
                        x_scale=[max(p0[0],1e-3), max(p0[1],1e-9), 1e-3,
                                 max(p0[3],1e-6), max(abs(p0[4]),1e-6)])
    rms = float(np.sqrt(np.mean(sol.fun**2)))
    scale = float(np.sqrt(np.mean(np.asarray(Y)**2)))
    if noise_rel is None:
        d2 = np.diff(Y, 2)                    # absolute noise from second differences
        noise_abs = float(np.sqrt(np.mean(d2**2)/6.0)) if len(d2) else 0.0
    else:
        noise_abs = noise_rel*scale           # relative -> absolute on the sweep scale
    noise_est = noise_abs
    guard = rms/max(noise_abs, 1e-30)
    J = sol.jac
    try:
        cov = np.linalg.inv(J.T @ J)*(rms**2)
    except np.linalg.LinAlgError:
        cov = None
    return FitResult(abs(sol.x[0]), abs(sol.x[1]), sol.x[2], abs(sol.x[3]), sol.x[4],
                     rms, noise_est, guard, bool(guard > guard_threshold),
                     bool(sol.status > 0), sol.nfev, cov)
