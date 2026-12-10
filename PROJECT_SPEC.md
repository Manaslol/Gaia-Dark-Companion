# PROJECT_SPEC.md: Dark companions in Gaia DR4 astrometric binaries

Authors: Manas Lokhande, Souhardya Talukdar (IIT (ISM) Dhanbad)
Spec version: 1.0, 10 December 2026
Companion document (science context, full derivations): "Dark Companions in Gaia DR4: Project Document" (Claude Docs). This file is the code-level version of its Section 14.

---

## 0. Read this first (instructions for the coding assistant)

You are helping two undergraduate physics students build a research pipeline. They must understand and defend every line in a paper, so:

1. **Work one milestone (Step) at a time** (Section 8). Do not start Step N+1 until Step N's acceptance test passes and the humans have confirmed it.
2. **Never guess an archive column name, unit, time zero point or sign convention.** Anything marked `VERIFY` in this file is unconfirmed. Archive column names may only appear in `config/columns.yaml` and in `src/darkcomp/io/`. If a needed name is not in `columns.yaml`, stop and ask.
3. **Write tests before or with the code.** Every function in `orbit/` and `mass/` is pure (no I/O) and has unit tests. Use the reference values in Section 9.
4. **Explain as you go.** For each module, add a module docstring that names the equation (by number in this file) it implements.
5. **No silent decisions.** When you choose a threshold, algorithm or default, put it in `config/settings.yaml` with a comment, and propose a one-line entry for `docs/decisions_log.md`.
6. **Do not download large data without asking.** Anything over ~1,000 sources of epoch data or ~1 GB needs explicit human approval.
7. **Prefer simple, vectorised numpy/scipy code** over clever abstractions. No deep class hierarchies. Dataclasses and plain functions.
8. **Ask before adding a dependency** not listed in Section 6.1.

---

## 1. The project in one paragraph

Gaia measures a star's position many times. If an unseen companion orbits the star, the star wobbles. From the wobble's size (a0, in mas), the parallax (ϖ, mas) and the period (P), we get the **mass function** f = (a0/ϖ)³/P² (P in years, f in M☉). Given the visible star's mass M1, we solve f = M2³/(M1+M2)² for the companion mass M2. If M2 > ~1.25 M☉ and the companion emits no light, it is a stellar remnant: a massive white dwarf (WD, ≤ ~1.4 M☉), a neutron star (NS) or a black hole. We search Gaia DR4's orbit catalogue for such systems and decide, for each, the probability that (a) the orbit is real and not an instrumental artefact, (b) the companion is truly dark, and (c) it is an NS rather than a WD. **The new ingredient in DR4 is epoch astrometry** (the individual measurements), which lets us re-fit and vet each orbit ourselves. Deliverables: open pipeline, calibrated false-positive and completeness maps, ranked candidate table, paper.

---

## 2. Minimum science background for writing the code

- **Along-scan (AL) measurement.** Gaia measures, for each CCD crossing, one coordinate `w`: the star's position projected on the scan direction, which has position angle ψ on the sky. One measurement constrains only one component of the 2-D position. Many scan angles over 66 months constrain everything.
- **Five-parameter (single-star) model:** position offsets (Δα*, Δδ), parallax ϖ, proper motion (μα*, μδ).
- **Orbit model:** adds period P, eccentricity e, time of periastron Tp, and the four **Thiele–Innes constants** A, B, F, G (mas) that describe the photocentre ellipse. A, B, F, G enter the model **linearly**; P, e, Tp **non-linearly**. This is why we use variable projection (Section 5.6).
- **Photocentre:** Gaia sees the light-weighted centre of an unresolved pair. If the companion is dark, the photocentre is the visible star. If it is luminous, the wobble shrinks, so the "dark companion" M2 is a lower limit.
- **Spurious orbits:** marginally resolved wide pairs (separations of tens to hundreds of mas) produce position shifts that depend on scan angle, not time. The fit can mistake these for orbits. This was the main contaminant in DR3 (~25% of good-flag dark-companion candidates; VERIFY from El-Badry et al. 2024).
- **Selection effects:** sensitivity drops sharply at high eccentricity and for periods near 1 year or longer than the 66-month baseline.

