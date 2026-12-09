"""One synthetic bipolar field, evolved by the BL production LocalBox solver."""

import argparse
import csv
from pathlib import Path
import sys
import time

import numpy as np
from numpy.polynomial.legendre import leggauss

LAT_BOUNDS = (11.4, 18.6)
LON_BOUNDS = (-3.6, 3.6)
C_LAT = (12.6, 17.4)
C_LON = (-2.4, 2.4)
STEPS = (0.06, 0.03, 0.02)
DURATION_DAYS = 1.5
SIGMA_DEG = 0.18
HALF_SEPARATION_DEG = 0.24
AMPLITUDE_G = 500.0
MODES = ("rotation", "reference")
NODES, WEIGHTS = leggauss(4)


def initial_or_rotated_cell_means(box, elapsed_days, core):
    """Integrate the analytical field or its exact differential rotation over cells."""
    edges_s = np.sin(np.deg2rad(box.lat_e))
    center_s = (edges_s[:-1] + edges_s[1:]) / 2
    half_s = np.diff(edges_s) / 2
    field = np.zeros_like(box.A)
    for node_s, weight_s in zip(NODES, WEIGHTS):
        lat = np.rad2deg(np.arcsin(center_s + node_s * half_s))
        meridian_shift = elapsed_days * core.omega_rel_deg_day(lat)
        envelope = np.exp(-0.5 * ((lat - 15.0) / SIGMA_DEG) ** 2)
        for node_lon, weight_lon in zip(NODES, WEIGHTS):
            lon = box.lon + node_lon * box.step / 2
            x = lon[None, :] - meridian_shift[:, None]
            pos = np.exp(-0.5 * ((x - HALF_SEPARATION_DEG) / SIGMA_DEG) ** 2)
            neg = np.exp(-0.5 * ((x + HALF_SEPARATION_DEG) / SIGMA_DEG) ** 2)
            field += (weight_s * weight_lon / 4) * envelope[:, None] * (pos - neg)
    return AMPLITUDE_G * field


def area_mask(box):
    lat_ok = (box.lat >= C_LAT[0]) & (box.lat < C_LAT[1])
    lon_ok = (box.lon >= C_LON[0]) & (box.lon < C_LON[1])
    return lat_ok[:, None] & lon_ok[None, :]


def fluxes(box, field, mask=None):
    if mask is None:
        mask = np.ones(field.shape, dtype=bool)
    # Same threshold-free observables used in production on C.
    m = box.measures(field, mask, threshold=0.0)
    return m["phi_pos"], m["phi_neg"], m["phi_pos"] - m["phi_neg"]


def record(mode, step, box, initial, final, seconds):
    mask = area_mask(box)
    row = dict(mode=mode, step_deg=step, dt_s=box.dt, runtime_s=seconds)
    for label, region in (("C", mask), ("box", None)):
        before = fluxes(box, initial, region)
        after = fluxes(box, final, region)
        for i, name in enumerate(("positive", "negative_abs", "net")):
            row[f"{label}_{name}_initial_Mx"] = before[i]
            row[f"{label}_{name}_final_Mx"] = after[i]
        row[f"{label}_positive_loss_fraction"] = 1 - after[0] / before[0]
        row[f"{label}_negative_loss_fraction"] = 1 - after[1] / before[1]
        row[f"{label}_net_change_over_initial_unsigned"] = (after[2] - before[2]) / sum(before[:2])
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bl-root", required=True, type=Path)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--check-setup", action="store_true")
    actions.add_argument("--out", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.bl_root.resolve() / "python"))
    from sharpbl import sft_core as core
    from sharpbl.sft_local import LocalBox

    rows = []
    area_reference = None
    for step in STEPS:
        rotation = LocalBox(LAT_BOUNDS, LON_BOUNDS, step, meridional=False, diffusion=False)
        initial = initial_or_rotated_cell_means(rotation, 0, core)
        mask = area_mask(rotation)
        area = rotation.A[mask].sum()
        if area_reference is None:
            area_reference = area
        positive, negative, net = fluxes(rotation, initial, mask)
        if not (positive > 0 and abs(net) / (positive + negative) < 1e-12):
            raise ValueError(f"Synthetic dipole is not balanced at {step} degrees")
        if not np.isclose(area, area_reference, rtol=1e-12, atol=0):
            raise ValueError(f"Different physical area C at {step} degrees")
        print(f"{step:.2f}°: {rotation.ny} × {rotation.nx}, initial C flux ±{positive:.3e} Mx", flush=True)
        if args.check_setup:
            continue
        rows.append(record("rotation_exact_cell_mean", step, rotation, initial,
                           initial_or_rotated_cell_means(rotation, DURATION_DAYS, core), 0.0))
        for mode in MODES:
            box = rotation if mode == "rotation" else LocalBox(LAT_BOUNDS, LON_BOUNDS, step, **core.REFERENCE)
            start = time.monotonic()
            final = box.evolve(initial, DURATION_DAYS * 86400)
            row = record(mode, step, box, initial, final, time.monotonic() - start)
            print(f"{mode}: {row['runtime_s']:.1f} s", flush=True)
            rows.append(row)
    if args.out:
        with args.out.open("x", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
