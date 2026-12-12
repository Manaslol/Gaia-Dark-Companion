"""Step 3: correlation-vector decoding (io/nss.py) and M2 sampling (mass/sampling.py)."""

import numpy as np
import pytest

from darkcomp.config import load_columns, load_settings
from darkcomp.io import nss
from darkcomp.mass.mass_function import companion_mass, mass_function
from darkcomp.mass.sampling import sample_m2, summarize
from darkcomp.orbit.thiele_innes import campbell_to_ti

COLS = load_columns()


def _random_corr(n, rng):
    a = rng.normal(size=(n, n + 3))
    c = a @ a.T
    d = np.sqrt(np.diag(c))
    return c / np.outer(d, d)


def test_decode_matches_documented_layout():
    # data model 20.6.1: C[0]=M01, C[1]=M02, C[2]=M12, C[3]=M03, C[4]=M13, C[5]=M23
    M = nss.decode_corr(np.arange(6) / 10, 4)
    assert M[0, 1] == 0.0 and M[0, 2] == 0.1 and M[1, 2] == 0.2
    assert M[0, 3] == 0.3 and M[1, 3] == 0.4 and M[2, 3] == 0.5
    np.testing.assert_array_equal(M, M.T)
    np.testing.assert_array_equal(np.diag(M), 1.0)


def test_encode_decode_round_trip():
    rng = np.random.default_rng(0)
    for n in (5, 12, 15, 22):
        M = _random_corr(n, rng)
        np.testing.assert_allclose(nss.decode_corr(nss.encode_corr(M, 231), n), M, atol=1e-15)
    with pytest.raises(ValueError):
        nss.decode_corr(np.zeros(10), 12)


def test_fitted_mask_documented_bit_indices():
    # DR3 data model 20.6.1
    orb = COLS["dr3_corr_order"]["Orbital"]
    asb = COLS["dr3_corr_order"]["AstroSpectroSB1"]
    assert nss.fitted_mask(8191, 12).all()
    assert [orb[k] for k in np.flatnonzero(~nss.fitted_mask(8179, 12))] == ["g_thiele_innes", "eccentricity"]
    assert nss.fitted_mask(65535, 15).all()
    assert [asb[k] for k in np.flatnonzero(~nss.fitted_mask(65435, 15))] == [
        "g_thiele_innes", "c_thiele_innes", "eccentricity"]
    with pytest.raises(ValueError):
        nss.fitted_mask(8191, 15)


def _fake_row(solution_type, rng):
    oc = COLS["dr3_nss_two_body_orbit"]
    order = COLS["dr3_corr_order"][solution_type]
    n = len(order)
    M = _random_corr(n, rng)
    row = {oc["source_id"]: 1, oc["solution_type"]: solution_type, oc["bit_index"]: 2 ** (n + 1) - 1,
           oc["correlations"]: nss.encode_corr(M)}
    for k in ("parallax", "a_ti", "b_ti", "f_ti", "g_ti", "period", "eccentricity"):
        row[oc[k]] = rng.uniform(0.5, 2)
        row[oc[k + "_error"]] = rng.uniform(0.01, 0.1)
    return row, M, order


@pytest.mark.parametrize("solution_type", ["Orbital", "AstroSpectroSB1"])
def test_orbit_covariance_picks_the_right_block(solution_type):
    rng = np.random.default_rng(1)
    oc = COLS["dr3_nss_two_body_orbit"]
    row, M, order = _fake_row(solution_type, rng)
    params = ["parallax", "a_ti", "b_ti", "f_ti", "g_ti", "period"]
    mean, cov = nss.orbit_covariance(row, params, COLS)
    idx = [order.index(oc[p]) for p in params]
    sig = np.array([row[oc[p + "_error"]] for p in params])
    np.testing.assert_allclose(cov, M[np.ix_(idx, idx)] * np.outer(sig, sig))
    np.testing.assert_allclose(mean, [row[oc[p]] for p in params])


def test_orbit_covariance_refuses_unfitted():
    rng = np.random.default_rng(2)
    oc = COLS["dr3_nss_two_body_orbit"]
    row, _, _ = _fake_row("Orbital", rng)
    row[oc["bit_index"]] = 8179  # g_thiele_innes not fitted
    with pytest.raises(ValueError):
        nss.orbit_covariance(row, ["parallax", "g_ti"], COLS)


