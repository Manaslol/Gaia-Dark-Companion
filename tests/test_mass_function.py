"""Step 2: mass function and companion mass (spec 5.7-5.10) against section 9 values."""

import numpy as np
import pytest

from darkcomp.mass.mass_function import (
    companion_mass,
    k1_kms,
    m2_partials,
    m2_posterior,
    mass_function,
    mass_function_rel_error,
    photocentre_a0,
)


def test_reference_mass_function():
    # spec section 9: a0 = 1.56 mas, plx = 2.00 mas, P = 1 yr -> a1 = 0.78 AU, f = 0.474552
    f = mass_function(1.56, 2.0, 1.0)
    np.testing.assert_allclose(f, 0.78**3, rtol=1e-14)
    np.testing.assert_allclose(f, 0.474552, atol=5e-7)


def test_reference_companion_masses():
    f = mass_function(1.56, 2.0, 1.0)
    M2 = companion_mass(f, np.array([0.8, 1.0, 1.2]))
    np.testing.assert_allclose(M2, [1.2648, 1.3971, 1.5198], atol=5e-5)
    # the root satisfies the cubic M2^3 - f M2^2 - 2 f M1 M2 - f M1^2 = 0
    M1 = np.array([0.8, 1.0, 1.2])
    np.testing.assert_allclose(M2**3 - f * M2**2 - 2 * f * M1 * M2 - f * M1**2, 0, atol=1e-11)


def test_reference_rv_scale():
    # spec section 9: 2 pi x 0.78 AU / 1 yr = 23.2325 km/s, then x sin i / sqrt(1 - e^2)
    np.testing.assert_allclose(k1_kms(1.56, 2.0, 1.0, 0.0, np.pi / 2), 23.2325, atol=5e-5)
    np.testing.assert_allclose(k1_kms(1.56, 2.0, 1.0, 0.6, np.pi / 6), 23.2325 * 0.5 / 0.8, atol=5e-5)


def test_companion_mass_monotonic():
    f = np.logspace(-4, 2, 300)
    M2 = companion_mass(f, 1.0)
    assert np.all(np.diff(M2) > 0)
    M1 = np.linspace(0.1, 5, 300)
    M2 = companion_mass(0.3, M1)
    assert np.all(np.diff(M2) > 0)


@pytest.mark.parametrize("f", [0.0, -0.1, np.nan, np.inf])
def test_companion_mass_nan_for_bad_f(f):
    assert np.isnan(companion_mass(f, 1.0))


def test_companion_mass_nan_for_bad_m1_and_out_of_bracket():
    assert np.isnan(companion_mass(0.3, 0.0))
    assert np.isnan(companion_mass(0.3, np.nan))
    assert np.isnan(companion_mass(5e3, 1.0))  # root above 1e3 Msun


def test_companion_mass_broadcasts():
    M2 = companion_mass(np.array([[0.1], [0.5]]), np.array([0.8, 1.0, 1.2]))
    assert M2.shape == (2, 3)
    np.testing.assert_allclose(M2[0, 1], companion_mass(0.1, 1.0))


def test_m2_posterior_matches_scalar_chain():
    rng = np.random.default_rng(0)
    a0, plx, P, M1 = rng.uniform(1, 2, 50), rng.uniform(1.5, 2.5, 50), rng.uniform(0.5, 2, 50), rng.uniform(0.7, 1.2, 50)
    M2 = m2_posterior(a0, plx, P, M1)
    np.testing.assert_allclose(M2[7], companion_mass(mass_function(a0[7], plx[7], P[7]), M1[7]))


def test_photocentre_dark_companion_matches_mass_function():
    # eps = 0: a0 = a1 * plx, so mass_function(a0) recovers M2^3/(M1+M2)^2
    M1, M2, P, plx = 0.9, 1.35, 1.7, 3.1
    a0 = photocentre_a0(M1, M2, P, plx, 0.0)
    np.testing.assert_allclose(mass_function(a0, plx, P), M2**3 / (M1 + M2) ** 2, rtol=1e-12)
    np.testing.assert_allclose(companion_mass(mass_function(a0, plx, P), M1), M2, rtol=1e-10)


def test_photocentre_equal_twins_is_zero():
    # q = 1 and eps = 1: photocentre sits on the centre of mass
    np.testing.assert_allclose(photocentre_a0(1.0, 1.0, 2.0, 5.0, 1.0), 0.0, atol=1e-15)


def test_linear_error_partials_match_numerical():
    M1, f = 1.0, 0.474552
    M2 = companion_mass(f, M1)
    dM2_df, dM2_dM1 = m2_partials(M1, M2)
    h = 1e-6
    np.testing.assert_allclose(dM2_df, (companion_mass(f + h, M1) - companion_mass(f - h, M1)) / (2 * h), rtol=1e-6)
    np.testing.assert_allclose(dM2_dM1, (companion_mass(f, M1 + h) - companion_mass(f, M1 - h)) / (2 * h), rtol=1e-6)


def test_mass_function_rel_error():
    np.testing.assert_allclose(mass_function_rel_error(1.0, 0.01, 2.0, 0.0, 1.0, 0.0), 0.03)
    np.testing.assert_allclose(mass_function_rel_error(1.0, 0.0, 2.0, 0.0, 1.0, 0.01), 0.02)
