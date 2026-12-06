"""Synthetic reference for the daily within-HARP and timing contrasts."""
import numpy as np


def measurement_fixture(seed=2026120407):
    rng = np.random.default_rng(seed)
    n_harp, visits = 100, 8
    harp = np.repeat(np.arange(n_harp), visits)
    timing = np.tile(np.repeat([0, 1], visits // 2), n_harp)
    lat = np.repeat(rng.uniform(8, 35, n_harp), visits)
    longitude = np.tile(np.linspace(-38, 38, visits), n_harp) + rng.normal(0, 4, len(harp))
    log_flux = np.repeat(rng.uniform(-.3, 1.8, n_harp), visits)
    log_flux += .05 * longitude + .3 * timing + rng.normal(0, .35, len(harp))
    x = np.sin(np.deg2rad(lat)) * log_flux
    base = rng.uniform(-12, 12, n_harp)[harp]
    true_before, true_after = 4., -3.
    separation_by_time = rng.normal(3, 4, n_harp)[harp] * timing
    tilt = (base + separation_by_time + np.where(timing, true_after, true_before) * x
            + .12 * longitude - .003 * longitude**2)
    return harp, timing, lat, longitude, log_flux, tilt, true_before, true_after


def check():
    harp, timing, lat, longitude, log_flux, tilt, before, after = measurement_fixture()
    x = np.sin(np.deg2rad(lat)) * log_flux
    # Fixed effects by HARP and phase protect the slope contrast from changes of
    # the tilt level between phases. The first 200 columns are the cell intercepts.
    cells = np.eye(2 * (harp.max() + 1))[2 * harp + timing]
    X = np.c_[cells, longitude, longitude**2, x * (1 - timing), x * timing]
    slopes = np.linalg.lstsq(X, tilt, rcond=None)[0][-2:]
    np.testing.assert_allclose(slopes, [before, after], atol=1e-10)
    effect = (slopes[1] - slopes[0]) * np.sin(np.deg2rad(16))
    print(f"Expected before/after slopes {before:+.1f}/{after:+.1f}; recovered {slopes[0]:+.1f}/{slopes[1]:+.1f}")
    print(f"After minus before at 16 degrees, per decade: {effect:+.6f} degrees")


if __name__ == "__main__":
    check()
