"""Audit Equation 8 predictor leverage and delayed predictors, without using responses."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results/EQ8_HMI"
KEYS = ["cr", "hemisphere"]


def amplitude_basis(frame):
    groups = [(frame.cycle == c) & (frame.hemisphere == h) for c in (24, 25) for h in ("N", "S")]
    amplitude = frame.amplitude.to_numpy()
    return np.column_stack([*groups, amplitude, amplitude**2])


def residual(y, x):
    return y - x @ np.linalg.lstsq(x, y, rcond=None)[0]


def describe(selection, proxy, origin):
    design = selection.merge(proxy, on=KEYS, validate="one_to_one")
    if design[["amplitude", "rate"]].isna().any().any():
        raise ValueError("Selected cell is missing its predictor")
    part = residual(design.rate.to_numpy()**2, amplitude_basis(design))
    squares = part**2
    leverage = squares / squares.sum()
    blocks = (design.cr - origin) // 12
    block_share = pd.Series(leverage).groupby(blocks).sum()
    lags = {}
    for lag in (1, 2, 4):
        earlier = proxy[KEYS + ["amplitude"]].assign(cr=lambda tab: tab.cr + lag)
        joined = design.merge(earlier.rename(columns={"amplitude": "earlier"}), on=KEYS,
                              validate="one_to_one").dropna(subset="earlier")
        x = amplitude_basis(joined)
        z = residual(joined.rate.to_numpy()**2, x)
        lag_difference = joined.earlier.to_numpy() - joined.amplitude.to_numpy()
        lags[lag] = dict(n=len(joined),
                         corr_rate_squared_vs_rate=float(np.corrcoef(z, residual(joined.rate.to_numpy(), x))[0, 1]),
                         corr_rate_squared_vs_lag=float(np.corrcoef(z, residual(lag_difference, x))[0, 1]))
    return dict(n=len(design), block_equivalent=float(1 / (block_share @ block_share)),
                top_block_share=float(block_share.max()),
                cr2280_2291_share=float(leverage[design.cr.between(2280, 2291)].sum()),
                lags=lags)


def main():
    selection = pd.read_csv(DATA / "ANALYSIS/EFFICIENCY_BY_CR.csv", usecols=KEYS + ["cycle"])
    direct = pd.read_csv(DATA / "HMI_MAGNETIC_ACTIVITY_BY_CR.csv").rename(
        columns={"activity_smoothed_g": "amplitude", "activity_rate_g_per_day": "rate"}
    )[KEYS + ["amplitude", "rate"]]
    all_masks = pd.read_csv(DATA / "MASK/MASKED_ACTIVITY.csv")
    common = all_masks.pivot(index=KEYS, columns="method", values="rate_g_per_day").dropna().reset_index()[KEYS]
    masked = all_masks.query("method == 'source_mask'").rename(
        columns={"activity_g": "amplitude", "rate_g_per_day": "rate"}
    )[KEYS + ["amplitude", "rate"]]
    paired = selection.merge(common, on=KEYS, validate="one_to_one")
    start = selection.cr.min()
    print(json.dumps({
        "integral_full": describe(selection, direct, start),
        "integral_common": describe(paired, direct, start),
        "masked_common": describe(paired, masked, start),
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
