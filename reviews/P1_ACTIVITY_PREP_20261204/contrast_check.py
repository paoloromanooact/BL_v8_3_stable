"""Check the four-cell activity contrast with deterministic synthetic responses."""
import numpy as np
from sharpbl.bq_design import design_frame

d = design_frame()
cell = 2 * (d.cyc.to_numpy() == 25) + (d.hemisphere.to_numpy() == "S")
activity = d.A_monthly.to_numpy()
indicator = np.eye(4)[cell]
quartiles = np.array([np.quantile(activity[cell == k], [.25, .75]) for k in range(4)])
widths = quartiles[:, 1] - quartiles[:, 0]
centers = quartiles.mean(axis=1)
interaction = indicator * (activity - centers[cell])[:, None]
design = np.column_stack((indicator, interaction))

# Deliberately unequal baselines and slopes, with effects in both directions.
base = np.array([10., 4., -8., 2.]) * 1e-3
for slopes in (np.zeros(4), np.array([1., -2., 3., 5.]) * 1e-3):
    response = indicator @ base + interaction @ slopes
    coefficients, _, rank, _ = np.linalg.lstsq(design, response, rcond=None)
    assert rank == 8
    contrast = widths * coefficients[4:]
    expected = widths * slopes
    np.testing.assert_allclose(contrast, expected, atol=1e-14)
    print("cells:", np.round(contrast, 7), "equal-cell contrast:", round(contrast.mean(), 7))
