"""Diagnose the Hale orientation and weak-field background in the HMI Bp pilot."""
import argparse
import hashlib
import json
from pathlib import Path

from astropy.io import fits
import numpy as np
import pandas as pd
from scipy.ndimage import map_coordinates
from scipy.signal import savgol_coeffs

from eq8_hmi_activity import CARRINGTON_DAYS, MAP_DIR
from eq8_hmi_compare import CATALOG, write_json

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "results/EQ8_HMI/VECTOR/PILOT"
PROTOCOL = ROOT / "docs/PROTOCOL_EQ8_HMI_VECTOR_ORIENTATION.md"
RECEIPT = ROOT / "docs/PROTOCOL_EQ8_HMI_VECTOR_ORIENTATION_FREEZE.json"
PLAN = ROOT / "docs/PROTOCOL_EQ8_HMI_VECTOR_A1_FREEZE.json"
METHODS = ("raw", "active", "quiet10", "quiet20", "subtract10", "subtract20")
COLUMNS = ("HARPNUM CR role valid_bl cycle cycle_state hemisphere npos nneg phi_mx "
           "leading_sign lat_mean_deg lon_mean_stony lon_pos lat_pos lon_neg lat_neg key_CAR_ROT").split()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    files = (Path(__file__).resolve(), PROTOCOL, PLAN, CATALOG, PILOT/"VECTOR_BP_BY_CR.csv",
             PILOT/"MAPS/BP_JSOC_KEYS.json")
    return {str(p.relative_to(ROOT)): sha(p) for p in files}


def records():
    doc = json.loads((PILOT/"MAPS/BP_JSOC_KEYS.json").read_text())
    fields = [k["name"] for k in doc["keywords"]]
    return {int(row["CAR_ROT"]):row for row in (dict(zip(fields,vals)) for vals in
           zip(*(k["values"] for k in doc["keywords"])))}


def grid(keys, shape):
    ny,nx = shape
    x = float(keys["CRVAL1"])+(np.arange(nx)+1-float(keys["CRPIX1"]))*float(keys["CDELT1"])
    y = float(keys["CRVAL2"])+(np.arange(ny)+1-float(keys["CRPIX2"]))*float(keys["CDELT2"])
    return x,y


def read_maps(cr, key, maps, expected):
    vector = PILOT/f"MAPS/Bp_CR{cr}.fits"
    if sha(vector) != expected:
        raise ValueError(f"Unexpected vector map for CR {cr}")
    with fits.open(vector) as hdus:
        bp, = [h.data for h in hdus if h.header.get("NAXIS")==2]
        bp = bp.astype(float)
    ref = maps/f"hmi.Synoptic_Mr.{cr}.fits"
    with fits.open(ref) as hdus:
        h, = [h for h in hdus if h.header.get("NAXIS")==2]
        if h.header["CAR_ROT"] != cr or h.header["CTYPE2"] != "CRLT-CEA":
            raise ValueError(f"Unexpected radial map for CR {cr}")
        values = abs(h.data).astype(float)
        ny,nx = bp.shape
        ybin,xbin = values.shape[0]//ny, values.shape[1]//nx
        xr,yr = grid(h.header,values.shape)
        xv,yv = grid(key,bp.shape)
        if (values.shape != (ny*ybin,nx*xbin) or
                not np.allclose(xr.reshape(nx,xbin).mean(axis=1),xv,atol=.051,rtol=0) or
                not np.allclose(yr.reshape(ny,ybin).mean(axis=1),yv,atol=2e-4,rtol=0)):
            raise ValueError(f"Vector and radial map grids cannot be aligned, CR {cr}")
        pixel = values.reshape(ny,ybin,nx,xbin)
        finite = np.isfinite(pixel)
        total = np.sum(pixel,axis=(1,3),where=finite)
        n = finite.sum(axis=(1,3))
        br = np.divide(total,n,out=np.full_like(total,np.nan),where=n>=.8*xbin*ybin)
    return bp,br,yv,sha(ref)


def decompose(bp,br,latitude,side):
    keep = (side*latitude>0)&(side*latitude<=np.sin(np.deg2rad(40)))
    raw = bp[keep]
    radial = br[keep]
    finite = np.isfinite(raw)&np.isfinite(radial)
    active = finite & (radial>=50)
    result = dict(raw=float(np.nanmean(raw)),
                  active=float(np.sum(raw,where=active)/finite.sum()),
                  active_fraction=float(active.sum()/finite.sum()))
    for limit in (10,20):
        quiet = finite & (radial<=limit)
        use_row = quiet.sum(axis=1)>=raw.shape[1]/4
        if use_row.mean()<.95:
            result[f"quiet{limit}"] = None
            result[f"subtract{limit}"] = None
            continue
        row_background = np.nanmedian(np.where(quiet[use_row],raw[use_row],np.nan),axis=1)
        result[f"quiet{limit}"] = float(np.mean(row_background))
        result[f"subtract{limit}"] = float(np.nanmean(raw[use_row]-row_background[:,None]))
    return result


