# Pre-registration excerpt — the seven criteria and the interpretation rules, as committed

This is an excerpt, not the documents. The full pre-registration documents (configuration
annex, per-test procedures, day records) are sealed under SHA-256 in the campaign ledger's
`param_sets` table, each row timestamped before the data it governs; they are available to
the editor in confidence. Constants that the paper withholds (absolute frequencies,
distances, impedances, the plane correction, the amended foreign-conductor flag, the value
of the gain gate) are redacted here as [withheld]. Nothing in this excerpt changes a
threshold; every threshold is the one of Technical Note 1 (public, doi:10.5281/zenodo.22863846).

## The seven acceptance criteria (Technical Note 1, committed before any hardware)

| Test | Criterion as committed |
|---|---|
| AT-1 blank pin | the blank sweep absorbs reader drift of up to 1 % (f1, Q1) between pin and read |
| AT-2 resistance from the whole curve | five emulated steps recovered within ±10 mK-equivalent of their DC value |
| AT-3 standoff | a standoff change moves M only: R2 within 10 mK-equivalent, M tracks the prediction |
| AT-4 detune | a tuning-capacitance change lands in δC2 within 2 %; R2 moves < 0.01 K-equivalent per 10⁻³ of δC2 |
| AT-5 noise | the read-to-read scatter of R2 is within 2.5× the noise law evaluated at the measured per-point noise and averaging |
| AT-6 neighbour | crosstalk from a neighbour offset by ≥ 1 linewidth is below the AT-5 noise floor |
| AT-7 foreign conductor | an intruding conductor is flagged by the residual guard |

Kelvin-equivalent throughout: ΔR2/(R2 · 3600 ppm/K), the fixed coefficient of the public Gate-0 capsule.

## Interpretation rules fixed before the first sweep (configuration annex, sealed 7195bd8b…)

1. **Estimator hierarchy.** The plain blank-pinned fit of the two-resonator model is the primary estimator; the enlarged model (one further resonator at the neighbour's band, coupling fitted) is the secondary; both are reported. A post-hoc switch is a protocol violation and is reported as such.
2. **Sign fingerprint gate (AT-6).** On the first AT-6 session the signs of the same-band and offset-band displacements are recorded and compared with the committed pattern. Agreement → proceed; disagreement → stop, no further AT-6 legs until diagnosed. The sign record is data either way.
3. **AT-5 as written, with a pre-declared attribution.** If AT-5 fails and the noise-colour characterisation (parked segment, ≥ 300 consecutive sweeps, per-point PSD) shows non-white noise, the failure is attributed to instrument noise colour and the white-equivalent result is reported alongside.
4. **Regime gate.** Every reading computes k²Q1Q2 from the fit; below 1.5 the reading is marked regime-marginal, kept, flagged, and excluded from the AT statistics with the exclusion reported.
5. **Assembly record.** The realised island Q2 is recorded at the first cold reading; Q2 < 3 raises an alert; an off-nominal Q2 retunes no threshold.
6. **Guard as observable.** The residual guard on neighbour-present legs is expected to grow with averaging because the neighbour's static loading is systematic; a borderline flag there is expected and benign; the static part cancels in the leg difference.
7. **Commitment.** The annex, the coupling measurement, the AT-6 prediction and the noise-colour record carry ledger timestamps earlier than the first AT sweep. Verification is one query: the `param_sets` rows predate `MIN(readings.ts)`.

## Leg rules added by later pre-registrations (each committed before its data)

- **Blocks and brackets.** Every neighbour or perturbation leg is an open–closed–open (cold–stepped–cold) sequence of fixed-length blocks; the displacement is the stepped block against the drift line through the bracketing cold blocks. The first read of every block is a settle read, excluded by rule. No idle gap inside a leg.
- **Flags.** A flagged reading is kept, never retried, and is the datum. An M-channel flag voids the block it occurs in; a residual flag on a mechanism leg does not void it.
- **Gain gate (AT-6 legs).** A leg-level spread of the fitted gain over the non-settle reads selects the estimator: below the gate [withheld] the plain fit is primary; above it a pre-registered covariate estimator (drift line plus the fitted gain) is the reported value and the plain fit is printed beside it. The gate was met on no leg.
- **Pinned-reader check (information only).** Paired blank sweeps with the neighbour's shorting block off/on; pairs taken while the operator was inside the sanity window (near the bench) are dropped by the rule as written; the result is information, not a criterion.
- **Restore.** A session closes only when a fresh blank and a clean block reproduce the opening reference within the committed tolerance; otherwise the day is its own reference and the fact is recorded.
- **Deviations** are recorded as errata, never corrected in the data; a hardware act performed before its governing document is itself an erratum.

## Sealed documents cited by the paper (SHA-256)

- Configuration annex v1 — 7195bd8bb513a12fa7319e4fc747ef6346a8f84f89e7ffc04a9113e470f49e5e
- AT-6 procedure v1.0 — bdf6e2273b1dd71a0719822f11b511ae50193a315a8d46aa91147936b4ee68c4
- AT-6 procedure v1.4 (gain gate) — cb518354257bfa711be5fa506c3bae57baf9cea3cf3ba487797bbe4dc0cd45dc
- AT-6 evaluation v1.5 (pinned-reader check) — 7eb656cd935d82aa49d938937a7f742e401623a776fbbfa0dca166a3ff99c7cf
- Supplementary evening session record v1.1 (AT-4 contact control, one-port, wide-band) — 7ed77e701810537066460960e9cc4a3ee96ae1f352d00e446c4b327be00598a8
- RF-reference record v1.4 — bfe3ee99e43de7129061735ef00d07edc7218ce6529889478c2a9b3b870b5b28
- Gate-1 ledger (as built) — 4b125fc06643dd343aad03f63eddb89ea8ef531e0002d7c873c9f731004e6a32
- Ledger at the close of the reported measurements — 7385d4c63c8713b8f0745eb920026e27aaa1dbbe25b2de9f48c137a77ad06d4d
