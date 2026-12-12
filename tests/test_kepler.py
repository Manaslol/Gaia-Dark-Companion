"""Step 2: Kepler solver (spec 5.1) against section 9 reference values and the residual bound."""

import numpy as np
import pytest

from darkcomp.orbit.kepler import kepler_xy, solve_kepler


def test_reference_values_e06():
    # spec section 9
    E = solve_kepler(np.array([0.5, 2.0, 5.0]), 0.6)
    np.testing.assert_allclose(E, [1.00720528, 2.40365715, 4.42466471], atol=5e-9)


@pytest.mark.parametrize("e", [0.0, 0.1, 0.5, 0.8, 0.81, 0.9, 0.95, 0.99])
def test_residual_below_1e12(e):
    # Step 2 acceptance: |E - e sin E - M| < 1e-12 for e in [0, 0.99]
    M = np.linspace(0.0, 2 * np.pi, 20001, endpoint=False)
    E = solve_kepler(M, e)
    assert np.max(np.abs(E - e * np.sin(E) - M)) < 1e-12


def test_dense_eccentricity_grid():
    M = np.linspace(0.0, 2 * np.pi, 501, endpoint=False)[:, None]
    e = np.linspace(0.0, 0.99, 100)[None, :]
    E = solve_kepler(M, e)
    assert E.shape == (501, 100)
    assert np.max(np.abs(E - e * np.sin(E) - M)) < 1e-12


def test_mean_anomaly_is_wrapped():
    E1 = solve_kepler(np.array([0.5]), 0.3)
    E2 = solve_kepler(np.array([0.5 + 4 * np.pi, 0.5 - 2 * np.pi]), 0.3)
    np.testing.assert_allclose(E2, E1[0], atol=1e-12)


def test_circular_orbit_is_identity():
    M = np.linspace(0.0, 2 * np.pi, 100, endpoint=False)
    np.testing.assert_allclose(solve_kepler(M, 0.0), M, atol=1e-14)


@pytest.mark.parametrize("e", [-0.1, 1.0, 1.5, np.nan])
def test_bad_eccentricity_raises(e):
    with pytest.raises(ValueError):
        solve_kepler(np.array([1.0]), e)


def test_kepler_xy_ellipse_geometry():
    # X, Y trace the ellipse (X + e)^2 + Y^2 / (1 - e^2) = 1; periastron at t = Tp gives X = 1 - e, Y = 0
    e, P, Tp = 0.4, 2.3, 0.7
    t = np.linspace(-3.0, 3.0, 1000)
    X, Y = kepler_xy(t, P, e, Tp)
    np.testing.assert_allclose((X + e) ** 2 + Y**2 / (1 - e * e), 1.0, atol=1e-12)
    X0, Y0 = kepler_xy(np.array([Tp, Tp + P]), P, e, Tp)
    np.testing.assert_allclose(X0, 1 - e, atol=1e-12)
    np.testing.assert_allclose(Y0, 0.0, atol=1e-12)