---

## 3. Data: what is confirmed and what is not

### 3.1 Confirmed (ESA DR4 content page, https://www.cosmos.esa.int/web/gaia/dr4)

- Observations: 25 Jul 2014 – 20 Jan 2020 (66 months). Reference epoch **J2017.5** (TCB). ICRS.
- Tables we need (row counts from ESA):

| Table | Access | Rows | Use |
|---|---|---|---|
| `gaia_source` | TAP | 2,000,033,276 | photometry, consolidated astrometry, RUWE |
| `all_source_astrometry` | TAP | 2,793,009,568 | core-pipeline astrometry for all sources |
| `spurious_signal` | TAP | 1,984,198,752 | statistics/models for scan-angle related spurious signals |
| `nss_two_body_orbit` | TAP | 5,901,111 | orbit solutions (all types) |
| `nss_masses` | TAP | 4,323,300 | Gaia's masses from NSS orbit solutions |
| `nss_acceleration_astro` | TAP | 3,365,947 | acceleration solutions (not used at first) |
| `nss_multiplicity` | TAP | 229,083,823 | resolved pairs involving a source |
| `nss_resolved_pair` | TAP | 22,829,105 | bound resolved pairs |
| `optical_pair` | TAP | 10,487,303 | chance alignments |
| `epoch_astrometry` | DataLink | 129.6 billion records | individual AL measurements |
| `nss_epoch_flags` | DataLink | 2.68 billion | which observations NSS processing used |
| `rvs_epoch_parameters_single` | DataLink | 6.9 billion | per-transit radial velocities |
| `epoch_photometry` | DataLink | — | light curves (variability check) |
| `gaia_gap` | — | — | time intervals excluded from processing |

- The DR4 overview (arXiv:2612.02792, §4.5) reports that re-fitting epoch astrometry after discarding measurements with `used_by_agis_al = false` reproduces the catalogue astrometric parameters within numerical uncertainty, **but** the stored excess noise `epoch_astrometry.agis_source_excess_noise` is underestimated, especially for bright stars. → Do not use it as the error-inflation term without calibration.

### 3.2 Reported by community code built on the pre-release (VERIFY on real DR4 files in Step 1)

- `epoch_astrometry`: **one row per field-of-view transit**; per-CCD quantities stored as **arrays** (likely length 10: sky mapper SM + AF1…AF9, VERIFY which index is which and whether SM is included).
- `obs_time_tcb`: barycentric TCB in **nanoseconds from 2010-01-01** (JD 2455197.5). A column `obs_time_bary_corr` exists; one reader uses `obs_time_tcb + obs_time_bary_corr`. VERIFY.
- `centroid_pos_al`: the AL measurement w. `calculated_pos_ac`: AC value from the fitted source model (not a measurement).
- `parallax_factor_al`: AL parallax factor.
- `used_by_agis_al`: per-CCD boolean; standard practice keeps only `true`.
- `ra0`, `dec0`: reference (tangent) point from which w is measured.
- **Not yet known:** names of the scan-angle column and of the AL uncertainty column. VERIFY.
- Schema prefix is expected to be `gaiadr4`. VERIFY.
- DataLink limits: ~50 sources per request anonymous, ~5,000 logged in. VERIFY.

### 3.3 DR3 columns we know (for the Step 3 warm-up; DR4 names likely similar, VERIFY)

`gaiadr3.nss_two_body_orbit`: `source_id, nss_solution_type, ra, dec, parallax, parallax_error, pmra, pmdec, a_thiele_innes, b_…, f_…, g_thiele_innes` (+ `_error`), `period, period_error, eccentricity, eccentricity_error, t_periastron, t_periastron_error, center_of_mass_velocity, significance, goodness_of_fit, obj_func, flags, bit_index, corr_vec`.
- Units: A, B, F, G in mas; period in days; `t_periastron` in days **relative to the DR3 reference epoch J2016.0** (DR4 probably J2017.5, VERIFY).
- `corr_vec` stores the upper triangle of the correlation matrix, ordered by the parameters flagged in `bit_index`. Decoding it is needed for proper error propagation (see Gaia DR3 documentation, Chapter 7 / data model §20.6.1).
- Solution types with astrometric orbits: `Orbital`, `OrbitalAlternative*`, `OrbitalTargetedSearch*`, `AstroSpectroSB1`.

