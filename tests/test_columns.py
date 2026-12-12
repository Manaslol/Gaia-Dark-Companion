"""Step 1 acceptance: config/columns.yaml has no unresolved names for the fields Steps 2-8 use,
and archive column names do not leak outside src/darkcomp/io/ (spec section 0.2)."""

from pathlib import Path

from darkcomp.config import REPO_ROOT, load_columns

NEEDED_BY_STEPS_2_TO_8 = {
    "dr4_epoch_astrometry": ["transit_id", "time", "time_bary_corr", "w", "sigma_w", "psi",
                             "plx_factor", "used_by_agis", "ra0", "dec0"],
    "dr4_epoch_flags_nss": ["transit_id", "solution_type", "al_used", "al_ccd_used"],
    "dr4_nss_two_body_orbit": ["source_id", "solution_type", "period", "eccentricity", "t_periastron",
                               "a_ti", "b_ti", "f_ti", "g_ti", "parallax", "significance",
                               "bit_index", "correlations"],
    "dr4_nss_masses": ["m1", "m1_lower", "m1_upper", "m2"],
    "dr4_gaia_source": ["g", "ruwe", "astrometry_origin"],
    "dr3_nss_two_body_orbit": ["solution_type", "period", "eccentricity", "a_ti", "b_ti", "f_ti",
                               "g_ti", "parallax", "bit_index", "correlations"],
}


def test_no_unresolved_column_names():
    cols = load_columns()
    bad = []
    for section, keys in NEEDED_BY_STEPS_2_TO_8.items():
        for k in keys:
            v = cols.get(section, {}).get(k)
            if not isinstance(v, str) or v.upper() in {"TODO", "VERIFY"} or not v:
                bad.append(f"{section}.{k}={v!r}")
    assert not bad, f"unresolved column names: {bad}"


# Field names fixed by the EpochData / FitResult contract (spec section 6.3) that happen to
# equal archive column names. They are the package's own names, not archive lookups.
CONTRACT_FIELDS = {"source_id", "transit_id"}


def test_archive_names_only_in_io():
    """Archive-specific column names must not appear in library code outside io/."""
    cols = load_columns()
    names = {v for sec in ("dr4_epoch_astrometry", "dr4_nss_two_body_orbit") for v in cols[sec].values()
             if isinstance(v, str) and "_" in v}  # skip short generic words like 'ra', 'period'
    names -= CONTRACT_FIELDS
    src = REPO_ROOT / "src" / "darkcomp"
    offenders = []
    for py in src.rglob("*.py"):
        if "io" in py.relative_to(src).parts:
            continue
        text = py.read_text(encoding="utf-8")
        offenders += [f"{py.name}: {n}" for n in names if n in text]
    assert not offenders, offenders
