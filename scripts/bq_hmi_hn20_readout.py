"""Readout of the BQ-HMI L2 fits with the time-varying Joy slope (v = HN20) next to the fits without it.

Reads only the saved summaries (SUMMARY.json, DIAGNOSTICS.csv) of reviews/BQ_HMI_HN20_20261202/L2_{MQ,M0}_hn20 and of the
reference fits reviews/BQ_HMI_OBSERVED_20261130/L2_{MQ,M0}; the activity interquartile range comes from the design
metadata. Order of the readout (as agreed with Codex): diagnostics and posterior predictive check first, then the
activity contrast in degrees of tilt at 16 deg between the 25th and 75th percentile of activity.

    .venv/bin/python scripts/bq_hmi_hn20_readout.py
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
NEW = ROOT / "reviews/BQ_HMI_HN20_20261202"
REF = ROOT / "reviews/BQ_HMI_OBSERVED_20261130"
LAT_C = 16.0


def load(d):
    s = json.loads((d / "SUMMARY.json").read_text())
    with (d / "DIAGNOSTICS.csv").open() as f:
        diag = list(csv.DictReader(f))
    return s, diag


def main():
    from sharpbl import bq_design
    a = bq_design.design_frame().A_monthly.to_numpy()
    iqr = float(np.quantile(a, 0.75) - np.quantile(a, 0.25))
    k = iqr * math.sin(math.radians(LAT_C))
    print(f"Attività: intervallo interquartile {iqr:.3f}; contrasto = β × {iqr:.3f} × sin {LAT_C:g}° = β × {k:.4f}\n")
    rows = []
    for label, d in (("MQ senza v", REF / "L2_MQ"), ("MQ con v HN20", NEW / "L2_MQ_hn20"), ("M0 senza v", REF / "L2_M0"), ("M0 con v HN20", NEW / "L2_M0_hn20")):
        if not (d / "SUMMARY.json").exists():
            print(f"{label}: non ancora disponibile ({d.name})")
            continue
        s, diag = load(d)
        fails = [r["quantity"] for r in diag if r["passes"] != "True"]
        ppc = s.get("ppc", {})
        line = dict(modello=label, diagnostica=f"{s['training_pass']}/{s['training_total']}" + (f" (falliscono: {', '.join(fails)})" if fails else ""),
                    ppc=ppc.get("state", "—") + (f" ({', '.join(ppc.get('warnings', []))})" if ppc.get("warnings") else ""))
        if "beta_ci95" in s:
            lo, hi = s["beta_ci95"]
            line["beta"] = f"{s['beta_median']:+.2f} [{lo:+.2f}; {hi:+.2f}], P(β<0) = {s['p_beta_negative']:.3f}"
            line["contrasto_16"] = f"{s['beta_median'] * k:+.2f}° [{lo * k:+.2f}; {hi * k:+.2f}]"
            line["larghezza_IC"] = hi - lo
        rows.append(line)
    for r in rows:
        print(" | ".join(f"{k_}: {v}" for k_, v in r.items() if k_ != "larghezza_IC"))
    mq = [r for r in rows if r["modello"].startswith("MQ") and "larghezza_IC" in r]
    if len(mq) == 2:
        print(f"\nLarghezza dell'intervallo al 95 % di β: {mq[0]['larghezza_IC']:.2f} senza v, {mq[1]['larghezza_IC']:.2f} con v HN20 "
              f"(rapporto {mq[1]['larghezza_IC'] / mq[0]['larghezza_IC']:.2f}).")
        print("Lettura: il contrasto si legge solo se la diagnostica passa; lo stato del controllo predittivo P2 accompagna la stima.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
