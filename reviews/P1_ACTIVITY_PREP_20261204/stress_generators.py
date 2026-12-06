"""Held-out generator definitions and a development smoke test for P1."""
import argparse
import json

import numpy as np
from sharpbl import p2f_validation as p2f

from pilot_refit import base, contrast, design, family, fit, flux, hemi, time

SCENARIOS = {
    "ar2": (6, False),
    "step20": (7, False),
    "step13_shared": (10, False),
    "ar2_negative_kappa": (11, False),
    "dispersion_floor": (2, True),
}
SMOKE_SEED = 2026120406


def simulate(scenario, effect, rng):
    dependence, use_floor = SCENARIOS[scenario]
    theta = base.copy()
    theta[8:] = effect / contrast[8:].sum()
    location = design.X @ theta
    time_effect = p2f.gen_x(p2f.SCENARIOS[dependence], design.n_t, rng)
    family_effect = rng.standard_normal(family.max() + 1)
    noise = rng.standard_t(4, design.n) / np.sqrt(2)
    sd = 28 * np.exp(-.25 * flux)
    if use_floor:
        floor = 14.
        sd = np.sqrt(floor ** 2 + (28 ** 2 - floor ** 2) * np.exp(-.9 * flux))
    truth = float(contrast @ theta)
    return (location + 6 * time_effect[time, hemi] + 4 * family_effect[family] + sd * noise,
            truth)


def critical_limits(scenarios, alpha_tail=.0125):
    """Conservative order statistics per tail, followed by the scenario envelope."""
    lower, upper = [], []
    for stats in scenarios:
        ordered = np.sort(np.asarray(stats, dtype=float))
        if not len(ordered) or not np.isfinite(ordered).all():
            raise ValueError("Critical values require a complete finite calibration series")
        rank = int(np.floor((len(ordered) + 1) * alpha_tail))
        if rank < 1:
            raise ValueError("Too few calibration replicates for these tails")
        lower.append(float(ordered[rank - 1]))
        upper.append(float(ordered[-rank]))
    if not lower:
        raise ValueError("No calibration scenarios")
    return min(lower), max(upper)


def smoke():
    assert critical_limits([np.arange(1000), np.arange(1000) - 6]) == (5., 988.)
    try:
        critical_limits([np.arange(60)])
    except ValueError:
        pass
    else:
        raise AssertionError("Low resolution was not rejected")
    rows = []
    for index, name in enumerate(SCENARIOS):
        for i, effect in enumerate((0., -2., 2.)):
            rng = np.random.default_rng(np.random.SeedSequence([SMOKE_SEED, index, i]))
            y, truth = simulate(name, effect, rng)
            np.testing.assert_allclose(truth, effect, atol=1e-14)
            assert y.shape == (design.n,) and np.isfinite(y).all()
            result = fit(y)
            assert result is not None and np.isfinite(result).all() and result[1] > 0
            rows.append(dict(scenario=name, effect=truth, estimate=result[0], se=result[1], phi=result[2]))
    print(json.dumps(dict(valid=len(rows), records=rows), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selftest", action="store_true", required=True)
    parser.parse_args()
    smoke()