---

## 4. Conventions (enforce everywhere)

| Quantity | Internal unit | Notes |
|---|---|---|
| Sky angles (w, offsets, a0, A, B, F, G, ϖ) | mas | |
| Proper motion | mas / Julian yr | |
| Time t | Julian years since J2017.5 TCB | J2017.5 = JD 2457936.875 |
| Period P | Julian years internally; days at I/O | 1 yr = 365.25 d |
| Scan angle ψ | radians | definition from DR4 docs (Step 1) |
| Mass | M☉ | |
| Orbit size a, a1 | AU | a1 = a0/ϖ |
| Velocity | km/s | 1 AU/yr = 4.740470 km/s |

- Time conversion: `JD_TCB = 2455197.5 + t_ns / 86400e9` (+ barycentric correction if docs say so). Then `t = (JD_TCB - 2457936.875) / 365.25`.
- `source_id` is int64 everywhere. Never float.
- Random numbers: `np.random.default_rng(seed)` with seeds from `settings.yaml`.

---

## 5. Mathematics (implement exactly these)

### 5.1 Kepler's equation
```
M = 2π (t − Tp) / P                     (mean anomaly)
M = E − e sin E                          (solve for E; Newton, vectorised)
X = cos E − e
Y = sqrt(1 − e²) sin E
```
Newton: start E0 = M + e·sin(M) (or E0 = π for e > 0.8), iterate E ← E − (E − e sinE − M)/(1 − e cosE) until |ΔE| < 1e-12 (max 50 iterations). Wrap M into [0, 2π) first.

### 5.2 Thiele–Innes constants (Gaia convention, VERIFY against DR3 doc Ch. 7)
Photocentre displacement on the sky:
```
Δα*_orb = B·X + G·Y
Δδ_orb  = A·X + F·Y
```
From Campbell elements (a0, i, ω, Ω):
```
A = a0 ( cosω cosΩ − sinω sinΩ cos i)
B = a0 ( cosω sinΩ + sinω cosΩ cos i)
F = a0 (−sinω cosΩ − cosω sinΩ cos i)
G = a0 (−sinω sinΩ + cosω cosΩ cos i)
```
Inverse:
```
u = (A² + B² + F² + G²)/2
v = A·G − B·F
a0² = u + sqrt(u² − v²)
cos i = v / a0²
ω + Ω = atan2(B − F, A + G)
ω − Ω = atan2(−B − F, A − G)
```
Guard `u² − v²` against tiny negative values from round-off (clip at 0).

### 5.3 Along-scan observation model
For observation k with time t_k (yr), scan angle ψ_k, AL parallax factor f_k:
```
w_k = Δα*0·sinψ + Δδ0·cosψ + ϖ·f_k + μα*·t·sinψ + μδ·t·cosψ
      + (B·X + G·Y)·sinψ + (A·X + F·Y)·cosψ  + noise
```
(VERIFY sign/orientation of ψ: the Step 4 reproduction test confirms the five-parameter part; the Step 5 reproduction of catalogue orbits confirms the orbital part.)

Design matrix row (9 linear parameters, order fixed):
```
θ = [Δα*0, Δδ0, ϖ, μα*, μδ, A, B, F, G]
x_k = [sinψ, cosψ, f_k, t·sinψ, t·cosψ, X·cosψ, X·sinψ, Y·cosψ, Y·sinψ]
```
Single-star model = first 5 columns.

### 5.4 Weighted least squares
```
W = diag(1/σ_k²),  θ̂ = (XᵀWX)⁻¹ XᵀW w,  Cov(θ̂) = (XᵀWX)⁻¹
χ² = Σ ((w_k − x_k·θ̂)/σ_k)²
```
Use `np.linalg.lstsq` on the whitened system (rows divided by σ_k) rather than forming the inverse explicitly.

