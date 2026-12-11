"""Choose and test HMI azimuthal-field windows without reading any BL response."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import time
from urllib.parse import urlencode, urlparse
from urllib.request import urlopen

from astropy.io import fits
import numpy as np
import pandas as pd
from scipy.signal import savgol_coeffs
from scipy.stats import spearmanr

from eq8_hmi_activity import CARRINGTON_DAYS
from eq8_hmi_compare import ACTIVITY, CELLS, KEYS, write_json

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results/EQ8_HMI"
INVENTORY = DATA / "VECTOR/JSOC_INVENTORY.json"
REFERENCE = DATA / "ANALYSIS/EFFICIENCY_BY_CR.csv"
MASKED = DATA / "MASK/MASKED_ACTIVITY.csv"
PROTOCOL = ROOT / "docs/PROTOCOL_EQ8_HMI_VECTOR.md"
AMENDMENT = ROOT / "docs/PROTOCOL_EQ8_HMI_VECTOR_A1.md"
RECEIPT = ROOT / "docs/PROTOCOL_EQ8_HMI_VECTOR_A1_FREEZE.json"
JSOC = "http://jsoc.stanford.edu"
SERIES = "hmi.b_synoptic_small"
KEYWORDS = "CAR_ROT,T_OBS,QUALITY,BUNIT,CTYPE1,CTYPE2,CRPIX1,CRPIX2,CRVAL1,CRVAL2,CDELT1,CDELT2,CUNIT1,CUNIT2"
THRESHOLDS = (0, 25, 50)
WINDOW = 11
SECTOR = 60
SMOOTH = 7
FIRST_CR = 2097
LAST_CR = 2316
EXCLUDED = set(range(2280, 2292))
HOSTS = {"jsoc.stanford.edu", "jsoc1.stanford.edu"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    files = (Path(__file__).resolve(), PROTOCOL, AMENDMENT, REFERENCE, ACTIVITY, MASKED, INVENTORY,
             ROOT / "scripts/eq8_hmi_activity.py", ROOT / "scripts/eq8_hmi_compare.py")
    return {str(p.relative_to(ROOT)): sha(p) for p in files}


def inventory_document(path):
    raw = json.loads(path.read_text())
    if raw.get("status") != 0:
        raise ValueError(f"Unsuccessful JSOC metadata query: {path.name}")
    return raw


def select_windows():
    stock = inventory_document(INVENTORY)
    available = {int(cr) for cr in next(k["values"] for k in stock["keywords"] if k["name"] == "CAR_ROT")}
    reference = pd.read_csv(REFERENCE, usecols=KEYS + ["cycle"])
    activity = pd.read_csv(ACTIVITY, usecols=KEYS + ["activity_rate_g_per_day"])
    reference = reference.merge(activity, on=KEYS, validate="one_to_one")
    candidates = {}
    for c, h in CELLS:
        stratum = reference.query("cycle == @c and hemisphere == @h").set_index("cr")
        for label, direction in (("rise", 1), ("decline", -1)):
            options = []
            for start in range(int(stratum.index.min()) - 3, int(stratum.index.max()) - 6):
                support = set(range(start, start+WINDOW))
                if not support <= available or support & EXCLUDED:
                    continue
                centres = list(range(start+3, start+WINDOW-3))
                rate = direction*stratum.activity_rate_g_per_day.reindex(centres)
                if (rate > 0).sum() < 3 or rate.median() <= 0:
                    continue
                options.append((float(rate.median()), start))
            candidates[c,h,label] = sorted(options, key=lambda row: (-row[0], row[1]))
    targets = sorted(candidates, key=lambda key: (len(candidates[key]), key))

    def search(index, used):
        if index == len(targets):
            return []
        c,h,label = targets[index]
        for rate,start in candidates[c,h,label]:
            support = set(range(start,start+WINDOW))
            if used & support:
                continue
            next_windows = search(index+1, used | support)
            if next_windows is not None:
                return [dict(cycle=c, hemisphere=h, phase=label, start=start,
                             end=start+WINDOW-1, radial_score_g_per_day=rate)] + next_windows
        return None

    windows = search(0,set())
    if windows is None:
        raise ValueError("No feasible eight disjoint windows")
    windows.sort(key=lambda row:row["start"])
    windows.append(dict(cycle=25,hemisphere="S",phase="episode",start=2280,end=2290))
    return windows


def fetch_bytes(url):
    for attempt in range(3):
        try:
            with urlopen(url, timeout=30) as reply:
                redirected = urlparse(reply.geturl())
                if redirected.hostname not in HOSTS or redirected.scheme not in ("http","https"):
                    raise ValueError(f"Unexpected data endpoint: {redirected.hostname}")
                return reply.read()
        except OSError:
            if attempt == 2:
                raise
            time.sleep(attempt+1)


def metadata(data, plan):
    path = data / "BP_JSOC_KEYS.json"
    if not path.exists():
        query = urlencode(dict(op="rs_list",ds=f"{SERIES}[{FIRST_CR}-{LAST_CR}]",key=KEYWORDS,seg="Bp"))
        with path.open("xb") as stream:
            stream.write(fetch_bytes(JSOC + "/cgi-bin/ajax/jsoc_info?" + query))
    raw = inventory_document(path)
    records = {int(k["CAR_ROT"]): k for k in (
        dict(zip([row["name"] for row in raw["keywords"]],values))
        for values in zip(*(row["values"] for row in raw["keywords"]))
    )}
    rows = [v for v in raw["segments"] if v["name"] == "Bp"]
    if len(rows) != 1 or len(rows[0]["values"]) != len(records):
        raise ValueError("JSOC segment list disagrees with metadata")
    basis = set().union(*(set(range(w["start"],w["end"]+1)) for w in plan))
    paths = dict(zip(records,rows[0]["values"]))
    old = inventory_document(INVENTORY)
    prior_cr = [int(x) for x in next(k["values"] for k in old["keywords"] if k["name"] == "CAR_ROT")]
    prior_paths = dict(zip(prior_cr,next(s["values"] for s in old["segments"] if s["name"] == "Bp")))
    if not basis <= records.keys():
        raise ValueError("Selected WCS record missing")
    for cr in basis:
        if paths[cr] != prior_paths[cr] or not re.fullmatch(r"/SUM\d+(?:/D\d+)+/S\d+/Bp\.fits",paths[cr]):
            raise ValueError(f"Unexpected or changed JSOC segment path for CR {cr}")
    return {cr: records[cr] | {"path":paths[cr]} for cr in sorted(basis)}


def download(data, plan):
    data.mkdir(parents=True,exist_ok=True)
    records = metadata(data,plan)

    def transfer(cr):
        path = data/f"Bp_CR{cr}.fits"
        if not path.exists():
            blob = fetch_bytes(JSOC+records[cr]["path"])
            if not blob.startswith(b"SIMPLE  ="):
                raise ValueError(f"JSOC returned no FITS data for CR {cr}")
            with path.open("xb") as stream:
                stream.write(blob)
        return path.name

    with ThreadPoolExecutor(max_workers=4) as executor:
        for i,name in enumerate(executor.map(transfer,records),1):
            if i % 11 == 0:
                print(f"{i}/{len(records)} registrati, ultimo {name}",flush=True)


def map_values(path, keys):
    if (keys["QUALITY"] != "0x00000000" or keys["CTYPE1"] != "CRLN-CEA" or keys["CTYPE2"] != "CRLT-CEA"
            or keys["CUNIT2"].lower() != "sine latitude" or keys["BUNIT"].strip().lower() != "mx/cm^2"):
        raise ValueError(f"Unexpected JSOC geometry or quality: {path}")
    with fits.open(path) as hdus:
        image, = [hdu.data for hdu in hdus if hdu.header.get("NAXIS") == 2]
        ny,nx = image.shape
        lon = float(keys["CRVAL1"])+(np.arange(nx)+1-float(keys["CRPIX1"]))*float(keys["CDELT1"])
        mu = float(keys["CRVAL2"])+(np.arange(ny)+1-float(keys["CRPIX2"]))*float(keys["CDELT2"])
        sector = (np.mod(lon,360)//SECTOR).astype(int)
        rows = []
        for h, direction in (("N",1),("S",-1)):
            signed_mu = direction*mu
            band = image[(signed_mu>0)&(signed_mu<=np.sin(np.deg2rad(40)))].astype(float)
            finite = np.isfinite(band)
            coverage = finite.mean()
            row = dict(hemisphere=h,coverage=float(coverage))
            for limit in THRESHOLDS:
                row[f"threshold_{limit}"] = (float(np.sum(band,where=finite & (abs(band)>=limit)) / finite.sum())
                                             if coverage>=.95 else None)
            for s in range(6):
                trimmed = band[:,sector!=s]
                row[f"omit_{s}"] = float(np.nanmean(trimmed)) if np.isfinite(trimmed).mean()>=.95 else None
            rows.append(row)
        return rows


def derivatives(values, plan, radial, mask):
    coeff = savgol_coeffs(SMOOTH,2,deriv=1,delta=CARRINGTON_DAYS,use="dot")
    smooth = savgol_coeffs(SMOOTH,2,use="dot")
    fields = [f"threshold_{v}" for v in THRESHOLDS] + [f"omit_{s}" for s in range(6)]
    sub = values.set_index(KEYS)
    rows = []
    for w in plan:
        c = w["cycle"]
        for h in ("N","S"):
            orientation = (1 if h=="N" else -1) * (1 if c%2==0 else -1)
            for cr in range(w["start"]+3,w["end"]-2):
                block = sub.loc[[(t,h) for t in range(cr-3,cr+4)]]
                matrix = orientation*block[fields].to_numpy(dtype=float)
                row = dict(cr=cr,hemisphere=h,cycle=c,window_start=w["start"],target_phase=w["phase"],
                           target=h==w["hemisphere"] and w["phase"]!="episode",
                           all_orientation=bool(np.all(matrix[:,0]>0)),
                           amplitude_g=float(smooth @ matrix[:,0]))
                row.update({name:float(coeff @ matrix[:,i]) for i,name in enumerate(fields)})
                rows.append(row)
    result = pd.DataFrame(rows)
    for name,p in (("radial",radial),("masked",mask)):
        result = result.merge(p[KEYS+["rate"]].rename(columns={"rate":name}),on=KEYS,
                              how="left",validate="one_to_one")
    return result


def rho(a,b):
    joint = pd.concat([a,b],axis=1).dropna()
    return float(spearmanr(joint.iloc[:,0],joint.iloc[:,1]).statistic) if len(joint)>=4 else None


def summary(derived):
    target = derived[derived.target].copy()
    stable = target[target.all_orientation & target[["threshold_0","threshold_25","threshold_50"]].notna().all(axis=1)]
    clear = stable[abs(stable.threshold_0)>=abs(stable.threshold_0).median()]
    signs = np.sign(clear.threshold_0)
    agreement25 = float((np.sign(clear.threshold_25)==signs).mean()) if len(clear) else None
    agreement50 = float((np.sign(clear.threshold_50)==signs).mean()) if len(clear) else None
    sector_signs = np.sign(clear[[f"omit_{i}" for i in range(6)]])
    robust_sectors = float((sector_signs.eq(signs,axis=0).sum(axis=1)>=5).mean()) if len(clear) else None
    count_ok = len(stable)>=24 and stable.window_start.nunique()>=6
    threshold_ok = agreement25 is not None and agreement25>=.70 and agreement50>=.70
    sector_ok = robust_sectors is not None and robust_sectors>=.70
    comparisons = {}
    for c,h in CELLS:
        sample = derived[(derived.cycle==c)&(derived.hemisphere==h)&
                         (derived.target_phase!="episode")&derived.all_orientation]
        comparisons[f"{c}{h}"] = {
            "n":len(sample),
            "rho_radial":rho(sample.threshold_0,sample.radial),
            "rho_masked":rho(sample.threshold_0,sample.masked),
        }
    return dict(n_target=len(target),n_stable=len(stable),n_stable_windows=int(stable.window_start.nunique()),
                n_clear=len(clear),agreement_threshold_25=agreement25,agreement_threshold_50=agreement50,
                agreement_at_least_five_sectors=robust_sectors,comparison=comparisons,
                gate=dict(count=count_ok,threshold=threshold_ok,longitude=sector_ok,
                          passed=count_ok and threshold_ok and sector_ok))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("freeze","download","run"))
    parser.add_argument("--data",type=Path)
    parser.add_argument("--out",type=Path)
    args = parser.parse_args()
    if args.stage=="freeze":
        write_json(RECEIPT,dict(inputs=sources(),windows=select_windows(),stage="magnetic inputs only"))
        return
    receipt = json.loads(RECEIPT.read_text())
    if receipt["inputs"]!=sources():
        raise ValueError("Frozen sources do not match")
    if args.data is None:
        parser.error("--data is required")
    plan = receipt["windows"]
    if args.stage=="download":
        download(args.data,plan)
        return
    if args.out is None:
        parser.error("--out is required")
    if not (args.data/"BP_JSOC_KEYS.json").is_file():
        raise ValueError("Download the WCS metadata before the pilot")
    keys = metadata(args.data,plan)
    readings = []
    for cr,row in keys.items():
        path = args.data/f"Bp_CR{cr}.fits"
        readings.extend(dict(cr=cr,sha256=sha(path),**v) for v in map_values(path,row))
    readings = pd.DataFrame(readings)
    radial = pd.read_csv(ACTIVITY).rename(columns={"activity_rate_g_per_day":"rate"})
    mask = pd.read_csv(MASKED).query("method == 'source_mask'").rename(columns={"rate_g_per_day":"rate"})
    rates = derivatives(readings,plan,radial,mask)
    stats = summary(rates)
    stats["n_maps"] = len(keys)
    stats["receipt_sha256"] = sha(RECEIPT)
    readings.to_csv(args.out.with_name("VECTOR_BP_BY_CR.csv"),index=False,mode="x")
    rates.to_csv(args.out.with_name("VECTOR_RATES_BY_CR.csv"),index=False,mode="x")
    write_json(args.out,stats)


if __name__=="__main__":
    main()
