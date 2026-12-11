"""Descriptive robustness analysis following the frozen HMI Equation (8) test."""
import argparse
import hashlib
import json
from pathlib import Path

from astropy.io import fits
import numpy as np
import pandas as pd
from scipy.signal import savgol_coeffs

from eq8_hmi_activity import CARRINGTON_DAYS, FIELD_MIN, LATITUDE_MAX, MAP_DIR
from eq8_hmi_compare import ACTIVITY, CATALOG, CELLS, KEYS, Models, observed_estimate, write_json

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "docs/PROTOCOL_EQ8_HMI_ROBUSTNESS.md"
RECEIPT = ROOT / "docs/PROTOCOL_EQ8_HMI_ROBUSTNESS_FREEZE.json"
EFFICIENCY = ROOT / "results/EQ8_HMI/ANALYSIS/EFFICIENCY_BY_CR.csv"
PRIMARY = ROOT / "results/EQ8_HMI/ANALYSIS/OBSERVED.json"
CALIBRATION = ROOT / "results/EQ8_HMI/ANALYSIS/CALIBRATION.json"
WINDOWS = (5, 7, 9)


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sources():
    files = [Path(__file__).resolve(), PROTOCOL, EFFICIENCY, PRIMARY, CALIBRATION,
             CATALOG, ACTIVITY, ROOT / "scripts/eq8_hmi_compare.py", ROOT / "scripts/eq8_hmi_activity.py"]
    return {str(path.relative_to(ROOT)): sha(path) for path in files}


def new_predictors(activity, width):
    outputs = []
    half = width // 2
    smooth = savgol_coeffs(width, 2, use="dot")
    rate = savgol_coeffs(width, 2, deriv=1, delta=CARRINGTON_DAYS, use="dot")
    for hemisphere, hm in activity.groupby("hemisphere"):
        hm = hm.sort_values("cr").set_index("cr")
        grid = pd.RangeIndex(hm.index.min(), hm.index.max() + 1, name="cr")
        raw = hm.activity_g.where(hm.status == "ok").reindex(grid)
        windows = np.lib.stride_tricks.sliding_window_view(raw.to_numpy(), width)
        outputs.append(pd.DataFrame({
            "cr": grid[half:-half], "hemisphere": hemisphere,
            f"a{width}": windows @ smooth, f"v{width}": windows @ rate,
        }))
    return pd.concat(outputs, ignore_index=True)


def common_support(efficiency, activity):
    joined = efficiency.copy()
    for width in WINDOWS:
        joined = joined.merge(new_predictors(activity, width), on=KEYS, how="left", validate="one_to_one")
    columns = [f"{letter}{width}" for width in WINDOWS for letter in ("a", "v")]
    common = joined.dropna(subset=columns).copy()
    if not np.allclose(common.a7, common.activity_smoothed_g) or not np.allclose(
        common.v7, common.activity_rate_g_per_day
    ):
        raise ValueError("Seven-rotation predictors do not reproduce the primary series")
    ranges = {}
    keep = pd.Series(True, index=common.index)
    for cycle, hemisphere in CELLS:
        mask = (common.cycle == cycle) & (common.hemisphere == hemisphere)
        group = common[mask]
        for width in WINDOWS:
            a = group[f"a{width}"]
            is_rising = group[f"v{width}"] >= 0
            rise, decline = a[is_rising], a[~is_rising]
            if rise.empty or decline.empty:
                raise ValueError("No comparable phases")
            lo = max(rise.min(), decline.min())
            hi = min(rise.max(), decline.max())
            ranges[f"{cycle}{hemisphere}_{width}"] = [float(lo), float(hi)]
            keep &= ~mask | common[f"a{width}"].between(lo, hi)
    return common[keep].copy(), ranges


def contrasts(frame, bound):
    groups, ranges = {}, {}
    for width in WINDOWS:
        work = frame.assign(activity_smoothed_g=frame[f"a{width}"],
                            activity_rate_g_per_day=frame[f"v{width}"])
        groups[str(width)] = {"pooled": observed_estimate(work, 2, 12, bound)}
        ranges[str(width)] = {}
        for label, half in (("rising", work[work.activity_rate_g_per_day >= 0]),
                            ("declining", work[work.activity_rate_g_per_day < 0])):
            groups[str(width)][label] = observed_estimate(half, 2, 12, bound)
        for label, data in groups[str(width)].items():
            subset = work
            if label == "rising":
                subset = work[work.activity_rate_g_per_day >= 0]
            elif label == "declining":
                subset = work[work.activity_rate_g_per_day < 0]
            q25, q75 = np.quantile(subset.activity_rate_g_per_day.to_numpy() ** 2, [0.25, 0.75])
            ranges[str(width)][label] = [float(np.sqrt(q25)), float(np.sqrt(q75))]
    return groups, ranges


def by_block(model, efficiency):
    y = efficiency.efficiency_mm.to_numpy()
    errors_a = (y - model.cv_base @ y) ** 2
    errors_b = (y - model.cv_dynamic @ y) ** 2
    blocks = model.time // 12
    rows = []
    for block in np.unique(blocks):
        here = blocks == block
        reduced = np.linalg.lstsq(model.dynamic[~here], y[~here], rcond=None)[0]
        lo = model.start + block * 12
        rows.append(dict(cr_start=int(lo), cr_end=int(lo + 11), n=int(here.sum()),
                         contrast_without_mm=float(reduced[-1]),
                         heldout_sse_amplitude=float(errors_a[here].sum()),
                         heldout_sse_dynamic=float(errors_b[here].sum())))
    return rows


