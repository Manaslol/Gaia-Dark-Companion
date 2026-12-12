# Step 3: DR3 warm-up

**Goal (spec Step 3):** compute the companion mass M2 of the 21 El-Badry et al. (2024) neutron-star
candidates from their Gaia DR3 orbits alone, sampling with the catalogue correlations, and compare with
the paper. Run with `scripts/s03_dr3_warmup.py candidates | masses`. Full table:
[step3/m2_comparison.md](step3/m2_comparison.md) (machine-readable: `step3/m2_comparison.csv`).

## The acceptance test had to be adapted

The spec asks for agreement with "the paper's Gaia-only M2". **The paper does not tabulate Gaia-only
masses.** Tables 1 and 4 of arXiv:2405.00089v2 give the joint Gaia+RV fits; the Gaia-only results appear
only in Figures 7 and 8. We therefore compare our Gaia-only M2 with the paper's joint M2, which is a
stricter-looking but different test: the joint fits add RVs that move P, e, the parallax and a0.
**The project team approved this substitution on 2026-12-12** (decisions log).

## Method

1. `data/interim/elbadry2024.csv`: name, DR3 source_id, M⋆ (= M1) and the joint-fit P, e, ϖ, a0, i, M2 with
   their errors, transcribed from Table 4 (M⋆ there has one more digit than Table 1). All 21 source_ids were
   found in `gaiadr3.nss_two_body_orbit`, and their G magnitudes match Table 1 to 0.01 mag.
2. For each source, the mean and covariance of (ϖ, A, B, F, G, P) are built from the DR3 values, their errors
   and `corr_vec` (`io/nss.py`). 18 sources are `Orbital`, 3 are `AstroSpectroSB1`.
3. 20,000 draws per source; a0 from the inverse Thiele–Innes relations (spec 5.2); M1 ~ N(M⋆, σ) from the
   paper; M2 from f = (a0/ϖ)³/P² (spec 5.7) with a dark companion. No draw was unphysical (NaN fraction 0).

## corr_vec layout, confirmed on real rows

The DR3 data model (20.6.1) says `corr_vec` is a float[231] upper triangle in column-major order, ordered
by `bit_index`. On real rows:

- The archive serves exactly n(n−1)/2 values per row (66 for 12-parameter orbital solutions, 105 for
  AstroSpectroSB1), not 231.
- For `Orbital` with bit_index 8179 and `AstroSpectroSB1` with 65435, the all-NaN rows/columns of the
  decoded matrix are exactly the parameters whose bits are 0 (first parameter = most significant bit below
  the leading 1), and exactly those whose `*_error` columns are NULL. This fixes the order
  `…, g_thiele_innes, eccentricity, period, t_periastron` (eccentricity before period).
- The data model lists `OrbitalAlternative*`/`OrbitalTargetedSearch*` as "…, period, eccentricity, …" with
  the same bit_index as Orbital. All their parameters are fitted, so the NaN test cannot decide. The
  statistical check on the bulk sample (below) shows **they do store period before eccentricity**.
  None of the 21 candidates uses these types.

## Results

| check | result |
|---|---|
| Our mass function on the paper's joint point values vs the paper's joint M2 | all 21 within 0.0073 M☉ (≤ 0.18σ) |
| Parallax: DR3 vs joint, within 1σ / 2σ (combined errors) | 17/21 and 20/21, **identical to the paper's §5.2.1 counts** |
| Gaia-only M2 vs joint M2, \|z\| < 1 (combined σ) | **14/21** |
| Gaia-only M2 vs joint M2, \|z\| < 2 | **21/21** (largest \|z\| = 1.57) |
| Joint M2 inside our Gaia-only 68% interval | 12/21 |
| Mean z | +0.58: Gaia-only masses are higher in 16 of 21 |

The first two rows validate the pipeline independently of the comparison: the mass maths reproduces the
paper's own numbers, and the DR3 parallaxes and errors we read are the ones the paper used.

### The seven sources with |z| > 1

In each case one or two orbit parameters moved between the Gaia-only and the joint fit, in the direction
that lowers M2 (Δ in units of the DR3 error; a lower parallax or a larger a0 raises M2):

| source | z | Δϖ (DR3 − joint) | Δa0 (DR3 − joint) | cause |
|---|---|---|---|---|
| J1553-6846 | +1.57 | −2.2σ | +1.3σ | DR3 parallax low and a0 high |
| J1432-1021 (Gaia NS1) | +1.45 | −3.3σ | 0.0σ | DR3 parallax low (1.23 vs 1.37 mas) |
| J2244-2236 | +1.39 | −1.4σ | +0.5σ | parallax low; DR3 period 1.2σ short |
| J1048+6547 | +1.35 | −0.5σ | +1.9σ | a0 high |
| J0036-0932 | +1.19 | −0.3σ | +0.5σ | small shifts in both; period 2.6% uncertain in DR3 |
| J0742-4749 | +1.07 | −0.9σ | +1.2σ | a0 high, parallax low |
| J0230+5950 | +1.02 | −0.4σ | +0.8σ | a0 high |

