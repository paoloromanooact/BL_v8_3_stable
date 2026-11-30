"""BQ-HMI stage 1 (draft §00, P1): the t4 null generator G0t4 (Codex, 30 Nov 2026).

As G0 of the identifiability pilot (beta = 0, no v: cell intercepts, AR(1) states, family effects, the same TRUE
parameters), but the individual residual is sigma_i sqrt((nu - 2) / nu) t_nu with nu = 4, the L2 scale convention, so its
variance is sigma_i^2 as in the Gaussian G0. Responses: seeds 36_467_000 + replica (docs/SEED_REGISTRY.md).
"""
from __future__ import annotations

import math

import numpy as np

import bq_identifiability_pilot as IP

SEED_G0T4 = 36_467_000
NU = 4.0


def simulate_g0t4(D, rng, nu=NU):
    T = IP.TRUE
    k = np.array(T["k"])[D["cell"]]
    u = IP.ar1(rng, D["n_t"], T["sigma_x"], T["phi"], T["kappa"])[D["t"], D["h"]]
    y = k * D["s"] + u
    y = y + rng.standard_normal(D["fam"].max() + 1)[D["fam"]] * T["sigma_f"]
    sig = T["sigma0"] * np.exp(T["q"] * D["lphi"])
    return y + sig * math.sqrt((nu - 2.0) / nu) * rng.standard_t(nu, len(y))