def inspect_map(cr, hemisphere, directory):
    path = directory / f"hmi.Synoptic_Mr.{cr}.fits"
    with fits.open(path) as hdus:
        hdu, = [hdu for hdu in hdus if hdu.is_image and hdu.header.get("NAXIS") == 2]
        hdr = hdu.header
        sine_lat = hdr["CRVAL2"] + (np.arange(hdu.data.shape[0]) + 1 - hdr["CRPIX2"]) * hdr["CDELT2"]
        direction = 1 if hemisphere == "N" else -1
        northward = sine_lat * direction
        band = hdu.data[(northward > 0) & (northward <= np.sin(np.deg2rad(LATITUDE_MAX)))]
        valid = np.isfinite(band)
        absolute = np.abs(band.astype(float))
        strong = np.where(valid & (absolute >= FIELD_MIN), absolute, 0)
        sectors = np.array([s.sum() for s in np.array_split(strong, 12, axis=1)])
        return dict(cr=int(cr), coverage=float(valid.mean()), activity_g=float(strong.sum() / valid.sum()),
                    strongest_sector_fraction=float(sectors.max() / sectors.sum()), sha256=sha(path))


def influential(model, frame, maps, activity):
    r = model.rate - model.base @ np.linalg.lstsq(model.base, model.rate, rcond=None)[0]
    shares = r ** 2 / (r @ r)
    cat = pd.read_csv(CATALOG, usecols="HARPNUM CR role phi_mx cycle cycle_state valid_bl npos nneg hemisphere s_bl".split())
    cat = cat.query("role != 'control' and valid_bl == 1 and npos >= 20 and nneg >= 20 and "
                    "phi_mx >= 1e21 and cycle_state != 'AMBIGUOUS' and cycle in [24, 25]")
    lookup = activity.set_index(KEYS)
    rows = []
    for index in np.argsort(-shares)[:5]:
        cell = frame.iloc[index]
        cr = int(cell.cr)
        hemisphere = cell.hemisphere
        p = cat[(cat.CR == cr) & (cat.hemisphere == hemisphere)]
        if len(p) != cell.n:
            raise ValueError("P1 subset disagrees with frozen cell")
        dominant_flux = p.loc[p.phi_mx.idxmax()]
        dominant_source = p.loc[p.s_bl.abs().idxmax()]
        images = [inspect_map(i, hemisphere, maps) for i in range(cr - 3, cr + 4)]
        for image in images:
            stored = lookup.loc[(image["cr"], hemisphere)]
            if not np.isclose(stored.activity_g, image["activity_g"], rtol=1e-12):
                raise ValueError("Magnetic activity recount disagrees")
        rows.append(dict(cr=cr, hemisphere=hemisphere, cycle=int(cell.cycle), leverage_share=float(shares[index]),
                         amplitude_g=float(cell.activity_smoothed_g), rate_g_per_day=float(cell.activity_rate_g_per_day),
                         n=int(cell.n), efficiency_mm=float(cell.efficiency_mm),
                         largest_flux_harp=int(dominant_flux.HARPNUM),
                         largest_flux_fraction=float(dominant_flux.phi_mx / p.phi_mx.sum()),
                         largest_source_harp=int(dominant_source.HARPNUM),
                         largest_abs_source_fraction=float(abs(dominant_source.s_bl) / p.s_bl.abs().sum()),
                         minimum_map_coverage=min(m["coverage"] for m in images),
                         largest_map_sector_fraction=max(m["strongest_sector_fraction"] for m in images),
                         maps=images))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    parser.add_argument("--out", type=Path)
    parser.add_argument("--maps", type=Path, default=MAP_DIR)
    args = parser.parse_args()
    if args.stage == "freeze":
        write_json(RECEIPT, {"inputs": sources(), "authorization": "si va bene procedi", "status": "post-result descriptive"})
        return
    if args.out is None:
        parser.error("--out is required")
    if json.loads(RECEIPT.read_text())["inputs"] != sources():
        raise ValueError("Frozen sources do not match")
    frame = pd.read_csv(EFFICIENCY)
    activity = pd.read_csv(ACTIVITY)
    model = Models(frame)
    bound = json.loads(CALIBRATION.read_text())["critical"]
    common, support_limits = common_support(frame, activity)
    sensitivity, iqr_limits = contrasts(common, bound)
    rate = frame.activity_rate_g_per_day
    cap = float(rate.abs().quantile(0.95))
    capped = frame.assign(activity_rate_g_per_day=rate.clip(-cap, cap))
    write_json(args.out, {
        "receipt_sha256": sha(RECEIPT),
        "blocks": by_block(model, frame),
        "common_support": {"ranges": support_limits, "rates_iqr_g_per_day": iqr_limits, "models": sensitivity},
        "cap_rate_95pct_g_per_day": cap,
        "capped": observed_estimate(capped, 2, 12, bound),
        "influential": influential(model, frame, args.maps, activity),
    })


if __name__ == "__main__":
    main()
