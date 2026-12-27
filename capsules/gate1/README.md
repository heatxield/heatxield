# Gate-1 capsule — "Wireless readout of a passive island at heat-shield-tile standoff: a hardware test of the over-coupled reading"

L. Durand, MatIntel, Lisboa — preprint v0.20 (25 November 2026). Companion to the Gate-0
capsule for Technical Note 1 (doi:10.5281/zenodo.22092567), which holds the model, the
simulator and the seven criteria. This capsule holds what the Gate-1 paper's figures are
drawn from, in the paper's own units, and the estimator in the dimensionless form in which
those units are natural.

## What is here

| path | content |
|---|---|
| `model/pairmodel.py` | the two-resonator reading (eq. 1 of the paper) in dimensionless form: x = f/f1, admittance normalised to unit blank peak impedance, ρ = R2/(ω1 L2), k = M/√(L1 L2), ν = f2n/f1, δC2; the blank-pinned least-squares fit; the kelvin-equivalent conversion |
| `data/split_reading.csv` | Fig. 3: one coupled sweep (701 points) and the reader-alone model, normalised |
| `data/split_params.json` | Fig. 3: the dimensionless parameters of record and the refit |
| `data/sens_params.json` | Fig. 2: the fitted point at which the signatures are evaluated |
| `data/at2_ladders.csv` | Fig. 4 / Table 2: the three ladders, DC step and recovered step, kelvin-equivalent |
| `data/at3_standoff.csv` | Fig. 5: M/Mn, prediction and cold-R2 offset against standoff/nominal |
| `data/at4_window.csv` | Fig. 6: δC2 and R2 (kelvin-equivalent) read by read through the perturbation window |
| `data/at5_series.csv` | Fig. 7: the unattended 30-read series and the 16 baseline reads, R2 about the series mean, kelvin-equivalent |
| `scripts/` | one script per figure, reading only `data/`; `refit_split.py` refits Fig. 3's sweep; `run_all.py` runs everything |
| `figures/` | the regenerated figures (compare with the paper's) |
| `outputs/` | `refit_split.txt`, `allan.txt`, `run_log.txt` as produced here |
| `prereg/criteria_and_rules_excerpt.md` | the seven criteria and the interpretation rules as committed, withheld constants redacted, with the SHA-256 of the sealed documents |
| `HASHES.txt` | SHA-256 of every file in the capsule |
| `LICENSE.md`, `PATENTS.md` | CC BY 4.0 data / MIT code; patent-pending notice: no patent rights are licensed |

Run: `python3 scripts/run_all.py` (numpy, scipy, matplotlib). Every number printed is the
paper's: the two maxima at 0.90 f1 and 1.29 f1, the signature ratios 3.5 and 4.8, the AT-4
terms +3.45×10⁻⁴ and −0.23 K-eq, the Allan deviations 28 → 88 mK-eq.

## What is not here, and why

The paper states what it withholds (§1.3): the as-built island, the reader coil, the bench's
absolute frequencies and distances, the correction used with the steel plane, the amended
foreign-conductor flag. This capsule follows the same line: no absolute frequency, impedance,
inductance, resistance or length is written in any file, and the fit is written so that none is
needed. One inference is open, and it is the same one the paper's Table 1 already allows: ρ is
R2/(ω1 L2), so with the public L2 of the Gate-0 capsule and its demonstrative R2 the reader's
resonance follows to a few per cent — exactly as it follows from Q2 and f2/f1 in Table 1. ρ is a
property of the normalised sweep (its shape fixes it) and cannot be withheld without withholding
the sweep; the capsule states this rather than claim otherwise. The raw ledger (every sweep in instrument units, with the pre-registration documents)
is sealed under the hashes listed in the paper and in `prereg/`, and is available to the
editor in confidence. The AT-6 leg data (Table 3) and the RF-reference sweeps are reported in
the paper from the sealed records and are not reproduced here.

## Reproduction notes

**The fit.** `pairmodel.fit_pair` is the paper's estimator — unweighted least squares on the
magnitude of the admittance, 701 points, the reader's Q1 and the island's nominal tuning
held from the blank, five parameters free — written in dimensionless variables. Its model
agrees with the implementation of record to 4×10⁻¹⁵ (relative) at the parameters of record.

**A finding made while building this capsule.** Started from any seed, the dimensionless fit
converges to a point whose r.m.s. residual is lower, by 2×10⁻⁴ relative, than at the
parameters of record, with ρ higher by 1.7×10⁻³ on the Fig. 3 reading (0.48 K-equivalent),
k by 7×10⁻⁴ and δC2 by 2.7×10⁻⁴. The implementation of record (physical units, scaled
Levenberg–Marquardt) stops short of the least-squares minimum along the flat direction of the
fixture misfit. The shortfall is a constant factor within a data set: 5.42×10⁻⁴ ± 2×10⁻⁶ in ρ
over the 30 unattended reads of Fig. 7, 4.8×10⁻⁴ ± 1×10⁻⁵ over the 60 reads of ladder 3. Every
quantity the paper reports is a difference, a ratio or a scatter within a data set; refitting
the Fig. 6 window and the Fig. 7 series at the minimum changes the AT-4 terms by less than
0.001 K-eq and the Allan deviations by 0.1 mK-eq (outputs/). The absolute ρ, which the paper
does not report, is where the two implementations differ. `refit_split.py` prints both.

**Normalisation.** The admittance is scaled so that the reader-alone model has unit peak
impedance; the gain and offset of the fit are then dimensionless and the blank's own gain and
offset are the seeds, as in the implementation of record. δC2 is referred to the fixed
nominal tuning of the fit (ν), so only its changes carry meaning, as the paper says.

## Provenance

- Paper: `Durand_2026_Gate1_preprint_v0.20.pdf` — SHA-256 in the Zenodo record.
- Ledger at the close of the reported measurements: 7385d4c63c8713b8f0745eb920026e27aaa1dbbe25b2de9f48c137a77ad06d4d; Gate-1 ledger as built: 4b125fc06643dd343aad03f63eddb89ea8ef531e0002d7c873c9f731004e6a32.
- The data files were exported from that ledger by the author's tooling; the export is not part of the capsule because it holds the physical constants. Each exported value is traceable by the reading identifiers held in the sealed records.

## Licence and interests

Data and figures CC BY 4.0; code MIT (`LICENSE.md`). The author is the applicant of the
patent applications cited as [24] in the paper; the licence grants no rights under them.
Contact: luc@matintel.ai — ORCID 0009-0000-9066-3665.