def test_query_builder_uses_configured_names():
    q = nss.dr3_orbit_query(load_settings(), COLS, g_max=15.0, sid_range=(0, 10), with_correlations=False)
    assert "gaiadr3.nss_two_body_orbit" in q and "phot_g_mean_mag < 15.0" in q
    assert "corr_vec" not in q and "'AstroSpectroSB1'" in q
    assert "corr_vec" in nss.dr3_orbit_query(load_settings(), COLS, source_ids=[1, 2])


def test_sid_chunks_cover_range():
    ch = nss.sid_chunks(64)
    assert ch[0][0] == 0 and ch[-1][1] == nss.SID_MAX
    assert all(a[1] == b[0] for a, b in zip(ch[:-1], ch[1:]))


def test_sample_m2_narrow_limit_matches_point_value():
    # tiny covariance: the sampled M2 collapses onto the point estimate
    rng = np.random.default_rng(3)
    A, B, F, G = campbell_to_ti(1.56, 1.0, 0.5, 2.0)
    mean = np.array([2.0, A, B, F, G, 1.0])
    d = sample_m2(mean, np.eye(6) * 1e-16, 1.0, 1e-9, 1000, rng)
    expected = companion_mass(mass_function(1.56, 2.0, 1.0), 1.0)
    np.testing.assert_allclose(summarize(d["M2"])["median"], expected, rtol=1e-6)
    np.testing.assert_allclose(d["a0"], 1.56, rtol=1e-6)


def test_sample_m2_width_matches_linear_propagation():
    # small, uncorrelated errors on plx only: sigma_M2 = dM2/df * 3 f sigma_plx / plx (spec 5.10)
    rng = np.random.default_rng(4)
    A, B, F, G = campbell_to_ti(1.56, 1.0, 0.5, 2.0)
    mean = np.array([2.0, A, B, F, G, 1.0])
    cov = np.diag([0.01**2, 0, 0, 0, 0, 0])
    d = sample_m2(mean, cov, 1.0, 0.0, 40000, rng)
    f = mass_function(1.56, 2.0, 1.0)
    M2 = companion_mass(f, 1.0)
    dM2_df = (1 + M2) ** 3 / (M2**2 * (3 + M2))
    np.testing.assert_allclose(summarize(d["M2"])["sigma"], dM2_df * f * 3 * 0.01 / 2.0, rtol=0.03)


def test_sample_m2_counts_unphysical_draws():
    rng = np.random.default_rng(5)
    # a0 = 0.05 mas so positive parallax draws stay inside the M2 bracket; NaN only for plx <= 0 (and
    # 0 < plx < 0.005 mas, f > 1e3), P = Phi(-0.5) + ~0.02 = 0.33
    A, B, F, G = campbell_to_ti(0.05, 1.0, 0.5, 2.0)
    d = sample_m2(np.array([0.05, A, B, F, G, 1.0]), np.diag([0.1**2, 0, 0, 0, 0, 0]), 1.0, 0.0, 20000, rng)
    s = summarize(d["M2"])
    assert 0.30 < s["nan_frac"] < 0.36


def test_corr_orders_are_complete_permutations():
    # every type lists each parameter once; alternative types differ from Orbital only by the
    # period/eccentricity swap found in Step 3 (docs/step3/corr_order_check.csv)
    orders = COLS["dr3_corr_order"]
    orb = orders["Orbital"]
    assert len(orb) == len(set(orb)) == 12
    for t in ("OrbitalAlternative", "OrbitalAlternativeValidated", "OrbitalTargetedSearch",
              "OrbitalTargetedSearchValidated"):
        alt = orders[t]
        assert sorted(alt) == sorted(orb)
        assert alt[9:11] == ["period", "eccentricity"] and orb[9:11] == ["eccentricity", "period"]
        assert alt[:9] == orb[:9] and alt[11] == orb[11]
    asb = orders["AstroSpectroSB1"]
    assert len(asb) == len(set(asb)) == 15 and asb[:9] == orb[:9]
    assert set(COLS["dr3_astrometric_orbit_types"]) == set(orders)
