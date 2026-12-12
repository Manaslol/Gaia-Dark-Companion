"""Step 3: DR3 warm-up. Companion masses of the El-Badry et al. (2024) NS candidates from the
Gaia DR3 orbit alone, sampled with the full catalogue covariance (corr_vec).

Sub-commands:
    python scripts/s03_dr3_warmup.py candidates   # DR3 orbits (+corr_vec) of the 21 candidates
    python scripts/s03_dr3_warmup.py masses       # M2 sampling and comparison -> docs/step3/
    python scripts/s03_dr3_warmup.py bulk         # all DR3 astrometric orbits with G < g_max, by sky chunk
    python scripts/s03_dr3_warmup.py corr-order   # statistical check of the corr_vec order per solution type

Inputs: settings.step3, columns.yaml (dr3_*), data/interim/elbadry2024.csv (paper Table 4).
Raw query results go to data/interim/step3/ (gitignored); the comparison table and its notes go
to docs/step3/ (small, versioned evidence for docs/step3_dr3_warmup.md).
"""

from __future__ import annotations

import argparse
import time

import numpy as np
import pandas as pd

from darkcomp.config import REPO_ROOT, load_columns, load_settings, repo_path
from darkcomp.constants import DAYS_PER_JULIAN_YEAR
from darkcomp.io import archive, nss
from darkcomp.mass.mass_function import (
    companion_mass,
    m2_partials,
    mass_function,
    mass_function_rel_error,
)
from darkcomp.mass.sampling import sample_m2, summarize

OUT_DIR = repo_path("data/interim/step3")
DOC_DIR = REPO_ROOT / "docs" / "step3"
SAMPLED = ["parallax", "a_ti", "b_ti", "f_ti", "g_ti", "period"]  # order of mass.sampling.PARAMS


def _paths():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUT_DIR / "elbadry2024_dr3_orbits.parquet"


def _save(df: pd.DataFrame, path, cols: dict) -> None:
    corr = cols["dr3_nss_two_body_orbit"]["correlations"]
    if corr in df:
        df[corr] = nss.correlations_to_array(df[corr]).map(list)
    df.to_parquet(path, index=False)


def cmd_candidates(settings, cols):
    paper = pd.read_csv(repo_path(settings["step3"]["candidates_csv"]), dtype={"source_id": "int64"})
    q = nss.dr3_orbit_query(settings, cols, source_ids=paper["source_id"])
    df = archive.run_query(settings, q)
    sid = cols["dr3_nss_two_body_orbit"]["source_id"]
    missing = set(paper["source_id"]) - set(df[sid].astype("int64"))
    print(f"{len(df)} DR3 orbit rows for {len(paper)} candidates; missing: {sorted(missing) or 'none'}")
    _save(df, _paths(), cols)