### 5.5 Error model
```
σ_k² = σ_k,catalogue² + s²
```
s is an excess-noise term. Default: set s from the scatter of single-star residuals at the same G magnitude (Step 4 output, a lookup table s(G)). Optional: fit s as a free parameter in the MCMC (likelihood must then include the log σ normalisation term).

### 5.6 Variable projection orbit search
χ²(P, e, Tp) = min over θ of χ² (Section 5.4). Algorithm:
1. Baseline T = t_max − t_min.
2. Frequency grid: ν from 1/P_max to 1/P_min, step Δν = 1/(oversample·T), oversample = 5 (settings). Defaults: P_min = 30 d, P_max = 2T.
3. For each ν: e ∈ {0, 0.1, …, 0.9, 0.95}; Tp phase ∈ 16 values over [0, P). Compute χ² by WLS.
4. Keep the best K = 5 distinct minima (distinct = periods differing by > 2Δν). Polish each with `scipy.optimize.least_squares` over (log P, √e cosω-free parametrisation not needed: use (P, e, Tp) with bounds), re-solving θ inside.
5. Sample the posterior of the best minimum with `emcee` over (log P, e, Tp_phase) [and s if free], marginalising θ analytically **or** sampling all 12 parameters (choose one, record in decisions log; analytic marginalisation needs the log-determinant term ½ log det(XᵀWX)).
6. Report: best fit, posterior samples (thinned, ≥ 2,000), χ² single, χ² orbit, ΔBIC = (χ²_single + 5 ln N) − (χ²_orbit + 12 ln N), residuals.

### 5.7 Mass function and companion mass
```
a1 [AU] = a0 [mas] / ϖ [mas]              (ϖ = the binary solution's own parallax)
f = a1³ / P²            (P in yr, f in M☉)
f = M2³ / (M1 + M2)²   → cubic: M2³ − f M2² − 2 f M1 M2 − f M1² = 0
```
Solve with `scipy.optimize.brentq` on g(M2) = M2³/(M1+M2)² − f over [1e-6, 1e3]; g is monotonic, unique root. Vectorise over samples with a loop or a vectorised Newton.

### 5.8 Luminous companion (flux ratio ε in G band)
```
a0 = (a/d) [ q/(1+q) − ε/(1+ε) ],   q = M2/M1,  a = ((M1+M2) P²)^(1/3),  a/d [mas] = a[AU]·ϖ
```
Main-sequence triage: for M2 on a grid in (0.08, M1], ε(M2) = 10^(−0.4 (M_G(M2) − M_G(M1))) with M_G(M) from a MIST isochrone (function passed in as a callable). If max over the grid of a0_pred < a0_observed − 3σ(a0), no MS companion can explain the orbit.

### 5.9 Radial-velocity prediction
```
K1 = 2π a1 sin i / (P sqrt(1 − e²))       (a1 AU, P yr → AU/yr; × 4.740470 → km/s)
v(t) = γ + K1 [cos(ν + ω) + e cos ω]
tan(ν/2) = sqrt((1+e)/(1−e)) tan(E/2)
```
Pitfalls: (a) the astrometric ω may differ by 180° from the spectroscopic convention (VERIFY in Gaia DR3 doc, AstroSpectroSB1 section); (b) astrometry cannot fix the sign of the velocity swing, so test both branches (ω, Ω) and (ω+π, Ω+π); (c) γ is unknown: fit it, so ≥ 2 RV epochs are needed for a test.

### 5.10 Error propagation (linear, for sanity checks only; production uses sampling)
```
(σ_f/f)² = (3σ_a0/a0)² + (3σ_ϖ/ϖ)² + (2σ_P/P)²
∂M2/∂f  = (M1+M2)³ / (M2² (3M1 + M2))
∂M2/∂M1 = 2 M2 / (3M1 + M2)
```

