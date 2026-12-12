# Decisions log

One line per decision, surprise, bug or change of plan, with the date (project document section 14.6).
Format: `YYYY-MM-DD | Step N | decision | reason / source`

2026-12-10 | Step 0 | Repository created with the spec section 6.2 layout; Python 3.11, virtualenv in `.venv/` (gitignored). | Spec 6.1.
2026-12-10 | Step 0 | CI runs `pytest -m "not network"`; tests that need the Gaia archive are marked `network` and run only locally. | CI must not depend on archive uptime or credentials.
2026-12-10 | Step 0 | Archive credentials read from env vars `GAIA_USER`/`GAIA_PASSWORD` or from `~/.gaia/credentials`, never from the repo. | Spec Step 0.
2026-12-10 | Step 1 | Tables documented = union of spec Step 1 and project doc 14.5 (adds `nss_epoch_flags` and `nss_resolved_pair`). | The two lists differed.
2026-12-10 | Step 1 | Schema prefix `gaiadr4` confirmed. `nss_two_body_orbit` uses `solution_type` and `correlations` (DR3: `nss_solution_type`, `corr_vec`); the project-doc 9.2 query must be adapted. | TAP_SCHEMA.
2026-12-10 | Step 1 | Test orbits chosen by rule: Orbital, 10<G<13, 100<P<1000 d, gof<3, top 25 by significance, spread in e → 1006730820831295616, 6776475124752241920, 5393768368684712576. Single star 743785432546169088 (G 11.40, RUWE 0.990) from an async cone at (150, 30), r = 0.5 deg. Humans may swap them. | Spec Step 1.
2026-12-10 | Step 1 | Time: t_bary = obs_time_tcb + obs_time_bary_corr (ns since J2010.0 TCB = JD 2455197.5). Correction applied, although it is ≤ 0.0043 d. | DR4 data model 25.3.1.
2026-12-10 | Step 1 | sigma_w = centroid_pos_error_al (already includes the AGIS calibration excess); the s(G) excess term from Step 4 is added on top. | DR4 data model 25.3.1.
2026-12-10 | Step 1 | Default epoch mode stays `transit`: the DR4 NSS fit itself used transit-averaged AL positions (al_ccd_used, tuwe). | nss_epoch_flags data model 25.10.3.
2026-12-10 | Step 1 | DataLink: data_structure DATAMODEL_STANDARD (INDIVIDUAL rejected); astroquery 0.4.12 ignores output_file, so archive.py moves the written zip. | Server error message; astroquery source.
2026-12-10 | Step 0 | Added `src/darkcomp/config.py` (load_settings/load_columns), not in the spec layout. | Every script needs it; a few plain functions.
2026-12-12 | Step 0 | CI workflow was invalid YAML (unquoted `: ` in a step name), so run 48963529771 had no jobs. Quoted the name; `test_ci_workflow_is_valid_yaml` guards it. | GitHub Actions run, local yaml.safe_load.
2026-12-12 | Step 2 | `EpochData` lives in `src/darkcomp/datatypes.py` (not in the spec layout) so orbit/ and mass/ do not import io/. `FitResult` is added there in Step 4 when first used. | Keep the maths layer independent of the archive layer.
2026-12-12 | Step 2 | Numerical constants fixed by the spec are module constants, not settings: Kepler tol 1e-12, 50 iterations, E0 = pi for e > 0.8 (5.1); M2 bracket [1e-6, 1e3] Msun (5.7). | Algorithm constants, not science thresholds.
2026-12-12 | Step 2 | `ti_to_campbell` returns the branch Omega in [0, pi), omega in [0, 2 pi); (omega + pi, Omega + pi) is the equivalent astrometric branch. At i = 0 / 180 deg only omega ± Omega is defined. | Spec 5.2, 5.9(b).
2026-12-12 | Step 2 | `wls` builds the covariance from the SVD with no singular-value cutoff, so a degenerate direction gives infinite variance instead of a misleading pseudo-inverse. `model.condition_number` reports the whitened condition number; the threshold for flagging it will go in settings.yaml in Step 5, where it is first used. | Spec 9: "flag degeneracy", "must not crash".
2026-12-12 | Step 2 | `companion_mass` returns NaN for f <= 0, M1 <= 0, non-finite input, or a root outside the bracket (f above about 1e3 Msun). | Spec 9, 5.7.
2026-12-12 | Step 2 | Added the 5.10 linear-propagation helpers (`mass_function_rel_error`, `m2_partials`) now; Step 3 uses them as a cross-check on the sampled M2 errors. | Spec 5.10.
2026-12-12 | Step 2 | Tests share a synthetic Gaia-like scan (`tests/conftest.py::make_epochs`); pytest `pythonpath = ["."]` so tests import it as `tests.conftest`. | Test helper only.
2026-12-12 | Step 3 | El-Badry et al. 2024 inputs transcribed from arXiv:2405.00089v2 Table 4 (joint fits; M⋆ has one more digit than Table 1) into data/interim/elbadry2024.csv, which is versioned via a .gitignore exception. All 21 ids verified in gaiadr3. | Spec Step 3.
2026-12-12 | Step 3 | The paper does not tabulate Gaia-only M2 (only Figs 7-8). Acceptance test compares our Gaia-only M2 with the paper's joint M2 instead: 14/21 within 1σ, 21/21 within 2σ; each >1σ case traced to a parallax/a0 shift in docs/step3_dr3_warmup.md. Approved by the project team in chat, 2026-12-12. | Paper tables.
2026-12-12 | Step 3 | corr_vec decoded as upper triangle, column-major, served at length n(n−1)/2 (not 231); order per type in columns.yaml dr3_corr_order, MSB-first bit_index. Confirmed on real 8179/65435 rows (NaN pattern = unset bits = NULL errors). | DR3 data model 20.6.1 + archive rows.
2026-12-12 | Step 3 | OrbitalAlternative*/OrbitalTargetedSearch* store corr_vec as (…, period, eccentricity, …), unlike Orbital (…, eccentricity, period, …), despite the same bit_index 8191. Found on the 155k-row bulk sample: the slot correlating ~0.7 with ra/dec (= eccentricity, degenerate with the offset) is slot 10 for all four alternative types. columns.yaml corrected (it first assumed the Orbital order). | DR3 data model listing + docs/step3/corr_order_check.csv.
2026-12-12 | Step 3 | M2 sampling: 20,000 draws of (ϖ, A, B, F, G, P) from the DR3 mean + full covariance, M1 ~ N(M⋆, σ) from the paper, dark companion. Unphysical draws (ϖ ≤ 0 etc.) become NaN and are counted. | Spec Step 3, 5.7.
2026-12-12 | Step 3 | Lesson: Gaia-only M2 of candidates selected for high M2 is biased high (mean z = +0.58 vs joint fits, 16/21 positive). Steps 9-12 must model the selection. | Step 3 result.
2026-12-12 | Step 3 | Anonymous archive jobs abort after 60 s execution. Large joins are split into 64 source_id ranges applied to both tables; run_query retries 503 / dropped connections (settings archive.query_retries, retry_wait_s). | Archive job error documents.
