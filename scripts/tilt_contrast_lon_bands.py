"""3a-b, descriptive: where does the within-minus-between tilt contrast drop from +-40 to +-50 deg? Protocol
docs/PROTOCOL_TILT_FLUX_LON_SYNTH_DRAFT.md §2 (draft; frozen text docs/PROTOCOL_TILT_FLUX_LON_SYNTH.md). No threshold, no
verdict: band regressions change composition and leverage, so on their own they do not isolate the cause (Codex).

Samples as in 3a (scripts/tilt_disk_artefact_synth.py, unchanged): non-held-out families; C = +-40 deg (2217 regions), W =
+-50 deg restricted to the HARPs of C; estimator of the daily run (archived module, unchanged). The main comparison and its
paired interval are the archived ones (SENSIBILITA.json) and are reported as the reference, not recomputed as a new outcome.
Per |LON| band [0, 20), [20, 40), [40, 50] on W: regions and epochs; within-HARP SD of log10 P1 (ell centred on the HARP mean
inside the band) and leverage sum s^2 (ell - ellbar_h)^2; regions in more than one band; C_w with the band's epochs only, on
the regions with >= 2 epochs in the band (NaN if rank deficient, never replaced). C_b is not estimated by band. Contributions
to the C/W difference: for the regions with epochs at 40-50 deg, C_w with and without those epochs.

    OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/tilt_contrast_lon_bands.py --selftest     # synthetic tilts only
    OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/tilt_contrast_lon_bands.py --run          # after the freeze; reads the tilt
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import tilt_disk_artefact_synth as A  # noqa: E402  (frozen 3a script, unchanged)

PROTOCOL = ROOT / "docs/PROTOCOL_TILT_FLUX_LON_SYNTH.md"
FREEZE = ROOT / "docs/PROTOCOL_TILT_FLUX_LON_SYNTH_FREEZE.json"
OUT = ROOT / "results/TILT_CONTRAST_LON_BANDS"
BANDS = ((0.0, 20.0, "[0,20)"), (20.0, 40.0, "[20,40)"), (40.0, 50.0, "[40,50]"))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def band_of(lon):
    a = np.abs(np.asarray(lon, float))
    lab = np.full(len(a), "", dtype=object)
    for lo, hi, name in BANDS:
        lab[(a >= lo) & ((a < hi) if hi < 50.0 else (a <= hi))] = name
    return lab


def band_table(d, W):
    """One row per band (descriptive)."""
    lab = band_of(W.LON_FWT)
    nb = pd.Series(lab).groupby(W.HARPNUM.to_numpy()).nunique()
    rows = []
    for _, _, name in BANDS:
        sub = W[lab == name]
        g = sub.HARPNUM.to_numpy()
        ell, s = sub.ell.to_numpy(float), sub.s.to_numpy(float)
        dev = d._demean(g, ell)[0] if len(sub) else np.array([])
        cnt = sub.groupby("HARPNUM").HARPNUM.transform("size")
        sub2 = sub[cnt.to_numpy() >= 2]
        cw = d.within(sub2)["C_w"] if len(sub2) else np.nan
        rows.append(dict(band=name, n_epochs=int(len(sub)), n_regions=int(sub.HARPNUM.nunique()),
                         sd_within_ell=float(dev.std()) if len(dev) else np.nan, leverage=float(((s * dev) ** 2).sum()) if len(dev) else 0.0,
                         n_regions_ge2=int(sub2.HARPNUM.nunique()), n_epochs_ge2=int(len(sub2)),
                         C_w_band=float(cw) if np.isfinite(cw) else np.nan, C_w_status="valido" if np.isfinite(cw) else "rango_insufficiente_o_pochi_dati"))
    return pd.DataFrame(rows), dict(regions_in_more_than_one_band=int((nb > 1).sum()), regions_total=int(len(nb)),
                                    regions_by_number_of_bands={str(k): int(v) for k, v in nb.value_counts().sort_index().items()})


def contributions(d, C, W):
    """For the regions with epochs at 40-50 deg: C_w on their +-50 epochs (with) and on their +-40 epochs (without)."""
    h40 = set(W.HARPNUM[np.abs(W.LON_FWT) > 40.0])
    w_with, w_without = W[W.HARPNUM.isin(h40)], C[C.HARPNUM.isin(h40)]
    rest_w, rest_c = W[~W.HARPNUM.isin(h40)], C[~C.HARPNUM.isin(h40)]
    rows = []
    for lab, e in (("regions_with_40_50_epochs__with_them", w_with), ("regions_with_40_50_epochs__without_them", w_without),
                   ("other_regions__W", rest_w), ("other_regions__C", rest_c), ("all__W", W), ("all__C", C)):
        cw = d.within(e)["C_w"] if len(e) else np.nan
        rows.append(dict(subset=lab, n_regions=int(e.HARPNUM.nunique()), n_epochs=int(len(e)), C_w=float(cw) if np.isfinite(cw) else np.nan))
    return pd.DataFrame(rows)


def reference():
    s = json.loads(A.SENS.read_text())
    return dict(C40=s["40"]["P1"]["C_w_minus_C_b"]["estimate"], C50_same_HARP=s["50_same_HARP"]["P1"]["C_w_minus_C_b"]["estimate"],
                paired_shift=s["paired_window_comparison"]["P1"]["estimate"], paired_shift_ci95=s["paired_window_comparison"]["P1"]["ci95_pivot"],
                C_w_40=s["40"]["P1"]["C_w"]["estimate"], C_w_50=s["50_same_HARP"]["P1"]["C_w"]["estimate"],
                C_b_40=s["40"]["P1"]["C_b"]["estimate"], C_b_50=s["50_same_HARP"]["P1"]["C_b"]["estimate"], source=str(A.SENS.relative_to(ROOT)))


def gate():
    probs = []
    if not (PROTOCOL.exists() and FREEZE.exists()):
        return ["protocol not frozen"]
    fz = json.loads(FREEZE.read_text())
    if sha(PROTOCOL) != fz.get("sha256"):
        probs.append("protocol text differs from the receipt")
    for k, p in (("script_3ab_sha256", Path(__file__)), ("script_3a_sha256", Path(A.__file__)), ("module_sha256", A.MODULE),
                 ("epochs_sha256", A.EPOCHS), ("sens_sha256", A.SENS)):
        if sha(p) != fz.get(k):
            probs.append(f"{p.name} differs from the receipt")
    fc = str(fz.get("freeze_commit", ""))
    anc = len(fc) == 40 and subprocess.run(["git", "merge-base", "--is-ancestor", fc, "HEAD"], cwd=ROOT).returncode == 0
    if not anc:
        probs.append("freeze commit missing or not a full SHA ancestor of HEAD")
    st = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT, capture_output=True, text=True)
    if st.returncode != 0 or st.stdout.strip():
        probs.append("tracked tree not clean")
    if OUT.exists():
        probs.append("output directory exists (single run)")
    return probs


def run():
    probs = gate()
    if probs:
        sys.exit("gate: " + "; ".join(probs))
    d = A.load_module()
    C, W, _, _ = A.samples(d)
    good, info = A.check_inputs(d, C, W)
    if not good:
        sys.exit(f"input check failed: {info}")
    bands, multi = band_table(d, W)
    contr = contributions(d, C, W)
    tmp = OUT.parent / (OUT.name + ".tmp")
    tmp.mkdir(parents=True)
    bands.to_csv(tmp / "BANDS.csv", index=False)
    contr.to_csv(tmp / "CONTRIBUTIONS.csv", index=False)
    meta = dict(protocol_sha256=sha(PROTOCOL), script_sha256=sha(__file__), script_3a_sha256=sha(A.__file__), input_check=info,
                reference_archived=reference(), multi_band=multi, reading="descrittivo, senza soglie e senza verdetto (protocollo §2)",
                git_head=subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip())
    meta["products_sha256"] = {p.name: sha(p) for p in sorted(tmp.iterdir())}
    (tmp / "META.json").write_text(json.dumps(meta, indent=2, default=float) + "\n")
    tmp.rename(OUT)
    print(bands.round(3).to_string(index=False))
    print(contr.round(3).to_string(index=False))


def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    d = A.load_module()
    C, W, _, cw = A.samples(d)
    npar = json.loads(A.RESULT.read_text())["noise"]
    d.GENERATORS["_3ab"] = dict(beta_pre=19.82, beta_post=19.82, beta_b=6.0)
    y = d.simulate(W, npar, "_3ab", np.random.default_rng(1))                   # synthetic tilts: the observed y is replaced
    W, C = W.assign(y=y), C.assign(y=y[cw])
    lab = band_of(W.LON_FWT)
    ok("bands partition W (every epoch in exactly one band, 50 deg included)", (lab != "").all() and len(set(lab)) == 3,
       pd.Series(lab).value_counts().to_dict())
    bands, multi = band_table(d, W)
    ok("band counts add up to W", bands.n_epochs.sum() == len(W))
    sub = W[lab == "[20,40)"]
    dev = sub.ell - sub.groupby("HARPNUM").ell.transform("mean")
    ok("leverage = sum s^2 (ell - ellbar_h)^2 inside the band", abs(bands.set_index("band").loc["[20,40)", "leverage"] - float(((sub.s * dev) ** 2).sum())) < 1e-8)
    ok("regions in more than one band counted", 0 < multi["regions_in_more_than_one_band"] <= multi["regions_total"], multi)
    contr = contributions(d, C, W).set_index("subset")
    ok("contributions: 'all' rows equal the estimator on C and W", abs(contr.loc["all__W", "C_w"] - d.within(W)["C_w"]) < 1e-12
       and abs(contr.loc["all__C", "C_w"] - d.within(C)["C_w"]) < 1e-12)
    ok("contributions: the two partitions cover C and W", contr.loc["regions_with_40_50_epochs__with_them", "n_epochs"]
       + contr.loc["other_regions__W", "n_epochs"] == len(W) and contr.loc["regions_with_40_50_epochs__without_them", "n_epochs"]
       + contr.loc["other_regions__C", "n_epochs"] == len(C))
    tiny = W[W.HARPNUM.isin(W.HARPNUM.unique()[:2])]
    ok("too few regions -> NaN with status, never replaced", np.isnan(band_table(d, tiny)[0].C_w_band).all())
    ok("reference read from the archived SENSIBILITA.json (not recomputed)", abs(reference()["paired_shift"] + 2.1668) < 1e-3, reference()["paired_shift"])
    ok("gate refuses before the freeze", gate() == ["protocol not frozen"])
    print(bands.round(3).to_string(index=False))
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--run", action="store_true")
    a = ap.parse_args()
    sys.exit(0 if selftest() else 1) if a.selftest else run()
