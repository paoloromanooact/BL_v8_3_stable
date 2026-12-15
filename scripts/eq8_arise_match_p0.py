#!/usr/bin/env python3
"""Equation (8), pilot P0: match ARISE v4.0 regions to our primary HARPs by rotation and position only.

Run from the BL repository root.
  selftest                       synthetic checks only (no catalogue is read)
  freeze --approval "<text>"     write the P0 receipt (protocol, code and input fingerprints)
  run                            match, write MATCH_TABLE.csv, YEATES_PHASE0.csv and MATCH_SUMMARY.json

Blind split: from ARISE only CR, Label, Lat(whole) and Lon(whole) (sheet columns A, B, G, H) are parsed; dipoles,
fluxes, areas and polarity positions are never read. From Yeates 2020 only columns 1-5. Docs:
docs/PROTOCOL_EQ8_ARISE_MATCH_P0.md.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile

import numpy as np
import pandas as pd

PROTOCOL = Path("docs/PROTOCOL_EQ8_ARISE_MATCH_P0.md")
ARISE_DIR = Path("/storage/shared/gianluca/ARISE/A-live-homogeneous-database-of-solar-active-regions-4.0")
ARISE_MAIN = ARISE_DIR / "database_remove_repeat_ARs.xlsx"
ARISE_ALL = ARISE_DIR / "database_allARs.xlsx"
YEATES = Path("/storage/shared/gianluca/YEATES2020/bmrsharps_evol.txt")
YEATES_SHA = "483c078b1b7ff9b3ced58ba318d0b436764c3a164763f71770cd879ff03e6dd9"
CATALOG = Path("results/P1/P1_SBL_CATALOG_BY_HARP.csv")
ROWS_R1 = Path("results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv")
OUT = Path("results/EQ8_HMI/ARISE_P0")
RECEIPT = OUT / "FREEZE_P0.json"
CR_SYNODIC = 27.2752316  # as scripts/eq8_hmi_r1_prechecks.py
CR_EPOCH_JD = 2398140.2270
CR_RANGE = (2097, 2303)  # HMI part of ARISE v4.0
THETA_MAX = 4.0
THETA_SENSITIVITY = (3.0, 6.0)
SEPARATION = 2.0
WINDOW = 30.0  # degrees of unwrapped longitude considered as candidates
ARISE_COLUMNS = {"A": "CR", "B": "Label", "G": "lat", "H": "lon"}
ARISE_HEADER = ["CR", "Label", "Lat(whole)", "Lon(whole)"]
OUR_COLUMNS = ["HARPNUM", "T_REC", "role", "key_CAR_ROT", "key_CRLN_OBS", "lat_mean_deg", "lon_mean_stony",
               "family_id", "family_rank", "first_seen_on_disk", "cycle"]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ----------------------------------------------------------------------------- readers

def read_arise(path):
    """Parse only sheet columns A, B, G, H of the first worksheet; row 1 is a note, row 2 the header."""
    with zipfile.ZipFile(path) as z:
        strings = [re.sub(r"<[^>]+>", "", s) for s in
                   re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
        sheet = z.read("xl/worksheets/sheet1.xml").decode()
    rows = []
    for row in re.findall(r"<row [^>]*>(.*?)</row>", sheet, re.S):
        values = {}
        for ref, attrs, body in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', row, re.S):
            if ref not in ARISE_COLUMNS:
                continue
            v = re.search(r"<v>(.*?)</v>", body or "")
            v = v.group(1) if v else None
            values[ARISE_COLUMNS[ref]] = strings[int(v)] if v is not None and 't="s"' in attrs else v
        rows.append(values)
    header = [rows[1].get(k) for k in ARISE_COLUMNS.values()]
    if header != ARISE_HEADER:
        raise ValueError(f"Unexpected ARISE header {header}")
    frame = pd.DataFrame(rows[2:]).astype({"CR": int, "Label": int, "lat": float, "lon": float})
    if frame.duplicated(["CR", "Label"]).any():
        raise ValueError("ARISE (CR, Label) is not unique")
    frame["X"] = frame.CR + (1 - frame.lon / 360)
    return frame


def read_yeates(path=YEATES):
    if sha(path) != YEATES_SHA:
        raise ValueError("Yeates 2020 file differs from the registered copy")
    y = pd.read_csv(path, sep=r"\s+", skiprows=8, header=None, usecols=[0, 1, 2, 3, 4],
                    names=["SHARP", "NOAA", "date", "lat", "lon"])
    if len(y) != 1090:
        raise ValueError("Yeates 2020 row count differs from the header (1090)")
    jd = pd.to_datetime(y.date).map(pd.Timestamp.to_julian_date) + 0.5  # noon UTC
    rot = (jd.to_numpy() - CR_EPOCH_JD) / CR_SYNODIC
    frac = 1 - y.lon.to_numpy() / 360
    # The region crossed the central meridian on that day: choose the rotation that puts X nearest to it.
    y["X"] = np.round(rot - frac) + frac
    return y


def read_ours():
    c = pd.read_csv(CATALOG, usecols=OUR_COLUMNS)
    c = c[c.role.isin(["primary", "both"])].drop(columns="role")
    if c.HARPNUM.duplicated().any():
        raise ValueError("More than one primary record per HARP")
    c = c.rename(columns={"lat_mean_deg": "lat"})
    c["X"] = c.key_CAR_ROT - c.lon_mean_stony / 360
    c["lon"] = (c.key_CRLN_OBS + c.lon_mean_stony) % 360
    c["CR_syn"] = np.floor(c.X).astype(int)
    return c.reset_index(drop=True)


# ----------------------------------------------------------------------------- matcher

def theta_matrix(left, right):
    """Great-circle angle (deg) on the unwrapped longitude axis; NaN outside the candidate window."""
    dl = 360 * (left.X.to_numpy()[:, None] - right.X.to_numpy()[None, :])
    p1 = np.radians(left.lat.to_numpy())[:, None]
    p2 = np.radians(right.lat.to_numpy())[None, :]
    cos = np.sin(p1) * np.sin(p2) + np.cos(p1) * np.cos(p2) * np.cos(np.radians(dl))
    theta = np.degrees(np.arccos(np.clip(cos, -1, 1)))
    return np.where(np.abs(dl) <= WINDOW, theta, np.nan)


def second_nearest(theta, axis):
    filled = np.where(np.isnan(theta), np.inf, theta)
    return np.sort(filled, axis=axis).take(1, axis=axis) if theta.shape[axis] > 1 else np.full(theta.shape[1 - axis], np.inf)


def match(left, right, theta_max=THETA_MAX):
    """Classes from the number of candidates within theta_max (left = HARP side, right = catalogue side).

    1:1 pairs have exactly one candidate on both sides; they are 'net' if the second-nearest candidate on both sides
    (within the window) is at least theta + SEPARATION, else 'ambiguous'. A left row with two or more right candidates
    is '1:n'; a left row whose only candidate has two or more left candidates is 'n:1'. Right rows mirror this.
    """
    theta = theta_matrix(left, right)
    edge = np.nan_to_num(theta, nan=np.inf) <= theta_max
    deg_l, deg_r = edge.sum(axis=1), edge.sum(axis=0)
    second_l, second_r = second_nearest(theta, 1), second_nearest(theta, 0)
    lcls = np.full(len(left), "none", dtype=object)
    rcls = np.full(len(right), "none", dtype=object)
    partner_l = np.full(len(left), -1)
    th1 = np.full(len(left), np.nan)
    for i in np.flatnonzero(deg_l >= 1):
        js = np.flatnonzero(edge[i])
        if len(js) >= 2:
            lcls[i] = "1:n"
            continue
        j = js[0]
        if deg_r[j] >= 2:
            lcls[i] = "n:1"
            continue
        t = theta[i, j]
        net = second_l[i] >= t + SEPARATION and second_r[j] >= t + SEPARATION
        lcls[i] = rcls[j] = "net" if net else "ambiguous"
        partner_l[i], th1[i] = j, t
    for j in np.flatnonzero(deg_r >= 1):
        if rcls[j] != "none":
            continue
        rcls[j] = "n:1" if deg_r[j] >= 2 else "1:n"
    return dict(left_class=lcls, right_class=rcls, partner=partner_l, theta1=th1,
                second_left=second_l, second_right=second_r)


def wilson(k, n, z=1.959964):
    if n == 0:
        return [None, None]
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [float(centre - half), float(centre + half)]


# ----------------------------------------------------------------------------- run

def phase0(ours, theta_max):
    y = read_yeates()
    m = match(ours, y, theta_max)
    net = np.flatnonzero(m["left_class"] == "net")
    wrong = int((ours.HARPNUM.to_numpy()[net] != y.SHARP.to_numpy()[m["partner"][net]]).sum())
    true_net = set(ours.HARPNUM.to_numpy()[net][ours.HARPNUM.to_numpy()[net] == y.SHARP.to_numpy()[m["partner"][net]]])
    in_ours = y.SHARP.isin(ours.HARPNUM)
    missed = int((in_ours & ~y.SHARP.isin(true_net)).sum())
    table = pd.DataFrame(dict(SHARP=y.SHARP, class_=m["right_class"], in_our_catalogue=in_ours))
    return table, dict(theta_max=theta_max, yeates=len(y), yeates_in_our_catalogue=int(in_ours.sum()),
                       net_pairs=len(net), wrong_net=wrong, error_rate=wrong / len(net) if len(net) else None,
                       error_wilson=wilson(wrong, len(net)), missed_true=missed,
                       right_classes=pd.Series(m["right_class"]).value_counts().to_dict())


def coverage(frame, mask, by):
    out = {}
    for key, g in frame[mask].groupby(by, observed=True):
        out[str(key)] = dict(n=len(g), net=int(g.is_net.sum()), share=float(g.is_net.mean()))
    shares = [v["share"] for v in out.values()]
    return dict(groups=out, max_difference=float(max(shares) - min(shares)) if shares else None)


def run():
    verify_receipt()
    ours = read_ours()
    arise = read_arise(ARISE_MAIN)
    arise = arise[arise.CR.between(*CR_RANGE)].reset_index(drop=True)
    ours = ours[ours.CR_syn.between(*CR_RANGE)].reset_index(drop=True)
    every = read_arise(ARISE_ALL)
    removed = every.merge(arise[["CR", "Label", "lat", "lon"]], how="left", indicator=True)
    removed = removed[removed._merge == "left_only"].drop(columns="_merge")
    summary = dict(perimeter_cr=CR_RANGE, our_primary_harps=len(ours), arise_regions=len(arise),
                   arise_all_removed_in_perimeter=int(removed.CR.between(*CR_RANGE).sum()), levels={})
    r1 = pd.read_csv(ROWS_R1, usecols=["HARPNUM", "T_REC", "T0", "R7", "hemisphere", "cycle"])
    for theta_max in (THETA_MAX, *THETA_SENSITIVITY):
        m = match(ours, arise, theta_max)
        table = ours[["HARPNUM", "T_REC", "CR_syn", "X", "lat", "lon", "family_id", "family_rank",
                      "first_seen_on_disk", "cycle"]].copy()
        table["class"] = m["left_class"]
        table["theta1"] = m["theta1"]
        table["second_harp_side"] = m["second_left"]
        p = m["partner"]
        table["arise_CR"] = np.where(p >= 0, arise.CR.to_numpy()[np.maximum(p, 0)], -1)
        table["arise_Label"] = np.where(p >= 0, arise.Label.to_numpy()[np.maximum(p, 0)], -1)
        table["second_arise_side"] = np.where(p >= 0, m["second_right"][np.maximum(p, 0)], np.nan)
        # Stage: a pass removed from the main file one rotation before or after, at the same place.
        adj = removed.copy()
        flag = np.zeros(len(table), bool)
        for shift in (-1, 1):
            moved = adj.assign(X=adj.X - shift)
            th = theta_matrix(arise.iloc[np.maximum(p, 0)].reset_index(drop=True), moved)
            flag |= (np.nan_to_num(th, nan=np.inf) <= theta_max).any(axis=1) & (p >= 0)
        table["arise_adjacent_removed"] = flag
        y_table, y_summary = phase0(ours, theta_max)
        sel = r1.merge(table[["HARPNUM", "T_REC", "class"]], on=["HARPNUM", "T_REC"], how="left", validate="one_to_one")
        in_perimeter = sel["class"].notna().to_numpy()
        sel["is_net"] = sel["class"].eq("net")
        sel["T0_tercile"] = pd.qcut(sel.T0.where(in_perimeter), 3, labels=["low", "mid", "high"])
        sel["R7_tercile"] = pd.qcut(sel.R7.where(in_perimeter), 3, labels=["low", "mid", "high"])
        level = dict(phase0=y_summary,
                     harp_classes=table["class"].value_counts().to_dict(),
                     arise_classes=pd.Series(m["right_class"]).value_counts().to_dict(),
                     theta1_net_quantiles=np.nanquantile(table.theta1[table["class"] == "net"], [.05, .5, .95]).tolist(),
                     family_rank_net=table.family_rank[table["class"] == "net"].value_counts().sort_index().to_dict(),
                     family_rank_unmatched=table.family_rank[table["class"] == "none"].value_counts().sort_index().to_dict(),
                     net_with_adjacent_removed=int(table.arise_adjacent_removed[table["class"] == "net"].sum()),
                     r1_regions=len(sel), r1_in_perimeter=int(in_perimeter.sum()),
                     r1_net=int(sel.is_net[in_perimeter].sum()),
                     r1_net_share=float(sel.is_net[in_perimeter].mean()),
                     coverage_T0=coverage(sel, in_perimeter, "T0_tercile"),
                     coverage_R7=coverage(sel, in_perimeter, "R7_tercile"),
                     coverage_hemisphere=coverage(sel, in_perimeter, "hemisphere"),
                     coverage_cycle=coverage(sel, in_perimeter, "cycle"))
        if theta_max == THETA_MAX:
            e = y_summary["error_wilson"][1]
            level["feasible"] = dict(
                a_phase0_error=bool(y_summary["error_rate"] is not None and y_summary["error_rate"] <= .05 and e <= .08),
                b_r1_coverage=bool(level["r1_net_share"] >= .5),
                c_balance=bool(max(level[k]["max_difference"] for k in ("coverage_T0", "coverage_R7", "coverage_hemisphere")) <= .15))
            level["feasible"]["all"] = all(level["feasible"].values())
            table.to_csv(OUT / "MATCH_TABLE.csv", index=False)
            y_table.to_csv(OUT / "YEATES_PHASE0.csv", index=False)
        summary["levels"][f"theta_max_{theta_max:g}"] = level
    summary["match_table_sha256"] = sha(OUT / "MATCH_TABLE.csv")
    (OUT / "MATCH_SUMMARY.json").write_text(json.dumps(summary, indent=2, default=int) + "\n")
    print(json.dumps(summary["levels"][f"theta_max_{THETA_MAX:g}"]["feasible"]))


def inputs():
    return {str(p): sha(p) for p in (PROTOCOL, Path(__file__).resolve().relative_to(Path.cwd()), ARISE_MAIN, ARISE_ALL,
                                      YEATES, CATALOG, ROWS_R1)}


def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("P0 freeze requires the final protocol and Gianluca's written approval")
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as f:
        json.dump(dict(stage="EQ8_ARISE_P0", approval=approval, sha256=inputs()), f, indent=2)
        f.write("\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("P0 refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    if r.get("stage") != "EQ8_ARISE_P0" or not r.get("approval", "").strip() or r.get("sha256") != inputs():
        raise SystemExit("P0 refused: receipt or fingerprints differ")


# ----------------------------------------------------------------------------- selftest

def selftest():
    # Unwrapped longitude: X = 2100.99 (L = 3.6 deg) and X = 2101.01 (L = 356.4 deg) are 7.2 deg apart.
    a = pd.DataFrame(dict(X=[2100.99], lat=[0.0]))
    b = pd.DataFrame(dict(X=[2101.01], lat=[0.0]))
    assert abs(theta_matrix(a, b)[0, 0] - 7.2) < 1e-9
    left = pd.DataFrame(dict(X=[2100.5, 2100.7, 2100.7 + 1 / 360, 2100.9, 2100.9 + 8.5 / 360],
                             lat=[10.0, -20.0, -20.0, 5.0, 5.0]))
    right = pd.DataFrame(dict(X=[2100.5 + 1 / 360, 2100.7, 2100.9 + 3.5 / 360, 2100.2], lat=[10.0, -20.0, 5.0, 30.0]))
    m = match(left, right, 4.0)
    # left 3 has its only candidate at 3.5 deg, but left 4 lies 5 deg from that ARISE: < 3.5 + 2, ambiguous.
    assert list(m["left_class"]) == ["net", "n:1", "n:1", "ambiguous", "none"], m["left_class"]
    assert list(m["right_class"]) == ["net", "n:1", "ambiguous", "none"], m["right_class"]
    m = match(left, right, 0.5)
    assert list(m["left_class"]) == ["none", "ambiguous", "none", "none", "none"], m["left_class"]
    m = match(left.iloc[[0, 1, 3]].reset_index(drop=True), right.iloc[[0, 2, 3]].reset_index(drop=True), 4.0)
    assert list(m["left_class"]) == ["net", "none", "net"], m["left_class"]
    assert wilson(0, 10)[0] == 0 and wilson(5, 10)[0] < .5 < wilson(5, 10)[1]
    print("P0 self-test passed (synthetic only)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=("selftest", "freeze", "run"))
    parser.add_argument("--approval", default="")
    args = parser.parse_args()
    if args.mode == "selftest":
        selftest()
    elif args.mode == "freeze":
        freeze(args.approval)
    else:
        run()


if __name__ == "__main__":
    main()