### 5.11 Ranking
```
P_NS = P(real) × P(dark | real) × P(NS | real, dark)
P(c | d) = π_c L_c / Σ π_c' L_c',   c ∈ {WD, NS, BH}
L_c ≈ (1/K) Σ_k p(M2^(k) | c)     (M2 samples drawn with flat prior on M2)
```
Also report L_NS / L_WD (prior-free). Class mass distributions p(M2|c) are config choices with literature sources recorded in `settings.yaml`.

---

## 6. Architecture

### 6.1 Environment
Python ≥ 3.11. Dependencies: `numpy scipy pandas pyarrow astropy astroquery matplotlib emcee pyyaml pytest`. Later steps: `dustmaps`, `numba` (optional), `gaiamock` (from its GitHub repository, VERIFY URL and licence). Pin versions in `pyproject.toml`.

### 6.2 Repository layout
```
gaia-dark-companions/
  PROJECT_SPEC.md
  pyproject.toml
  .github/workflows/tests.yml
  config/settings.yaml
  config/columns.yaml
  src/darkcomp/
    __init__.py
    constants.py        # J2017.5 JD, AU/yr->km/s, etc.
    units.py            # time conversions
    io/archive.py       # TAP queries, DataLink, login, batching
    io/epoch.py         # raw DataLink file -> EpochData
    io/cache.py         # per-source parquet cache, resumable
    orbit/kepler.py
    orbit/thiele_innes.py
    orbit/model.py      # design matrices, predicted w
    orbit/fit.py        # WLS, single-star fit, variable projection, MCMC
    mass/mass_function.py
    mass/stellar_mass.py
    vetting/spurious.py
    vetting/luminous.py
    vetting/rv.py
    vetting/uv.py
    sim/inject.py
    sim/false_positive.py
    sim/completeness.py
    rank/score.py
    report/tables.py
    report/plots.py
  scripts/s00_check_env.py … s14_release.py
  tests/
  notebooks/            # exploration only
  docs/schema_notes.md
  docs/decisions_log.md
  data/raw/ data/interim/ data/processed/   # gitignored
```

### 6.3 Data contracts

```python
@dataclass(frozen=True)
class EpochData:
    source_id: int
    t: np.ndarray          # Julian yr since J2017.5, shape (N,)
    w: np.ndarray          # mas, AL position relative to (ra0, dec0)
    sigma_w: np.ndarray    # mas, catalogue AL uncertainty
    psi: np.ndarray        # rad, scan angle
    plx_factor: np.ndarray # AL parallax factor
    transit_id: np.ndarray # int64
    ccd: np.ndarray        # int, -1 if transit-averaged
    used_by_agis: np.ndarray  # bool
    used_by_nss: np.ndarray   # bool, from nss_epoch_flags (all True if unknown)
    ra0: float             # deg
    dec0: float            # deg
    mode: str              # "ccd" or "transit"

@dataclass
class FitResult:
    source_id: int
    model: str             # "single" or "orbit"
    theta: np.ndarray      # linear params, order of Section 5.3
    cov: np.ndarray
    P: float | None        # yr
    e: float | None
    Tp: float | None       # yr since J2017.5
    chi2: float
    n_obs: int
    s_excess: float        # mas
    residuals: np.ndarray
    samples: np.ndarray | None  # (n_samples, n_params), column names in `sample_names`
    sample_names: list[str] | None
```

### 6.4 Key function signatures

