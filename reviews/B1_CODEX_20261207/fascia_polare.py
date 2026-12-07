"""Prototype for the B1 area-weighted polar field on the SFT1D grid."""
import math

import numpy as np
from sharpbl import sft_core as sft
from sft_map_bipole_pilot import _adjoint_step


def band_weights(n, south_deg=60.0, north_deg=75.0):
    """Normalized cell overlap with the latitude band in s = sin(latitude)."""
    if n < 4 or not -90.0 <= south_deg < north_deg <= 90.0:
        raise ValueError("invalid grid or latitude band")
    lower, upper = np.sin(np.deg2rad([south_deg, north_deg]))
    edges = np.linspace(-1.0, 1.0, n + 1)
    overlap = np.maximum(0.0, np.minimum(edges[1:], upper) - np.maximum(edges[:-1], lower))
    return overlap / (upper - lower)


def band_response(model, age_s, dt_s=sft.DAY, south_deg=60.0, north_deg=75.0):
    """Weights mapping an initial profile to the band mean after one elapsed time."""
    if not (math.isfinite(age_s) and age_s >= 0 and math.isfinite(dt_s) and dt_s > 0):
        raise ValueError("invalid elapsed time or step")
    g = band_weights(model.n, south_deg, north_deg)
    dt = min(dt_s, model.dt_max)
    n_full = int(math.floor(age_s / dt * (1.0 + 1e-12)))
    remainder = age_s - n_full * dt
    if remainder > 1e-9 * dt:
        g = _adjoint_step(model, remainder)(g)
    if n_full:
        full_step = _adjoint_step(model, dt)
        for _ in range(n_full):
            g = full_step(g)
    return g


def selftest():
    grid = sft.SFT1D(n=80)
    weights = band_weights(grid.n)
    np.testing.assert_allclose(weights.sum(), 1.0, rtol=0.0, atol=1e-14)
    np.testing.assert_allclose(weights @ np.full(grid.n, 2.0), 2.0, rtol=0.0, atol=1e-14)
    np.testing.assert_allclose(band_response(grid, 0), weights, rtol=0.0, atol=1e-14)

    age = 7.25 * sft.DAY
    b = np.random.default_rng(20261207).normal(size=(2, grid.n))
    g = band_response(grid, age)
    forward = np.array([weights @ grid.evolve(v, [age])[0] for v in b])
    np.testing.assert_allclose(b @ g, forward, atol=2e-14, rtol=1e-12)
    np.testing.assert_allclose(g @ (b[0] - b[1]), forward[0] - forward[1], atol=2e-14, rtol=1e-12)

    # Build a perturbation with no net flux and no axial dipole, but nonzero polar band mean.
    nuisance = np.column_stack((np.ones(grid.n), grid.s))
    p = weights - nuisance @ np.linalg.lstsq(nuisance, weights, rcond=None)[0]
    assert abs(grid.net_flux(p)) < 1e7
    assert abs(grid.dipole(p)) < 1e-14
    assert weights @ p > 0
    print(f"Area normalization, constant field, zero age and adjoint/forward identity passed.")
    print(f"Maximum difference, adjoint vs forward: {np.max(np.abs(b @ g - forward)):.2e} G.")
    print(f"Equal dipole and flux can give different polar band means: {weights @ p:.3g} G in the synthetic example.")


if __name__ == "__main__":
    selftest()
