# HeatXield

Wireless non-destructive evaluation of reusable heat-shield tiles: reading the resistance of
a passive, chipless island beneath a tile with an inductively coupled reader operated in the
over-coupled regime.

This repository mirrors what has been published. The versions of record are the Zenodo
deposits; each folder gives its DOI.

L. Durand, MatIntel, Lisboa — luc@matintel.ai — ORCID 0009-0000-9066-3665

## Contents

| Path | What it is | Version of record |
|---|---|---|
| `papers/MatIntel_TechNote1_rev3.pdf` | Technical Note 1: the method on a numerical model, and seven acceptance tests committed before any hardware existed (Gate 0) | doi:10.5281/zenodo.22863846 |
| `papers/Durand_2026_Gate1_preprint_v0.20.pdf` | Gate 1 preprint: the seven tests on a hardware bench | doi:10.5281/zenodo.24531901 |
| `capsules/gate0/` | Gate 0 capsule, v1.0.2: the fit library, the circuit simulator and the validation suite behind the Note's numbers | doi:10.5281/zenodo.25698063 (all versions: doi:10.5281/zenodo.22092566) |
| `capsules/gate1/` | Gate 1 capsule: the data behind the preprint's figures, the estimator in dimensionless form, one script per figure | doi:10.5281/zenodo.24533181 |

## Reproduce the Gate 0 numbers

    cd capsules/gate0
    pip install -r requirements.txt   # numpy, scipy
    python3 reproduce.py              # every Section 5 number and Section 6 threshold of the Note
    python3 validate_t2.py            # the 400-case validation campaign

Expected verdicts: `REPRODUCTION VERDICT: ALL PASS (8/8)` and `CAMPAIGN VERDICT: ALL PASS`.
The constants in these scripts are a demonstrative design point, as the capsule's README says.

## Reproduce the Gate 1 figures

    cd capsules/gate1
    python3 scripts/run_all.py        # needs numpy, scipy, matplotlib

The scripts print the numbers the preprint reports for its figures (the two maxima, the
signature ratios, the AT-4 terms, the Allan deviations), together with the refit of the
Fig. 3 sweep described in the capsule's README, which the preprint does not report.
`HASHES.txt` lists the SHA-256 of every
file in the capsule; a rerun regenerates the figures and outputs byte for byte.

## What is not here, and why

The preprint states what it withholds (its section 1.3): the as-built island, the reader
coil, the bench's absolute frequencies and distances, the correction used with the steel
plane, and the amended foreign-conductor flag. They are the subject of filed patent
applications. This repository follows the same line. The raw ledger is
sealed under the hashes given in the preprint, the pre-registration documents under those
listed in `capsules/gate1/prereg/criteria_and_rules_excerpt.md`.

## Licence

Code: MIT (`LICENSE`). Text, data and figures: CC BY 4.0. Each capsule carries its own
licence file (`capsules/gate0/LICENSE`, `capsules/gate1/LICENSE.md`) and patent notice.

Patent pending: see `PATENTS.md`. The licences are copyright licences only and grant no
rights under any patent or patent application.

## Contact

Questions, reproductions and errors found: open an issue, or write to luc@matintel.ai.
