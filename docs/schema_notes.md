# Schema notes: Gaia DR4 (Step 1)

Checked on 2026-12-10 against the live archive and DR4 documentation release 1.0 (data model, Chapter 25,
generated 30 Nov 2026). Generated evidence (do not edit by hand):

- `docs/schema/schemas.csv`, `docs/schema/tables_gaiadr4.csv`: schemas and the 120 `gaiadr4` tables with row counts
- `docs/schema/columns_<table>.csv` and `docs/schema/columns.md`: name, datatype, unit, UCD, description
- `docs/schema/epoch_files.md`: structure of the raw DataLink files for the five test sources
- Raw files: `data/raw/step1/<source_id>_{EPOCH_ASTROMETRY,EPOCH_FLAGS_NSS}.zip` (not in git; rebuild with `scripts/s01_schema.py epoch`)

Data-model pages used (DR4 Chapter 25): 25.3.1 epoch_astrometry, 25.10.3 nss_epoch_flags, 25.10.4 nss_masses,
25.10.12 nss_two_body_orbit, all under https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/

## Test sources

| Label | source_id | Why | Notes |
|---|---|---|---|
| Gaia BH3 | 4318465066420528000 | Known dark companion | Same id as DR3. G = 11.25. In `bh_two_body_orbit`; its NSS epoch flags list `AstroSpectroSB1`. 77 transits. |
| Single star | 743785432546169088 | Clean 5-parameter reference | G = 11.40, RUWE 0.990, `astrometry_origin = all_source_astrometry`. 79 transits, no NSS flags (empty file). |
| Orbit 1 | 1006730820831295616 | High-significance orbit | Orbital, P = 495.7 d, e = 0.12, sig = 1260. 85 transits, 72 used by NSS. |
| Orbit 2 | 6776475124752241920 | High-significance orbit | Orbital, P = 883.0 d, e = 0.29, sig = 698. |
| Orbit 3 | 5393768368684712576 | High-significance orbit | Orbital, P = 654.1 d, e = 0.35, G = 10.1, sig = 665. 153 transits, 103 used by NSS. |

Selection rule for the orbits: `solution_type = 'Orbital'`, 10 < G < 13, 100 < P < 1000 d, gof < 3, top 25 by
`significance`, then three picked to spread e. All three are large photocentre orbits (a0 ≈ 6–10 mas), so they
are luminous binaries: good for reproduction tests, not dark-companion candidates.

## Answers to spec section 11 open questions

### Q1. epoch_astrometry layout and conventions

- **Rows:** one per field-of-view transit. Per-CCD fields are arrays of 10: **index 0 = SM, 1..9 = AF1..AF9**
  (data model 25.3.1; confirmed in the files: index 0 has `used_by_agis_al = False` for every transit). In
  "row 4" of the focal plane there is no AF9 and the tenth element is null.
- **Time:** `obs_time_tcb` (int64[10]) = ns since **J2010.0 TCB = JD 2455197.5**, measured *at Gaia*.
  `obs_time_bary_corr` (one per transit, ns, computed at the AF4 time) is `TCB(barycentric) − TCB(at Gaia)`, so
  `t_bary = obs_time_tcb + obs_time_bary_corr`. Magnitude ≤ ~370 s (≤ 0.0043 d), negligible for P ≥ 30 d but
  applied anyway. It is NaN for some transits; in all five test sources those transits have no AGIS-used CCD.
- **Observed span** (test sources): 2014-09-05 to 2019-12-13, inside the 66-month window.
- **Measurement:** `centroid_pos_al` (mas) is the AL local-plane coordinate w measured from the tangent point
  (`ra0`, `dec0`). **`ra0`/`dec0` are VOTable PARAMs**, one per file, not table columns.
- **Uncertainty:** `centroid_pos_error_al` (mas, per CCD). Its square is 2σ_IPD² plus the AGIS calibration excess
  noise² (data model 25.3.1), so it already includes a calibration floor. `ipd_error_al` is the raw IPD part.
- **Scan angle:** `scan_pos_angle` (deg, per CCD). The data model says sin θ and cos θ are the derivatives of w
  with respect to α* and δ: this is exactly the spec 5.3 model `w = Δα*·sinψ + Δδ·cosψ + …`. The reference
  direction and sense of rotation are not stated in words; the Step 4 single-star reproduction confirms the sign.
  ψ changes by < 0.003° within a transit, so transit mode can use the mean ψ.
- **Parallax factor:** `parallax_factor_al`, one per transit (at AF4 time), = ∂w/∂ϖ.
- **Flags:** `used_by_agis_al` (bool[10]); also `ccd_proc_flags`, `transit_proc_flags`, `multipeak`, `blended`.
- **Excess noise:** `agis_source_excess_noise` is one value per source (5.9 mas for orbit 1, 6.6 mas for BH3,
  0.063 mas for the single star). It absorbs orbital signal and is underestimated for bright stars: never use it
  as our error floor (spec section 10).
