"""pairmodel — the two-resonator reading of the paper, in dimensionless form.

Everything is expressed in the units the paper uses: frequency as x = f / f1 (f1 = the
reader's own resonance, from the blank sweep), admittance magnitude normalised so that
the reader-alone (blank) model has unit peak impedance, resistance as rho = R2/(w1 L2)
(= 1/Q2 at x = 1) and the island's tuning as nu = f2n/f1 with the relative capacitance
deviation dC2. Coupling is k = M/sqrt(L1 L2). No absolute frequency, impedance,
inductance or resistance enters or leaves this module.

Reader (as built): a parallel tank seen from the drive node —
    y(x) = gain * | j x + 1 / ( 1/Q1 + j x + x^2 k^2 / z2(x) ) | + offset
with the island loop
    z2(x) = rho + j x - j nu^2 / ( x (1 + dC2) ).
This is eq. (1) of the paper up to the normalisation; the fit holds (Q1, and the blank's
gain and offset as seeds) from the blank and adjusts (rho, k, dC2, gain, offset) on the
coupled sweep — the "blank-pinned" fit. Magnitude only; the phase is not used.
Kelvin-equivalent of a relative resistance change: dK = (rho/rho_ref - 1) / 3600e-6.
"""
import numpy as np
from scipy.optimize import least_squares

TCR = 3600e-6          # per kelvin: the fixed conversion coefficient of the public Gate-0 capsule

def reader_y(x, Q1, gain=1.0, offset=0.0):
    return gain*np.abs(1j*x + 1.0/(1.0/Q1 + 1j*x)) + offset

def pair_y(x, rho, k, dC2, gain, offset, Q1, nu):
    z2 = rho + 1j*x - 1j*nu*nu/(x*(1.0 + dC2))
    zcoil = 1.0/Q1 + 1j*x + (x*k)**2/z2
    return gain*np.abs(1j*x + 1.0/zcoil) + offset

def fit_pair(x, y, Q1, nu, p0=None, rho0=0.2, k0=0.35):
    """Blank-pinned least-squares fit of pair_y to the normalised sweep y(x).
    Returns (rho, k, dC2, gain, offset) and the r.m.s. residual relative to the
    r.m.s. signal (the paper's guards act on this residual; their thresholds are
    not part of the capsule)."""
    if p0 is None:
        p0 = [rho0, k0, 0.0, float(np.median(y)), 0.0]
    def resid(p):
        return pair_y(x, abs(p[0]), abs(p[1]), p[2], abs(p[3]), p[4], Q1, nu) - y
    sol = least_squares(resid, p0, xtol=1e-14, ftol=1e-14, max_nfev=6000,
                        x_scale=[0.1, 0.1, 1e-3, max(p0[3], 1e-6), 1e-3])
    rms = float(np.sqrt(np.mean(sol.fun**2)))
    scale = float(np.sqrt(np.mean(np.asarray(y)**2)))
    return (abs(sol.x[0]), abs(sol.x[1]), sol.x[2], abs(sol.x[3]), sol.x[4]), rms/scale

def kelvin_equivalent(rho, rho_ref):
    return (rho/rho_ref - 1.0)/TCR