def region_sample():
    src = pd.read_csv(CATALOG,usecols=COLUMNS).rename(columns={"CR":"cr"})
    src = src.query("role != 'control' and valid_bl == 1 and npos >= 20 and nneg >= 20 and "
                    "phi_mx >= 1e21 and cycle_state != 'AMBIGUOUS' and cycle in [24, 25] and "
                    "abs(lon_mean_stony) <= 12 and abs(lat_mean_deg) <= 35")
    return src[src.key_CAR_ROT == src.cr]


def bridges(bp,key,group):
    rows = []
    ny,nx = bp.shape
    dlon = float(key["CDELT1"])
    mu = float(key["CDELT2"])
    for row in group.itertuples(index=False):
        delta = (row.lon_neg-row.lon_pos+180)%360-180
        if abs(delta)<2 or abs(delta)>30 or np.sign(-delta)!=row.leading_sign:
            continue
        q = np.linspace(.2,.8,11)
        phi = (row.lon_pos + q*delta - float(key["CRVAL1"])+180)%360-180
        lat = np.deg2rad(row.lat_pos + q*(row.lat_neg-row.lat_pos))
        x = (phi/dlon + float(key["CRPIX1"])-1) % nx
        y = (np.sin(lat)-float(key["CRVAL2"]))/mu + float(key["CRPIX2"])-1
        # The halo makes longitude periodic without wrapping latitude.
        values = map_coordinates(np.pad(bp,((0,0),(1,1)),mode="wrap"),[y,x+1],order=1,
                                 mode="constant",cval=np.nan)
        ok = np.isfinite(values)
        if ok.sum()>=9:
            field = float(np.median(values[ok]))
            rows.append(dict(cr=row.cr,hemisphere=row.hemisphere,cycle=row.cycle,
                             HARPNUM=row.HARPNUM,expected_sign=int(-row.leading_sign),bp_bridge_g=field,
                             agrees=bool(np.sign(field)==-row.leading_sign)))
    return rows


def temporal_summary(values, windows):
    rows = []
    d = savgol_coeffs(7,2,deriv=1,delta=CARRINGTON_DAYS,use="dot")
    sub = values.set_index(["cr","hemisphere"])
    for w in windows:
        h,c = w["hemisphere"],w["cycle"]
        sign = (1 if h=="N" else -1)*(1 if c==24 else -1)
        for t in range(w["start"]+3,w["end"]-2):
            block = sub.loc[[(t+j,h) for j in range(-3,4)],list(METHODS)].to_numpy(dtype=float)
            for i, method in enumerate(METHODS):
                oriented = sign*block[:,i]
                rows.append(dict(cr=t,hemisphere=h,cycle=c,phase=w["phase"],window=w["start"],method=method,
                                 valid_orientation=bool(np.all(oriented>0)),centre_g=float(oriented[3]),
                                 rate_g_per_day=float(d@oriented)))
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("freeze","run"))
    parser.add_argument("--out",type=Path)
    parser.add_argument("--maps",type=Path,default=MAP_DIR)
    args = parser.parse_args()
    if args.stage=="freeze":
        write_json(RECEIPT,dict(inputs=sources(),stage="no efficiency observations",nonblind=True))
        return
    if args.out is None:
        parser.error("--out is required")
    if json.loads(RECEIPT.read_text())["inputs"] != sources():
        raise ValueError("Frozen sources do not match")
    args.out.mkdir(exist_ok=False)
    plan = json.loads(PLAN.read_text())["windows"]
    fingerprints = pd.read_csv(PILOT/"VECTOR_BP_BY_CR.csv",usecols=["cr","sha256"]).drop_duplicates()
    vector_metadata = records()
    p1 = region_sample()
    measurements, patches = [], []
    for row in fingerprints.itertuples(index=False):
        key = vector_metadata[row.cr]
        bp,br,lat,digest = read_maps(row.cr,key,args.maps,row.sha256)
        for h,sign in (("N",1),("S",-1)):
            measurements.append(dict(cr=row.cr,hemisphere=h,mr_sha256=digest,**decompose(bp,br,lat,sign)))
        patches.extend(bridges(bp,key,p1[p1.cr==row.cr]))
    m = pd.DataFrame(measurements)
    p = pd.DataFrame(patches)
    t = temporal_summary(m,plan)
    targets = t[t.phase!="episode"]
    summary = {}
    for c,group in targets.groupby("cycle"):
        signal = group.groupby("method").valid_orientation.sum()
        count = group.groupby("method").size()
        bridge = p[p.cycle==c]
        subsets = {"all":bridge, "at_least_25g":bridge[abs(bridge.bp_bridge_g)>=25]}
        summary[str(c)] = {
            "orientation_counts": {name:[int(signal[name]),int(count[name])] for name in METHODS},
            "bridge_sign": {name:[int(v.agrees.sum()),len(v)] for name,v in subsets.items()}
        }
    m.to_csv(args.out/"VECTOR_BACKGROUND_BY_CR.csv",index=False,mode="x")
    p.to_csv(args.out/"VECTOR_SHARP_BRIDGES.csv",index=False,mode="x")
    t.to_csv(args.out/"VECTOR_ORIENTATION_TARGETS.csv",index=False,mode="x")
    write_json(args.out/"VECTOR_ORIENTATION.json",dict(receipt_sha256=sha(RECEIPT),cycles=summary))


if __name__=="__main__":
    main()
