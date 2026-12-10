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
