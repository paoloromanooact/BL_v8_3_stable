"""Read the two frozen tilt comparisons and count the matched sample without refitting."""
import argparse
import json
import math

import pandas as pd
import tilt_within_harp_local as analysis


def matched_support(table):
    h = analysis.harp_table()
    hold = analysis.holdout_families(h)
    sample = analysis.sample(table.assign(sintilt=0.), h, analysis.flux_max_time(h.index),
                             analysis.MAIN_WIN, set(h.family_id) - hold)
    by_phase = sample.dropna(subset=["A"]).groupby(["HARPNUM", "A"]).size().unstack(fill_value=0)
    paired = by_phase.reindex(columns=[0., 1.], fill_value=0)
    paired = paired[(paired >= 2).all(axis=1)]
    return dict(n_epochs=len(sample), n_harps=int(sample.HARPNUM.nunique()),
                n_clusters=int(sample.cluster.nunique()), paired_harps=len(paired),
                paired_pre=int(paired[0.].sum()), paired_post=int(paired[1.].sum()))


def line(label, result):
    if result["status"] != "valido":
        return f"{label} · intervallo non valido"
    estimate = result["estimate"]
    low, high = result["ci95_pivot"]
    if not all(map(math.isfinite, (low, high, estimate))) or low > high:
        raise ValueError(f"{label}: malformed result interval")
    level = {"calibrato": "calibrato", "descrittivo": "descrittivo"}[result["qualifica"]]
    return (f"{label} · {estimate:+.2f}° [{low:+.2f}°; {high:+.2f}°] al 95%, "
            f"{level}. L’intervallo {'include' if low <= 0 <= high else 'esclude'} lo zero.")


def report(res, support):
    main = res["estimates"]["main_40"]
    for field in ("n_epochs", "n_harps", "n_clusters"):
        if main[field] != support[field]:
            raise ValueError(f"Mismatch in main sample: {field}")
    print("Variazioni del tilt a 16° per una decade di flusso")
    print(line("Pendenza entro HARP", main["C_w"]))
    print(line("Differenza di pendenza dopo meno prima, stesse HARP", main["C_timing_same"]))
    print(line("Pendenza fra HARP", main["C_b"]))
    print(f"Campione principale · {support['n_harps']} HARP, {support['n_epochs']} epoche")
    print(f"Confronto fra momenti · {support['paired_harps']} HARP, "
          f"{support['paired_pre']} epoche prima o al massimo e {support['paired_post']} dopo")
    for key in ("C_w", "C_timing_same"):
        power = res["calibration"]["contrasts"].get(key, {}).get("power")
        if power:
            print(f"{key} · effetto simulato previsto dal protocollo: "
                  f"{power['rejections']} rilevazioni, {power['valid']} intervalli validi")


def selftest():
    valid = dict(status="valido", estimate=2.2, ci95_pivot=[.4, 4.], qualifica="calibrato")
    descriptive = dict(status="valido", estimate=1.5, ci95_pivot=[-3.1, 6.1], qualifica="descrittivo")
    invalid = dict(status="non_valido")
    assert "esclude lo zero" in line("prova", valid) and "calibrato" in line("prova", valid)
    assert "include lo zero" in line("prova", descriptive) and "descrittivo" in line("prova", descriptive)
    assert "intervallo non valido" in line("prova", invalid)
    selected = pd.read_csv(analysis.SEL)
    synthetic = selected.assign(status="ok", valid_bl=1, npos=50, nneg=50,
                                phi_mx=selected.USFLUX / 2., lat_mean_deg=selected.LAT_FWT)
    support = matched_support(synthetic)
    assert support["paired_harps"] > 0 and support["paired_harps"] < support["n_harps"]
    assert support["paired_pre"] >= 2 * support["paired_harps"]
    assert support["paired_post"] >= 2 * support["paired_harps"]
    print("Selftest OK; solo geometrie sintetiche, con gli stessi metadati e filtri:", support)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        selftest()
        return
    path = analysis.OUTD / "RESULT.json"
    if not path.exists():
        raise SystemExit("Risultato non ancora disponibile")
    meta = json.loads((analysis.OUTD / "EPOCHS_META.json").read_text())
    if meta["receipt_sha256"] != analysis.sha(analysis.FREEZE):
        raise SystemExit("Il risultato non corrisponde alla ricevuta")
    cols = ["HARPNUM", "T_REC", "status", "valid_bl", "npos", "nneg", "LON_FWT", "LAT_FWT",
            "phi_mx", "lat_mean_deg"]
    support = matched_support(pd.read_csv(analysis.EPOCHS, usecols=cols))
    report(json.loads(path.read_text()), support)


if __name__ == "__main__":
    main()