```python
# orbit/kepler.py
def solve_kepler(M: np.ndarray, e: float) -> np.ndarray: ...
def kepler_xy(t: np.ndarray, P: float, e: float, Tp: float) -> tuple[np.ndarray, np.ndarray]: ...

# orbit/thiele_innes.py
def campbell_to_ti(a0, i, omega, Omega) -> tuple[float, float, float, float]: ...
def ti_to_campbell(A, B, F, G) -> dict: ...   # a0, inc (rad), omega, Omega (one branch)

# orbit/model.py
def design_matrix(ep: EpochData, P=None, e=None, Tp=None) -> np.ndarray: ...  # (N,5) or (N,9)
def predict_w(ep: EpochData, theta, P=None, e=None, Tp=None) -> np.ndarray: ...

# orbit/fit.py
def wls(X, w, sigma) -> tuple[np.ndarray, np.ndarray, float]: ...   # theta, cov, chi2
def fit_single(ep: EpochData, s_excess: float = 0.0) -> FitResult: ...
def fit_orbit(ep: EpochData, s_excess: float, cfg: dict, rng) -> FitResult: ...
def delta_bic(single: FitResult, orbit: FitResult) -> float: ...

# mass/mass_function.py
def mass_function(a0_mas, plx_mas, P_yr) -> np.ndarray: ...
def companion_mass(f, M1) -> np.ndarray: ...            # vectorised
def k1_kms(a0_mas, plx_mas, P_yr, e, inc_rad) -> np.ndarray: ...
def photocentre_a0(M1, M2, P_yr, plx_mas, eps) -> np.ndarray: ...
def m2_posterior(samples_a0, samples_plx, samples_P, samples_M1) -> np.ndarray: ...

# vetting/spurious.py  (return numbers, never pass/fail)
def scan_angle_harmonics(ep, residuals, orders=(3, 5, 7)) -> dict: ...
def half_baseline_consistency(ep, cfg, rng) -> dict: ...
def period_alias_flags(P_days) -> dict: ...      # near 365.25 d, near scanning periods

# vetting/luminous.py
def max_ms_photocentre(M1, P_yr, plx_mas, mag_of_mass: Callable) -> float: ...

# vetting/rv.py
def rv_consistency(samples, rv_t, rv, rv_err) -> dict: ...  # fits γ, both branches

# rank/score.py
def p_class(m2_samples, priors: dict, mass_pdfs: dict) -> dict: ...
```

### 6.5 Output tables (parquet, data/processed/)

| File | One row per | Key columns |
|---|---|---|
| `parent_sample.parquet` | source | source_id, catalogue orbit, nss_masses values, spurious_signal values, G, colours |
| `single_star_check.parquet` | source | our 5 params, catalogue 5 params, z-scores |
| `refits.parquet` | source × epoch_set | P, e, Tp, a0, ϖ, inc, quantiles, χ², ΔBIC, s |
| `m1.parquet` | source | M1 (gaia), M1 (sed), errors, method |
| `m2.parquet` | source | M2 quantiles, P(M2>1.25), P(M2>1.4) |
| `vetting.parquet` | source | every test statistic |
| `candidates.parquet` | source | P(real), P(dark), P(NS), L_NS/L_WD, tier |

---

## 7. Config templates

`config/settings.yaml`
```yaml
paths: {raw: data/raw, interim: data/interim, processed: data/processed}
seed: 20261210
archive:
  schema: gaiadr4            # VERIFY in Step 1
  datalink_batch: 500        # below the logged-in limit
time:
  jd_ref_tcb: 2457936.875    # J2017.5
  jd_zero_obs_time: 2455197.5  # 2010-01-01, VERIFY
epoch:
  mode: transit              # ccd | transit
  keep_used_by_agis_only: true
orbit_search:
  p_min_days: 30
  p_max_factor_baseline: 2.0
  oversample: 5
  e_grid: [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95]
  n_tp_phase: 16
  n_keep_minima: 5
mcmc: {n_walkers: 32, n_steps: 5000, burn: 1000, thin: 10}
sample_cuts:                  # first pass, revised from simulations
  g_max: 15.0
  p_min_days: 50
  p_max_days: 2000
  m2_min_msun: 1.0
classes:
  boundary_wd_ns: 1.4
  mass_pdfs: TODO            # literature choices, cite sources here
```

`config/columns.yaml` (filled in Step 1; DR3 example shown)
```yaml
dr3_nss_two_body_orbit:
  period: period
  eccentricity: eccentricity
  a_ti: a_thiele_innes
  b_ti: b_thiele_innes
  f_ti: f_thiele_innes
  g_ti: g_thiele_innes
  parallax: parallax
dr4_epoch_astrometry:
  time: obs_time_tcb          # VERIFY
  time_bary_corr: obs_time_bary_corr   # VERIFY
  w: centroid_pos_al          # VERIFY
  sigma_w: TODO
  psi: TODO
  plx_factor: parallax_factor_al  # VERIFY
  used_by_agis: used_by_agis_al   # VERIFY
  ra0: ra0
  dec0: dec0
```

