"""Compare Bp at the same bipolar bridges in co-temporal SHARP and synoptic maps."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlencode

from astropy.io import fits
from astropy.wcs import WCS
import numpy as np
import pandas as pd
from scipy.ndimage import map_coordinates

from eq8_hmi_compare import CATALOG, write_json
from eq8_hmi_vector import JSOC, fetch_bytes
from eq8_hmi_vector_orientation import PILOT, PLAN, bridges, records, region_sample

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"python"))
from sharpbl import geometry

PROTOCOL = ROOT/"docs/PROTOCOL_EQ8_HMI_VECTOR_BRIDGES.md"
RECEIPT = ROOT/"docs/PROTOCOL_EQ8_HMI_VECTOR_BRIDGES_FREEZE.json"
SHARP = ROOT/"data/sharp/fits"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    files=(Path(__file__).resolve(), PROTOCOL, CATALOG, PLAN, PILOT/"MAPS/BP_JSOC_KEYS.json",
           PILOT/"VECTOR_BP_BY_CR.csv",ROOT/"scripts/eq8_hmi_vector_orientation.py")
    return {str(p.relative_to(ROOT)):sha(p) for p in files}


def choose():
    regions = region_sample().copy()
    # Read the primary timestamp explicitly because HARP can have a control record.
    primary = pd.read_csv(CATALOG,usecols=["HARPNUM","T_REC","role"]).query("role != 'control'")
    times = primary.set_index("HARPNUM").T_REC
    regions["T_REC"] = regions.HARPNUM.map(times)
    windows = json.loads(PLAN.read_text())["windows"]
    out = []
    for w in windows:
        if w["phase"]=="episode":
            continue
        cand = regions[(regions.cr.between(w["start"],w["end"])) & (regions.cycle==w["cycle"]) &
                       (regions.hemisphere==w["hemisphere"]) & (regions.lon_mean_stony.abs()<=5)]
        delta = (cand.lon_neg-cand.lon_pos+180)%360-180
        cand = cand[delta.abs().between(2,30) & (np.sign(-delta)==cand.leading_sign)]
        top = cand.sort_values(["phi_mx","HARPNUM"],ascending=[False,True]).head(2)
        out.extend(top.assign(window=w["start"]).to_dict(orient="records"))
    return out


def download(data, chosen):
    data.mkdir(exist_ok=True,parents=True)

    def transfer(row):
        harp, stamp = row["HARPNUM"],row["T_REC"]
        record = stamp.replace(".","").replace(":","")
        local = SHARP/record[:4]/f"hmi.sharp_cea_720s.{harp}.{record}.Bp.fits"
        path = data/f"Bp_HARP{harp}.fits"
        if path.exists():
            return
        if local.exists():
            with path.open("xb") as f:
                f.write(local.read_bytes())
            return
        query = urlencode(dict(op="rs_list",ds=f"hmi.sharp_cea_720s[{harp}][{stamp}]",
                               key="HARPNUM,T_REC",seg="Bp"))
        raw=fetch_bytes(JSOC+"/cgi-bin/ajax/jsoc_info?"+query)
        metadata=json.loads(raw)
        if metadata["status"]!=0 or metadata["count"]!=1:
            raise ValueError(f"No unique HARP record {harp} {stamp}")
        keys={k["name"]:k["values"][0] for k in metadata["keywords"]}
        source,=[k["values"][0] for k in metadata["segments"] if k["name"]=="Bp"]
        if int(keys["HARPNUM"])!=harp or keys["T_REC"]!=stamp or not re.fullmatch(r"/SUM\d+(?:/D\d+)+/S\d+/Bp\.fits",source):
            raise ValueError(f"Incorrect JSOC record metadata: {harp}")
        payload=fetch_bytes(JSOC+source)
        if not payload.startswith(b"SIMPLE  ="):
            raise ValueError(f"Not a FITS: HARP {harp}")
        with path.open("xb") as f:
            f.write(payload)
        with (data/f"Bp_HARP{harp}_metadata.json").open("xb") as f:
            f.write(raw)

    with ThreadPoolExecutor(max_workers=4) as executor:
        for index,_ in enumerate(executor.map(transfer,chosen),1):
            print(f"{index}/{len(chosen)} regioni registrate",flush=True)


def paired(row,data,keys):
    harp,cr=row["HARPNUM"],row["cr"]
    stamp=row["T_REC"].replace(".","").replace(":","")
    radial=SHARP/stamp[:4]/f"hmi.sharp_cea_720s.{harp}.{stamp}.Br.fits"
    br, hdr=geometry.read_sharp(radial)
    bp_path=data/f"Bp_HARP{harp}.fits"
    with fits.open(bp_path) as hdus:
        local,=[h.data for h in hdus if h.header.get("NAXIS")==2]
    if local.shape!=br.shape:
        raise ValueError(f"SHARP Br and Bp grids disagree for HARP {harp}")
    with fits.open(PILOT/f"MAPS/Bp_CR{cr}.fits") as hdus:
        synoptic,=[h.data for h in hdus if h.header.get("NAXIS")==2]
    comparison=bridges(synoptic.astype(float),keys[cr],pd.DataFrame([row]))
    if len(comparison)!=1:
        raise ValueError(f"Synoptic bridge missing for HARP {harp}")
    q=np.linspace(.2,.8,11)
    dx=(row["lon_neg"]-row["lon_pos"]+180)%360-180
    x,y=WCS(hdr).wcs_world2pix(row["lon_pos"]+q*dx,
                              row["lat_pos"]+q*(row["lat_neg"]-row["lat_pos"]),0)
    value=map_coordinates(local.astype(float),[y,x],order=1,mode="constant",cval=np.nan)
    if np.isfinite(value).sum()<9:
        raise ValueError(f"Too few finite bridge samples for HARP {harp}")
    med=float(np.nanmedian(value)); expected=-row["leading_sign"]
    return dict(HARPNUM=harp,cr=cr,cycle=row["cycle"],hemisphere=row["hemisphere"],T_REC=row["T_REC"],
                window=row["window"],expected_sign=int(expected),bp_sharp_g=med,
                bp_synoptic_g=comparison[0]["bp_bridge_g"],sharp_agrees=bool(np.sign(med)==expected),
                synoptic_agrees=comparison[0]["agrees"],bp_sha256=sha(bp_path))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("freeze","download","run"))
    parser.add_argument("--data",type=Path)
    parser.add_argument("--out",type=Path)
    a=parser.parse_args()
    if a.stage=="freeze":
        write_json(RECEIPT,dict(inputs=sources(),selected=choose(),stage="no efficiency observations"))
        return
    r=json.loads(RECEIPT.read_text())
    if r["inputs"]!=sources():
        raise ValueError("Frozen sources do not match")
    if a.data is None:
        parser.error("--data is required")
    if a.stage=="download":
        download(a.data,r["selected"])
        return
    if a.out is None:
        parser.error("--out is required")
    keys=records()
    matches=pd.DataFrame([paired(row,a.data,keys) for row in r["selected"]])
    matches.to_csv(a.out,index=False,mode="x")
    print(matches.groupby("cycle")[["sharp_agrees","synoptic_agrees"]].agg(["size","sum"]).to_string())


if __name__=="__main__":
    main()
