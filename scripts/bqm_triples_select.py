"""BQ-M triples: selection of the main sample of docs/PROTOCOL_BQM_TERNE_DRAFT.md §2, metadata only.

The 19 candidate MWO-MDI-HMI triples of Codex (reviews/CODEX_TMP_20261207_bqm_matching/TERNE_DA_ACQUISIRE.csv) are
matched to the certified MDI-HMI arcs of the inventory (mdi_hmi_second_sample_select.real_arcs, category certified_both)
on (TARPNUM, HARPNUM, T_REC SMARP, T_REC HMI); the matched ones form the sample, written as selection/PAIRS.csv with the
columns of the second MDI-HMI sample (so that the frozen download and comparison code reads it unchanged), plus
selection/TRIPLES.csv with the MWO time and the reason of every exclusion.

    .venv/bin/python scripts/bqm_triples_select.py --out data/sharp/metadata_inventory_mdi/bqm_triples_20261207
"""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "python")]
import mdi_hmi_footprint_mu as fm  # noqa: E402
import mdi_hmi_second_sample_select as S  # noqa: E402

CAND = ROOT / "reviews/CODEX_TMP_20261207_bqm_matching/TERNE_DA_ACQUISIRE.csv"
PREFIX = "BQM_TRIPLES_V1"
COLS = ["slot", "stratum", "TARPNUM", "HARPNUM", "smarp_series", "smarp_record", "hmi_series", "hmi_record", "component",
        "pair_sha256", "quality_mdi", "quality_hmi", "npix_smarp", "npix_hmi", "hmi_lon_abs_deg", "dt_obs_abs_s"]
EXPECTED_NOAA = [11066, 11067, 11068, 11072, 11073, 11075, 11076, 11092, 11095, 11098, 11102, 11109, 11111]


def pair_key(t, h):
    return hashlib.sha256(f"{PREFIX}|{int(t)}|{int(h)}".encode("ascii")).hexdigest()


def select():
    arcs = {(a["TARPNUM"], a["HARPNUM"], a["T_REC_smarp"], a["T_REC_hmi"]): a for a in S.real_arcs()}
    cand = pd.read_csv(CAND).sort_values(["day_utc", "noaa"]).reset_index(drop=True)
    pairs, triples = [], []
    for r in cand.itertuples():
        k = (str(int(r.TARPNUM)), str(int(r.HARPNUM)), fm.normtime(r.T_REC), fm.normtime(r.T_REC_HMI))
        a = arcs.get(k)
        status = "selected" if a is not None and a["certified"] else ("arc_not_certified" if a is not None else "no_audit_arc")
        triples.append(dict(noaa=int(r.noaa), TARPNUM=k[0], HARPNUM=k[1], T_REC_smarp=k[2], T_REC_hmi=k[3], mwo_time_utc=r.mwo_time_utc,
                            dt_mwo_hmi_min=float(r.dt_hmi_mwo_min), dt_hmi_mdi_min=float(r.dt_hmi_mdi_min), status=status))
        if status != "selected":
            continue
        pairs.append(dict(slot=len(pairs) + 1, stratum=a["stratum"], TARPNUM=k[0], HARPNUM=k[1], smarp_series="mdi.smarp_cea_96m",
                          smarp_record=f"{k[0]}|{k[2]}", hmi_series="hmi.sharp_cea_720s", hmi_record=f"{k[1]}|{k[3]}",
                          component=a["component"], pair_sha256=pair_key(k[0], k[1]), quality_mdi=a["quality_mdi"], quality_hmi="0x00000000",
                          npix_smarp=a["npix_smarp"], npix_hmi=a["npix_hmi"], hmi_lon_abs_deg=a["abslon"], dt_obs_abs_s=a["abs_dt"]))
        triples[-1]["slot"] = pairs[-1]["slot"]
    return pairs, triples


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    sel = a.out / "selection"
    if (sel / "PAIRS.csv").exists():
        raise SystemExit("refusing to overwrite an existing selection")
    pairs, triples = select()
    noaa = sorted(t["noaa"] for t in triples if t["status"] == "selected")
    if noaa != EXPECTED_NOAA:
        raise SystemExit(f"selection differs from the draft protocol: {noaa}")
    sel.mkdir(parents=True)
    with (sel / "PAIRS.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(pairs)
    pd.DataFrame(triples).to_csv(sel / "TRIPLES.csv", index=False, lineterminator="\n")
    rc = dict(n=len(pairs), noaa=noaa, excluded={t["noaa"]: t["status"] for t in triples if t["status"] != "selected"},
              pairs_sha256=hashlib.sha256((sel / "PAIRS.csv").read_bytes()).hexdigest(),
              triples_sha256=hashlib.sha256((sel / "TRIPLES.csv").read_bytes()).hexdigest(),
              candidates_sha256=hashlib.sha256(CAND.read_bytes()).hexdigest(),
              script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (sel / "RECEIPT.json").write_text(json.dumps(rc, indent=2) + "\n")
    print(json.dumps(rc, indent=1))


if __name__ == "__main__":
    main()