---

## 8. Milestones (Steps) with acceptance tests

Same numbering as Section 14 of the project document.

**Step 0 – Set up.** Repo, `pyproject.toml`, CI running pytest, archive accounts, credentials outside the repo. *Accept:* CI green on an empty test.

**Step 1 – Read the schema.** Script `s01_schema.py`: list DR4 tables (record schema prefix); dump columns (name, unit, description) of `gaia_source, all_source_astrometry, nss_two_body_orbit, nss_masses, spurious_signal, optical_pair, nss_multiplicity, nss_resolved_pair` to `docs/schema_notes.md`; DataLink-download `EPOCH_ASTROMETRY` (VERIFY retrieval-type string for DR4) and NSS epoch flags for 5 sources: Gaia BH3 (DR3 source_id 4318465066420528000, VERIFY), one bright clean single star, three high-significance DR4 orbits. Save raw files untouched. Document array layout, time zero point, scan-angle definition, uncertainty column, reference point. Fill `columns.yaml`. *Accept:* no TODO left in `columns.yaml` for fields used by Steps 2–8.

**Step 2 – Core maths.** `orbit/kepler.py, orbit/thiele_innes.py, orbit/model.py, mass/mass_function.py`. *Accept:* all Section 9 reference tests pass; round-trip TI ↔ Campbell to 1e-10; Kepler residual |E − e sinE − M| < 1e-12 for e ∈ [0, 0.99].

**Step 3 – DR3 warm-up.** Query DR3 orbits (G < 15, astrometric types). Hand-enter the 21 El-Badry et al. (2024) candidates (source_id, M1) into `data/interim/elbadry2024.csv` from the paper's table. Compute M2 with error propagation by sampling (use `corr_vec`). *Accept:* agreement with the paper's Gaia-only M2 within 1σ, or each difference explained in the decisions log.

**Step 4 – Epoch reader + single-star fit.** `io/epoch.py` → `EpochData` in `ccd` and `transit` modes (transit mode: weighted mean of used CCDs per transit, with a 5σ MAD clip, weights 1/σ²; record recipe). `fit_single`. Pick 100 single stars (no NSS solution, RUWE < 1.2, spread in G 8–17 and sky). *Accept:* median |ours − catalogue|/σ_catalogue < 0.1 for all five parameters. Produce s(G) table from residual scatter. If it fails: check ψ convention, time zero point, reference point, parallax factor sign.

**Step 5 – Orbit fitter.** `fit_orbit` per Section 5.6. *Accept:* (a) injection: 200 synthetic orbits at SNR ≥ 20 recovered with |ΔP/P| < 1%, unbiased a0; (b) reproduction: 50 high-significance DR4 orbits, using `used_by_nss` epochs, agree with `nss_two_body_orbit` within 2σ in P, e, a0, ϖ for ≥ 90%.

**Step 6 – Parent sample.** One ADQL job joining `nss_two_body_orbit` (astrometric orbital types) with `nss_masses`, `spurious_signal`, `gaia_source`. Cuts from `settings.yaml`. Compute M2 in Python. *Accept:* counts after each cut logged; DR3 candidates with DR4 orbits recovered.

**Step 7 – Bulk epoch download.** Resumable, batched, cached per source, failure log. **Ask humans before starting if > 1,000 sources.** *Accept:* every source cached or in the failure log.

**Step 8 – Re-fit all.** Two epoch sets (`used_by_nss`, all `used_by_agis`). *Accept:* comparison table vs catalogue and `nss_masses`; disagreements listed.

**Step 9 – Visible-star mass.** First pass from `nss_masses` (VERIFY which column is M1) with inflated error; SED fit for shortlist later. *Accept:* agreement for shortlist or explained.