def cmd_masses(settings, cols):
    oc, gc = cols["dr3_nss_two_body_orbit"], cols["dr3_gaia_source"]
    paper = pd.read_csv(repo_path(settings["step3"]["candidates_csv"]), dtype={"source_id": "int64"})
    dr3 = pd.read_parquet(_paths()).set_index(oc["source_id"])
    rng = np.random.default_rng(settings["seed"])
    n = settings["step3"]["n_samples"]
    yr = DAYS_PER_JULIAN_YEAR
    rows = []
    for _, p in paper.iterrows():
        r = dr3.loc[p["source_id"]]
        mean, cov = nss.orbit_covariance(r, SAMPLED, cols)
        scale = np.array([1, 1, 1, 1, 1, 1 / yr])  # period days -> yr
        mean, cov = mean * scale, cov * np.outer(scale, scale)
        d = sample_m2(mean, cov, p["M1"], p["M1_err"], n, rng)
        m2, a0 = summarize(d["M2"]), summarize(d["a0"])

        # Maths check: the paper's own joint point values through our mass function.
        m2_from_joint = companion_mass(mass_function(p["a0_mas"], p["plx"], p["P_days"] / yr), p["M1"])

        # Linear propagation without correlations (spec 5.10), for comparison with the sampled width.
        rel_f = mass_function_rel_error(a0["median"], a0["sigma"], mean[0], np.sqrt(cov[0, 0]),
                                        mean[5], np.sqrt(cov[5, 5]))
        f0 = mass_function(a0["median"], mean[0], mean[5])
        M2_0 = companion_mass(f0, p["M1"])
        dM2_df, dM2_dM1 = m2_partials(p["M1"], M2_0)
        sig_lin = np.hypot(dM2_df * rel_f * f0, dM2_dM1 * p["M1_err"])

        rows.append({
            "name": p["name"], "source_id": p["source_id"], "solution_type": r[oc["solution_type"]],
            "G": r[gc["g"]], "gof": r[oc["gof"]], "significance": r[oc["significance"]],
            "P_gaia_d": r[oc["period"]], "P_gaia_err": r[oc["period_error"]], "P_joint_d": p["P_days"],
            "plx_gaia": r[oc["parallax"]], "plx_gaia_err": r[oc["parallax_error"]], "plx_joint": p["plx"],
            "a0_gaia": a0["median"], "a0_gaia_sig": a0["sigma"], "a0_joint": p["a0_mas"],
            "M1": p["M1"], "M1_err": p["M1_err"],
            "M2_gaia": m2["median"], "M2_gaia_p16": m2["p16"], "M2_gaia_p84": m2["p84"],
            "M2_gaia_sig": m2["sigma"], "M2_gaia_sig_linear": sig_lin, "M2_nan_frac": m2["nan_frac"],
            "M2_joint": p["M2_joint"], "M2_joint_err": p["M2_joint_err"],
            "M2_from_joint_point": m2_from_joint,
            "P_M2_gt_1p25": np.mean(d["M2"] > 1.25), "P_M2_gt_1p4": np.mean(d["M2"] > 1.4),
        })
    t = pd.DataFrame(rows)
    t["z_comb"] = (t.M2_gaia - t.M2_joint) / np.hypot(t.M2_gaia_sig, t.M2_joint_err)
    t["joint_in_gaia_68"] = (t.M2_joint >= t.M2_gaia_p16) & (t.M2_joint <= t.M2_gaia_p84)
    t["maths_check_diff"] = t.M2_from_joint_point - t.M2_joint
    DOC_DIR.mkdir(parents=True, exist_ok=True)
    t.to_csv(DOC_DIR / "m2_comparison.csv", index=False, float_format="%.6g")
    _write_md(t)
    print(t[["name", "solution_type", "M2_gaia", "M2_gaia_sig", "M2_joint", "M2_joint_err", "z_comb",
             "joint_in_gaia_68", "maths_check_diff"]].round(3).to_string(index=False))
    print(f"\n|z_comb| < 1: {np.sum(np.abs(t.z_comb) < 1)}/{len(t)};  < 2: {np.sum(np.abs(t.z_comb) < 2)}/{len(t)};"
          f"  joint inside Gaia-only 68%: {t.joint_in_gaia_68.sum()}/{len(t)};"
          f"  max |maths check| = {np.abs(t.maths_check_diff).max():.4f}")