The one-sided offset is expected from how the sample was built: candidates were selected from Gaia-only
masses (Shahaf et al. 2023, Andrews et al. 2022), so sources whose noise scattered M2 upward are
over-represented, and adding RVs pulls them back (regression to the mean). **Lesson for Steps 9–12:**
Gaia-only M2 posteriors of sources selected *because* their M2 is high are biased high; the ranking must
model this selection, not just take the posterior at face value.

### Correlations matter

The last-but-one column of the full table is σ(M2) from linear propagation *without* correlations (spec
5.10) divided by the sampled σ. It is 0.73–2.70 (median 1.01): for J0230+5950 and J0036-0932 the
correlations shrink σ(M2) by a factor 2.7 and 1.9. Sampling with `corr_vec` is necessary, not cosmetic.

## Bulk DR3 sample (G < 15)

`scripts/s03_dr3_warmup.py bulk`: all DR3 astrometric orbits with G < 15, joined with G and BP−RP and
including `corr_vec`, in 64 source_id ranges (`data/interim/step3/dr3_orbits_g15.parquet`, 99 MB,
gitignored). One range failed once (60 s limit) and succeeded on the resumed run.

| solution type | bit_index | rows |
|---|---|---|
| Orbital | 8191 / 8179 | 119,226 / 1,632 |
| AstroSpectroSB1 | 65535 / 65435 | 33,327 / 140 |
| OrbitalAlternative | 8191 | 489 |
| OrbitalAlternativeValidated | 8191 | 10 |
| OrbitalTargetedSearch | 8191 | 334 |
| OrbitalTargetedSearchValidated | 8191 | 186 |
| **total** | | **155,344 rows, 155,246 sources** |

98 sources have two solutions of different types (the data model warns about this). All 21 candidates are
in the sample; G ranges from 2.88 to 15.0. This table is the DR3 counterpart of the Step 6 parent sample.

### corr_vec order of the alternative solution types

`scripts/s03_dr3_warmup.py corr-order` (full table: `step3/corr_order_check.csv`). Eccentricity is nearly
degenerate with the position offset, because X = cos E − e puts a constant −e·(A, B) term into the
photocentre motion. So whichever matrix slot holds eccentricity correlates strongly with ra and dec.
Median |ρ| over all 8191 solutions, slots labelled with the Orbital order:

| slot | Orbital | OrbitalAlternative | …Validated | OrbitalTargetedSearch | …Validated |
|---|---|---|---|---|---|
| 9 ~ ra / dec | **0.70 / 0.71** | 0.19 / 0.17 | 0.24 / 0.22 | 0.37 / 0.41 | 0.27 / 0.26 |
| 10 ~ ra / dec | 0.24 / 0.24 | **0.69 / 0.74** | **0.70 / 0.75** | **0.67 / 0.71** | **0.69 / 0.66** |
| n | 119,226 | 489 | 10 | 334 | 186 |

Slot 9 is eccentricity for Orbital (fixed by the NaN test above); for all four alternative types the
eccentricity signature moves to slot 10. So these types store `…, period, eccentricity, t_periastron`, as
the data model's listing for them says, despite sharing bit_index 8191 with Orbital. `columns.yaml`
`dr3_corr_order` has been corrected. Without this check, every M2 computed for these 1,019 solutions would
have used the eccentricity–X correlations in place of the period ones.

**For Step 6:** repeat the same NaN-pattern and ra/dec-signature checks for every DR4 solution type before
trusting the DR4 `correlations` order.

## Archive behaviour found in this step

- Anonymous async jobs are aborted after **60 s of execution** ("Maximum execution time (60 s) reached"),
  and the archive returns an empty HTTP 500 on result retrieval. Synchronous jobs time out (408) or are
  rejected when the archive is busy (503, "maximum number of synchronous queued jobs (150)").
- A join of `nss_two_body_orbit` with `gaia_source` over the whole sky exceeds 60 s; splitting into
  source_id ranges (= sky regions) with the range applied to both tables runs in ~35 s per 1/32 of the sky.
- `run_query` now retries 503s and dropped connections (settings `archive.query_retries`, `retry_wait_s`).
- The archive announced maintenance on Monday 2026-12-14, 09:00–17:00 CET.