**Step 10 – Vetting tests.** Functions in `vetting/`. *Accept:* expected behaviour on positive control (DR3 21) and negative control (WD+MS sample, Shahaf et al.) and on injected spurious cases.

**Step 11 – Simulations.** `sim/inject.py` (inject into real single-star residuals), `sim/false_positive.py` (use gaiamock's resolved-pair model), `sim/completeness.py`. *Accept:* pulls ~ N(0,1); completeness agrees with gaiamock within statistical error.

**Step 12 – Ranking.** `rank/score.py`, tiers per project doc §11.2. *Accept:* reliability diagrams on simulated catalogues.

**Step 13 – Robustness.** Vary M1 ±5–10%, class mass pdfs, priors. *Accept:* report of tier stability.

**Step 14 – Release.** Tables, figures, tagged release (Zenodo DOI). *Accept:* fresh clone rebuilds all numbers.

---

## 9. Reference test values (computed independently; use in unit tests)

Thiele–Innes, a0 = 1.56 mas, i = 60°, ω = 30°, Ω = 110°:
```
A = -0.828549   B = 1.136137   F = -0.367986   G = -0.963995
inverse → a0 = 1.560000, i = 60.000000°
```
Mass function, a0 = 1.56 mas, ϖ = 2.00 mas, P = 1.00 yr:
```
a1 = 0.78 AU,  f = 0.474552 M☉
M1 = 0.8 → M2 = 1.2648;  M1 = 1.0 → M2 = 1.3971;  M1 = 1.2 → M2 = 1.5198
```
Kepler, e = 0.6:
```
M = [0.5, 2.0, 5.0] → E = [1.00720528, 2.40365715, 4.42466471]
```
RV scale: 2π × 0.78 AU / 1 yr = 23.2325 km/s (then × sin i / sqrt(1−e²)).

Additional tests to write:
- `design_matrix` with e = 0 and P → ∞ limits behaves sensibly (orbit columns → constant/linear, so fitter must not crash; flag degeneracy).
- WLS recovers exact θ on noiseless synthetic data to 1e-9.
- `companion_mass` is monotonic in f and M1; returns NaN for f ≤ 0.

---

## 10. Things not to do

- Do not use `gaia_source.parallax` for a0/ϖ when a binary solution exists; use the orbit solution's own parallax.
- Do not trust `agis_source_excess_noise` as the error floor for bright stars.
- Do not compare eccentricity distributions without completeness weighting.
- Do not call any candidate a "neutron star"; call them candidates with probabilities.
- Do not hard-code thresholds or column names in functions.
- Do not compute results only inside notebooks.
- Do not write a custom marginally-resolved-pair centroid model when gaiamock provides one.

---

## 11. Open questions (resolve and record answers in docs/schema_notes.md)

1. Exact `epoch_astrometry` columns, array layout, ψ definition, uncertainty column, time zero point, need for barycentric correction.
2. Which DR4 solution types are astrometric orbits; how `t_periastron` is referenced.
3. Which `nss_masses` column is M1, M2, and their method.
4. What `spurious_signal` contains and how it relates to NSS solutions.
5. DataLink retrieval-type strings and limits for DR4.
6. Whether a DR4 version of gaiamock exists.

---

## 12. Key references

- Gaia DR4 content and table list: https://www.cosmos.esa.int/web/gaia/dr4
- DR4 overview: arXiv:2612.02792 · DR4 astrometric solution and epoch data: arXiv:2612.03167 · DR4 content paper: arXiv:2612.06191 · DR4 astrometric binaries: arXiv:2612.04623
- El-Badry et al. 2024, NS candidates from DR3: arXiv:2405.00089 · Gaia NS1: arXiv:2402.06722
- gaiamock (generative model / selection function): arXiv:2411.00088 · analytic selection function: arXiv:2411.00654
- El-Badry review of Gaia binaries: arXiv:2403.12146
- Gaia DR3 documentation Chapter 7 (NSS) and data model §20.6.1 (nss_two_body_orbit)
- Example of DR4 epoch fitting in practice: arXiv:2612.04724 (LB-1), arXiv:2611.41873 (Gaia-4)