- **Known issue (data model):** a small number of `centroid_pos_al` values are grossly deviating, so outlier
  clipping is required (the spec's transit-mode 5σ MAD clip covers this; CCD mode needs it too).

### Q2. Astrometric orbit types, t_periastron

- `nss_two_body_orbit` column is **`solution_type`** (DR3: `nss_solution_type`). The DR3 query in project doc 9.2
  fails as written on DR4.
- DR4 counts by type (2026-12-10): Orbital 3,411,353; OrbitalPoorlyConstrained 540,552; AstroSpectroSB1 253,233;
  OrbitalAlternative 132,616; AstroSpectroSB2 1,156. There is no `OrbitalTargetedSearch*` in DR4.
- `t_periastron` is in days **relative to `gaia_source.ref_epoch` (J2017.5)**, in [−P/2, +P/2]. For e = 0 the
  ascending-node convention applies.
- New in DR4: `semi_major_axis`, `inclination`, `arg_periastron`, `pos_ascending_node` (Campbell elements given
  directly), `astrometric_jitter`, `bic`, `tuwe`, `tuwe_uncertainty_rescaled`, `gof` (DR3 `goodness_of_fit`).
  The SB1 Thiele–Innes C, H of DR3 are gone.
- Correlations: **`correlations`** (DR3 `corr_vec`), upper triangle, column-major, length n(n−1)/2, NaN where the
  parameter was not fitted. `bit_index` has an MSB that is always 1 plus one bit per model parameter
  (Orbital elliptical = 8191, circular = 8155, face-on = 8167). The per-type parameter order is in data model
  25.10.12.
- **The NSS fit used transit-averaged positions:** `al_ccd_used` is "CCD AL measurement used in transit average",
  and the orbit table has `tuwe` (transit unit-weight error). This supports `epoch.mode: transit` as our default.
- **The early-epoch cut is real:** every transit before 2014-11-29 is excluded from the NSS fit (orbit 1: 7 of 7;
  orbit 3: 16 of 16; BH3: 2 of 2).

### Q3. nss_masses

`m1` (with `m1_lower`/`m1_upper` = 16th/84th percentiles), `m2` (same), `fluxratio` (same). The origin of `m1` is
in `m1_ref`: empty (both masses come directly from the NSS solution), `FLAME`, `IsocLum*` (isochrone; extinction
and metallicity variants), `LowMass`, `WD`, `Multiple`, `MultipleLower`. For `ORBITAL_M1`, m1 is computed with
`fluxratio_lower`. `combination_method` lists the NSS solutions used. `flag` letters: M (mass warning: giant,
parallax error > 20%, FLAME flag), G (an input GoF > 5), S (poor SNR), P (photometry), A (an OrbitalAlternative
was used). Method details: DR4 documentation section 11.9.2 (to read in Step 9).

### Q4. spurious_signal

One row per source, about 2.0 billion rows. Astrometric part: a "K35" scan-angle model (3rd and 5th harmonics of
the scan angle) fitted to the AL time series (`astro_scanangle_ampl3/5/35`, `_over_error`, `_sig3/5/35`,
`_red_chi2`, `_f2`). A circular-orbit periodogram with and without the K35 terms (`astro_circ_freq`,
`astro_circ_freq_fap`, `astro_circ_scanangle_freq_offset`, `astro_circ_scanangle_freq_fap`). Photometric
counterparts: K024 model, GLS frequency, IPD and flux-excess correlations. This is Gaia's version of our planned
scan-angle-harmonic test (project doc 14.5 Step 10), so we use it as an input to P(real) and calibrate it.

### Q5. DataLink

- Retrieval types: `EPOCH_ASTROMETRY`, `EPOCH_FLAGS_NSS`, `EPOCH_PARAMETERS_RVS_SINGLE`; release string `Gaia DR4`.
- `data_structure` must be `DATAMODEL_STANDARD`: the server rejects `INDIVIDUAL` for DR4.
- astroquery 0.4.12 ignores `output_file` and writes `datalink_output_<UTC>.zip` in the current directory;
  `io/archive.py` moves it.
- Size: about 50–110 kB per source for EPOCH_ASTROMETRY and about 5 kB for NSS flags. So 1,000 sources ≈ 0.1 GB.
- Anonymous requests worked for single sources. Batch limits (50 anonymous / 5,000 logged in) are still not tested.
- Known issue `NSSMissingEpochFlags` (ESA known-issues page): some sources may lack NSS flags. Handle as
  "unknown → all True" (spec 6.3).

### Q6. gaiamock for DR4

Not checked yet (needed in Step 11).

## Other findings that affect later steps

- `gaia_source.ruwe` is NULL when `astrometry_origin` is an NSS table (all our orbits). For single-star RUWE
  cuts, require a non-null value.
- `gaia_source.astrometric_params` is a bitmask: 95 for a standard solution, 2079 for orbits, 2015 for
  accelerations. It is **not** "5 or 6".
- Tables not in the spec that we will want: `bh_two_body_orbit` (126 rows; BH3 is there),
  `nss_two_body_orbit_supp`, `nss_masses_supp`, `commanded_scan_law` (scan law, for simulations),
  `gaia_gap`, `gaia_source_environment`, `rvs_two_body_orbit`, `vari_compact_companion` (6,224 rows),
  `nss_orbital_alternative_validation_criteria_*`, `dr3_neighbourhood` (DR3→DR4 id matching for Step 3/6).
- `nss_epoch_flags` is DataLink-only, as the spec said.
- Archive behaviour on 2026-12-10: small sync queries work, but `NOT IN (subquery)` on gaia_source and some
  cone searches time out (HTTP 408/500). Use async jobs, indexed cones, and two-step joins.

## Still to confirm (by tests, not by reading)

| Item | Confirmed by |
|---|---|
| Sign and orientation of ψ and w | Step 4: 100 single stars reproduce the catalogue |
| Our Thiele–Innes convention matches Gaia's | Step 5: reproduce 50 DR4 orbits |
| `ref_epoch` = 2017.5 for every row | One query in Step 6 |
| `correlations` parameter order for each solution_type | DR3 done in Step 3 (columns.yaml `dr3_corr_order`, confirmed on real rows; see docs/step3_dr3_warmup.md). DR4: Step 6, same NaN-pattern test |
