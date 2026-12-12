"""Step 2: design matrix and predicted w (spec 5.3), WLS (spec 5.4), degenerate limits (spec 9)."""

import numpy as np
import pytest

from darkcomp.datatypes import EpochData
from darkcomp.orbit.fit import wls
from darkcomp.orbit.kepler import kepler_xy
from darkcomp.orbit.model import condition_number, design_matrix, predict_w
from darkcomp.orbit.thiele_innes import campbell_to_ti
from tests.conftest import make_epochs

DEG = np.pi / 180
THETA5 = np.array([0.3, -0.7, 2.0, 5.0, -3.0])
ORBIT = dict(P=1.3, e=0.45, Tp=0.2)


def _theta9():
    A, B, F, G = campbell_to_ti(1.56, 60 * DEG, 30 * DEG, 110 * DEG)
    return np.concatenate([THETA5, [A, B, F, G]])


def test_shapes(epochs):
    assert design_matrix(epochs).shape == (epochs.n_obs, 5)
    assert design_matrix(epochs, **ORBIT).shape == (epochs.n_obs, 9)
    with pytest.raises(ValueError):
        design_matrix(epochs, P=1.0)


def test_predict_matches_written_out_model(epochs):
    # spec 5.3 written term by term, independent of the column ordering
    th = _theta9()
    da, dd, plx, mua, mud, A, B, F, G = th
    X, Y = kepler_xy(epochs.t, **ORBIT)
    s, c, t = np.sin(epochs.psi), np.cos(epochs.psi), epochs.t
    expected = (da * s + dd * c + plx * epochs.plx_factor + mua * t * s + mud * t * c
                + (B * X + G * Y) * s + (A * X + F * Y) * c)
    np.testing.assert_allclose(predict_w(epochs, th, **ORBIT), expected, atol=1e-13)
    np.testing.assert_allclose(predict_w(epochs, THETA5), expected - ((B * X + G * Y) * s + (A * X + F * Y) * c),
                               atol=1e-13)


def test_wls_noiseless_single():
    ep = make_epochs(seed=3)
    X = design_matrix(ep)
    theta, cov, chi2 = wls(X, X @ THETA5, ep.sigma_w)
    np.testing.assert_allclose(theta, THETA5, atol=1e-9)
    assert chi2 < 1e-18
    assert cov.shape == (5, 5) and np.all(np.diag(cov) > 0)


def test_wls_noiseless_orbit_unequal_sigma():
    ep = make_epochs(seed=4)
    sigma = np.random.default_rng(5).uniform(0.05, 0.5, ep.n_obs)
    X = design_matrix(ep, **ORBIT)
    th = _theta9()
    theta, cov, chi2 = wls(X, X @ th, sigma)
    np.testing.assert_allclose(theta, th, atol=1e-9)
    assert chi2 < 1e-16


def test_wls_covariance_matches_normal_equations():
    ep = make_epochs(seed=6)
    sigma = np.random.default_rng(7).uniform(0.05, 0.5, ep.n_obs)
    X = design_matrix(ep, **ORBIT)
    _, cov, _ = wls(X, np.zeros(ep.n_obs), sigma)
    expected = np.linalg.inv(X.T @ (X / sigma[:, None] ** 2))
    np.testing.assert_allclose(cov, expected, rtol=1e-8)


def test_wls_chi2_and_pulls_with_noise():
    # with Gaussian noise, chi2 ~ N - k on average and (theta - truth)/sqrt(diag cov) ~ N(0, 1)
    rng = np.random.default_rng(8)
    ep = make_epochs(n=200, seed=9)
    X = design_matrix(ep, **ORBIT)
    th = _theta9()
    chi2s, pulls = [], []
    for _ in range(400):
        theta, cov, chi2 = wls(X, X @ th + rng.normal(0, 0.1, ep.n_obs), ep.sigma_w)
        chi2s.append(chi2)
        pulls.append((theta - th) / np.sqrt(np.diag(cov)))
    assert abs(np.mean(chi2s) - (200 - 9)) < 3 * np.sqrt(2 * 191 / 400)
    pulls = np.array(pulls)
    assert np.all(np.abs(pulls.mean(0)) < 0.2)
    assert np.all(np.abs(pulls.std(0) - 1) < 0.12)


def test_circular_orbit_limit(epochs):
    # e = 0: X = cos M, Y = sin M; full-rank, well conditioned
    X = design_matrix(epochs, P=1.3, e=0.0, Tp=0.0)
    assert np.all(np.isfinite(X))
    M = 2 * np.pi * epochs.t / 1.3
    np.testing.assert_allclose(X[:, 5], np.cos(M) * np.cos(epochs.psi), atol=1e-12)
    assert condition_number(X, epochs.sigma_w) < 1e3


@pytest.mark.parametrize("e", [0.0, 0.5])
def test_long_period_limit_is_flagged_not_fatal(epochs, e):
    # P -> infinity: X -> 1 - e (constant), Y -> linear in t, so the orbit columns
    # duplicate the offset / proper-motion columns. Must not crash; condition number flags it.
    X = design_matrix(epochs, P=1e7, e=e, Tp=0.0)
    assert np.all(np.isfinite(X))
    np.testing.assert_allclose(X[:, 5], (1 - e) * np.cos(epochs.psi), atol=1e-6)
    assert condition_number(X, epochs.sigma_w) > 1e6
    assert condition_number(design_matrix(epochs, **ORBIT), epochs.sigma_w) < 1e3
    theta, cov, chi2 = wls(X, np.ones(epochs.n_obs), epochs.sigma_w)
    assert np.all(np.isfinite(theta)) and np.isfinite(chi2)


def test_exactly_singular_gives_infinite_cov(epochs):
    X = design_matrix(epochs)
    X = np.column_stack([X, X[:, 0]])  # duplicated column
    theta, cov, chi2 = wls(X, X[:, :5] @ THETA5, epochs.sigma_w)
    assert np.all(np.isfinite(theta)) and chi2 < 1e-16
    assert condition_number(X, epochs.sigma_w) > 1e12
    assert not np.all(np.isfinite(cov)) or np.max(np.abs(cov)) > 1e20


def test_epochdata_validates_shapes():
    ep = make_epochs(n=10)
    with pytest.raises(ValueError):
        EpochData(**{**ep.__dict__, "psi": np.zeros(9)})
    with pytest.raises(ValueError):
        EpochData(**{**ep.__dict__, "mode": "other"})