def _write_md(t: pd.DataFrame) -> None:
    lines = [
        "# Step 3 M2 comparison (generated by scripts/s03_dr3_warmup.py masses)", "",
        "Gaia-only = DR3 orbit sampled with corr_vec, M1 from the paper. Joint = El-Badry et al. 2024 Table 4.",
        "z = (M2_gaia - M2_joint) / sqrt(sig_gaia^2 + sig_joint^2). Check = M2 from the paper's joint",
        "a0, parallax, P, M1 through our mass function minus the paper's M2.", "",
        "| name | type | P DR3 [d] | P joint [d] | M2 Gaia-only | M2 joint | z | joint in 68% | sig lin/samp | check |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for _, r in t.iterrows():
        lines.append(
            f"| {r['name']} | {r.solution_type} | {r.P_gaia_d:.1f} ± {r.P_gaia_err:.1f} | {r.P_joint_d:g} | "
            f"{r.M2_gaia:.3f} +{r.M2_gaia_p84 - r.M2_gaia:.3f}/-{r.M2_gaia - r.M2_gaia_p16:.3f} | "
            f"{r.M2_joint:.3f} ± {r.M2_joint_err:.3f} | {r.z_comb:+.2f} | {'yes' if r.joint_in_gaia_68 else 'no'} | "
            f"{r.M2_gaia_sig_linear / r.M2_gaia_sig:.2f} | {r.maths_check_diff:+.4f} |")
    (DOC_DIR / "m2_comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def cmd_bulk(settings, cols):
    out = OUT_DIR / "bulk"
    out.mkdir(parents=True, exist_ok=True)
    chunks = nss.sid_chunks(settings["step3"]["n_sky_chunks"])
    failures = []
    for k, rng_ in enumerate(chunks):
        f = out / f"chunk_{k:03d}.parquet"
        if f.exists():
            continue
        q = nss.dr3_orbit_query(settings, cols, g_max=settings["step3"]["g_max"], sid_range=rng_)
        t0 = time.time()
        try:
            df = archive.run_query(settings, q)
        except Exception as exc:  # noqa: BLE001 - logged and retried on the next run
            failures.append({"chunk": k, "lo": rng_[0], "hi": rng_[1], "error": str(exc)[:300]})
            print(f"chunk {k}: FAILED {str(exc)[:120]}", flush=True)
            continue
        _save(df, f, cols)
        print(f"chunk {k}: {len(df)} rows in {time.time() - t0:.0f} s", flush=True)
    pd.DataFrame(failures, columns=["chunk", "lo", "hi", "error"]).to_csv(OUT_DIR / "bulk_failures.csv", index=False)
    done = sorted(out.glob("chunk_*.parquet"))
    if len(done) == len(chunks):
        allrows = pd.concat([pd.read_parquet(f) for f in done], ignore_index=True)
        allrows.to_parquet(OUT_DIR / "dr3_orbits_g15.parquet", index=False)
        print(f"all {len(chunks)} chunks done: {len(allrows)} rows -> dr3_orbits_g15.parquet")
    else:
        print(f"{len(done)}/{len(chunks)} chunks done; rerun to resume ({len(failures)} failed this run)")


def cmd_corr_order(settings, cols):
    """Median |correlation| of matrix slots 9, 10, 11 with every other slot, per solution type.

    Slots are labelled with the Orbital order. Eccentricity is nearly degenerate with the position
    offset (X = cos E - e), so the slot that correlates strongly with ra/dec holds eccentricity. In Step 3
    this put eccentricity in slot 9 for Orbital and slot 10 for OrbitalAlternative*/TargetedSearch*."""
    oc = cols["dr3_nss_two_body_orbit"]
    df = pd.read_parquet(OUT_DIR / "dr3_orbits_g15.parquet")
    df = df[df[oc["bit_index"]] == 8191]
    order = cols["dr3_corr_order"]["Orbital"]
    probe = ["eccentricity", "period", "t_periastron"]
    pairs = [(a, b) for a in probe for b in order if a != b]
    res = {}
    for typ, g in df.groupby(oc["solution_type"]):
        M = np.stack([np.abs(nss.decode_corr(np.asarray(v, float), 12)) for v in g[oc["correlations"]]])
        med = np.median(M, axis=0)
        res[typ] = {f"{a}~{b}": med[order.index(a), order.index(b)] for a, b in pairs}
        res[typ]["n"] = len(g)
    t = pd.DataFrame(res)
    DOC_DIR.mkdir(parents=True, exist_ok=True)
    t.index = [f"slot{order.index(a.split('~')[0])}({a.split('~')[0]})~{a.split('~')[1]}" if "~" in a else a
               for a in t.index]  # slot numbers make clear these are Orbital-order labels
    t.to_csv(DOC_DIR / "corr_order_check.csv", float_format="%.3f")
    print(t.round(3).to_string())


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["candidates", "masses", "bulk", "corr-order"])
    a = p.parse_args()
    settings, cols = load_settings(), load_columns()
    {"candidates": cmd_candidates, "masses": cmd_masses, "bulk": cmd_bulk,
     "corr-order": cmd_corr_order}[a.cmd](settings, cols)


if __name__ == "__main__":
    main()
