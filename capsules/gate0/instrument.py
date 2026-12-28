"""instrument — Gate 1 abstraction layer (v1).

Three-function contract the pipeline calls; whichever instrument wins T1 slots in as a
driver file, not a rewrite:
    sweep(f_start, f_stop, n_points) -> (f[Hz], |Y| or complex)
    set_level(dbm or volts)
    idn() -> str

Implementations:
    SimInstrument  — wraps the exact circuit model + noise; makes the full pipeline
                     runnable today and doubles as the regression fixture.
    VisaVNA        — SCPI skeleton for a generic VNA (ZNB / E5061B class); not executable
                     here, structurally complete: fill the four marked commands per vendor.
"""
import numpy as np, math

class Instrument:
    def sweep(self, f_start, f_stop, n_points): raise NotImplementedError
    def set_level(self, level): raise NotImplementedError
    def idn(self): raise NotImplementedError

class SimInstrument(Instrument):
    """Simulated bench: reader + optional element(s), exact circuit model."""
    def __init__(self, L1, L2, f2n, R2, M, Q1, dC2=0.0, gain=1.0, offset=0.0,
                 noise_rel=1e-4, element_present=True, seed=0):
        self.p = dict(L1=L1, L2=L2, f2n=f2n, R2=R2, M=M, Q1=Q1, dC2=dC2,
                      gain=gain, offset=offset)
        self.noise_rel = noise_rel
        self.element_present = element_present
        self.rng = np.random.default_rng(seed)
        self.level = 0.0
    def set_level(self, level): self.level = level
    def idn(self): return "SimInstrument/exact circuit model v1"
    def sweep(self, f_start, f_stop, n_points):
        from fitlib import pair_Y, reader_Y
        f = np.linspace(f_start, f_stop, n_points)
        p = self.p
        if self.element_present:
            Y = pair_Y(f, p["R2"], p["M"], p["dC2"], p["gain"], p["offset"],
                       (p["f2n"], p["Q1"], p["L1"]), p["L2"], p["f2n"])
        else:
            Y = reader_Y(f, p["f2n"], p["Q1"], p["L1"], p["gain"], p["offset"])
        return f, Y*(1 + self.noise_rel*self.rng.standard_normal(n_points))

class VisaVNA(Instrument):
    """Generic SCPI VNA skeleton (pyvisa). Fill the four vendor lines at T1 selection."""
    def __init__(self, resource, iface_bw_hz=10e3):
        import pyvisa
        self.h = pyvisa.ResourceManager().open_resource(resource)
        self.h.timeout = 30000
        self.ifbw = iface_bw_hz
    def idn(self): return self.h.query("*IDN?").strip()
    def set_level(self, dbm): self.h.write(f"SOUR:POW {dbm}")           # [vendor line 1]
    def sweep(self, f_start, f_stop, n_points):
        self.h.write(f"SENS:FREQ:STAR {f_start};STOP {f_stop}")          # [vendor line 2]
        self.h.write(f"SENS:SWE:POIN {int(n_points)};BAND {self.ifbw}")  # [vendor line 3]
        self.h.write("INIT:IMM;*WAI")
        raw = self.h.query_ascii_values("CALC:DATA? SDATA")              # [vendor line 4]
        z = np.array(raw[0::2]) + 1j*np.array(raw[1::2])
        f = np.linspace(f_start, f_stop, int(n_points))
        return f, np.abs(z)

# ----------------------- self-contained demo (capsule) -----------------------
if __name__ == "__main__":
    import math
    from fitlib import blank_characterize, fit_element, TCR_PT
    L1, L2, f2n = 27.6e-6, 0.684e-6, 14.22e6      # demonstrative design point (see validate_t2)
    R2, Q1 = 8.07, 20.0
    M = 0.168*math.sqrt(L1*L2)
    span = (0.55*f2n, 1.55*f2n, 3001)
    blank_inst = SimInstrument(L1, L2, f2n, R2, M, Q1, element_present=False, seed=1)
    elem_inst  = SimInstrument(L1, L2, f2n, R2, M, Q1, element_present=True,  seed=2)
    print("instrument:", elem_inst.idn())
    fb, Yb = blank_inst.sweep(*span)
    reader = blank_characterize(fb, Yb, L1)
    fe, Ye = elem_inst.sweep(*span)
    fit = fit_element(fe, Ye, reader, L2, f2n, noise_rel=1e-4)
    errK = (fit.R2 - R2)/(R2*TCR_PT)
    print(f"demo: R2 = {fit.R2:.4f} ohm (err {errK*1000:+.1f} mK-equiv) | M rec/true = {fit.M/M:.4f} | "
          f"guard = {fit.guard_ratio:.2f} | flagged = {fit.flagged}")
