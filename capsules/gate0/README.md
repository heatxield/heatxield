# MatIntel TechNote 1 — reproduction capsule

**DOI:** 10.5281/zenodo.22092566 (all versions) · **License:** MIT, see `LICENSE`; patent pending, no patent rights licensed, see `PATENTS.md` · **Author:** Luc Durand (ORCID 0009-0000-9066-3665), MatIntel, Lisboa

This capsule regenerates every computed figure of MatIntel Technical Note 1 ("Reading resistance
through a metal hull: the over-coupled regime, the Q=1 inversion, and a blank-pinned estimator",
doi:10.5281/zenodo.22863846) — the Section 5 numbers and the Section 6 acceptance-test
thresholds — from the exact two-resonator circuit model, with one command.

## Quickstart
    pip install -r requirements.txt
    python reproduce.py          # every Sec.5 number / Sec.6 threshold, ~2-4 min (add --fast to shorten)
    python validate_t2.py        # the full 400-case validation campaign, ~3-6 min
    python instrument.py         # end-to-end demo through the instrument abstraction

Expected verdicts: `REPRODUCTION VERDICT: ALL PASS (8/8)` and `CAMPAIGN VERDICT: ALL PASS`.

## Files
- `fitlib.py` — the estimator: `blank_characterize` (reader alone, at a blank position),
  `fit_element` (blank-pinned fit of the coupled pair; fitted parameters R2, M, dC2, gain, offset),
  residual guard (flag-and-refer, never silent acceptance).
- `instrument.py` — three-function instrument contract; `SimInstrument` (exact model + noise);
  `VisaVNA` SCPI skeleton.
- `validate_t2.py` — validation campaign: exactness, immunity, 400-case convergence,
  noise-floor law, guard, gain/offset nuisance, runtime.
- `reproduce.py` — the note's numbers, each printed against its claim with PASS/FAIL.
- `requirements.txt`, `CITATION.cff` — dependencies and citation metadata.
- `LICENSE`, `PATENTS.md` — MIT licence; patent-pending notice.

## What the constants are
The numerical constants (L2 = 0.684 uH, R2 = 8.07 ohm, k = 0.168, f = 14.22 MHz, Q1 = 20) are a
demonstrative design point, provided as runnable constants of this capsule — not as teachings of
the note (see the note, Section 3). The truth generator is the same exact model the estimator fits;
exactness and immunity results are on-model by construction, as the note states. The hardware
results of the pre-registered bench campaign (note, Section 6) are published as the Gate-1
preprint, doi:10.5281/zenodo.24531901, with its own capsule, doi:10.5281/zenodo.24533181.

## Break it
Readers are invited to break the estimator — the guard, the immunities, the noise law — and report
to luc@matintel.ai. Confirmed errors are fixed in a new version of this capsule, with credit.

## Versions
- 1.0.2 — this README brought up to date (licence line, DOIs, where the hardware results are);
  `requirements.txt` and `CITATION.cff` restored. Code unchanged.
- 1.0.1 — licence changed from Apache-2.0 to MIT, `PATENTS.md` added. Code unchanged.
- 1.0.0 — first release, Apache-2.0; remains available under the licence it was published with.
