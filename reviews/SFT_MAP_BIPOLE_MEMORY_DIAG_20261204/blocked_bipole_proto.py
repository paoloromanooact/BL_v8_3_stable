"""Prototype (not frozen code): effective measures of C.gaussian_bipole by blocks of radial rings on the SAME rotated
grid (same cells, same areas, same normalisation before the superposition); memory O(block), result equal up to the
floating summation order. Compared with the frozen C.gaussian_bipole / C.field_measures on grids it can afford, then
timed on the geometry of HARP 7511 (187 M cells)."""
import importlib.util, math, sys, time, resource
import numpy as np, pandas as pd

spec = importlib.util.spec_from_file_location("pilot", "/home/gianluca/BL_wt_mapbip/scripts/sft_map_bipole_pilot.py")
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
C, geo = P.C, P.geo


def ring_blocks(centre_vec, radius_rad, step_rad, r_cm, rows):
    m = np.asarray(centre_vec, float) / np.linalg.norm(centre_vec)
    e1 = np.cross(m, [0.0, 0.0, 1.0]) if abs(m[2]) < 0.9 else np.cross(m, [1.0, 0.0, 0.0])
    e1 /= np.linalg.norm(e1); e2 = np.cross(m, e1)
    nr = int(math.ceil(radius_rad / step_rad))
    re = np.linspace(0.0, radius_rad, nr + 1); rc = 0.5 * (re[:-1] + re[1:])
    nt = max(8, int(math.ceil(2 * math.pi * radius_rad / step_rad)))
    tc = (np.arange(nt) + 0.5) * 2 * math.pi / nt
    ring_area = r_cm ** 2 * (2 * math.pi / nt) * (np.cos(re[:-1]) - np.cos(re[1:]))
    ct, st = np.cos(tc), np.sin(tc)
    for i0 in range(0, nr, rows):
        R = rc[i0:i0 + rows][:, None]
        v = (np.cos(R)[..., None] * m + np.sin(R)[..., None] * (ct[None, :, None] * e1 + st[None, :, None] * e2)).reshape(-1, 3)
        area = np.repeat(ring_area[i0:i0 + rows], nt)
        yield v, area


def blocked_effective(pos, neg, sp, sn, phibar, r_cm=C.RSUN_CM, support_sigma=8.0, rows=64):
    vp, vn = geo.unit_vectors(*pos), geo.unit_vectors(*neg)
    mid = vp + vn
    half = 0.5 * math.acos(float(np.clip(vp @ vn, -1, 1)))
    smin, smax = min(sp, sn), max(sp, sn)
    step = math.radians(smin / 10.0)
    radius = half + math.radians(support_sigma * smax)
    comps = ((vp, sp, 1.0), (vn, sn, -1.0))
    norm = [0.0, 0.0]
    for v, area in ring_blocks(mid, radius, step, r_cm, rows):              # pass 1: normalisations on the whole cap
        for j, (c, sig, _) in enumerate(comps):
            d = np.degrees(np.arccos(np.clip(v @ c, -1, 1)))
            norm[j] += float((np.exp(-d ** 2 / (2 * sig ** 2)) * area).sum())
    acc = dict(D=0.0, pp=0.0, pn=0.0, vp=np.zeros(3), vn=np.zeros(3), va=np.zeros(3), msp=0.0, msn=0.0)
    for v, area in ring_blocks(mid, radius, step, r_cm, rows):              # pass 2: the summed field and its sums
        br = np.zeros(len(area))
        for j, (c, sig, sgn) in enumerate(comps):
            d = np.degrees(np.arccos(np.clip(v @ c, -1, 1)))
            br += sgn * phibar * np.exp(-d ** 2 / (2 * sig ** 2)) / norm[j]
        sl = np.clip(v[:, 2], -1, 1)                                         # sin(lat) of the cell centre
        w = br * area
        p, n = br > 0, br < 0
        acc["D"] += float((w * sl).sum())
        acc["pp"] += float(w[p].sum()); acc["pn"] += float(-w[n].sum())
        acc["vp"] += (v[p] * w[p, None]).sum(0); acc["vn"] += (v[n] * -w[n, None]).sum(0)
        acc["va"] += (v * np.abs(w)[:, None]).sum(0)
        acc["msp"] += float((w[p] * sl[p]).sum()); acc["msn"] += float((-w[n] * sl[n]).sum())
    k = 3.0 / (4.0 * math.pi * r_cm ** 2)
    lp, ln = geo.to_lonlat(acc["vp"]), geo.to_lonlat(acc["vn"])
    phib = 0.5 * (acc["pp"] + acc["pn"])
    lead_sign = 1 if abs(geo.tilt_deg(ln, lp)) < 90.0 else -1
    lead, follow = (lp, ln) if lead_sign == 1 else (ln, lp)
    return dict(D_g=k * acc["D"], phi_pos=acc["pp"], phi_neg=acc["pn"], lon_pos=lp[0], lat_pos=lp[1], lon_neg=ln[0],
                lat_neg=ln[1], lat_mean=geo.to_lonlat(acc["va"])[1],
                D_bal_g=k * phib * (acc["msp"] / acc["pp"] - acc["msn"] / acc["pn"]),
                sep_deg=geo.great_circle_deg(*lp, *ln), tilt_deg=geo.tilt_deg(lead, follow), leading=lead_sign)


if __name__ == "__main__":
    keys = ["D_g", "phi_pos", "phi_neg", "lon_pos", "lat_pos", "lon_neg", "lat_neg", "lat_mean", "D_bal_g", "sep_deg", "tilt_deg"]
    cases = [((10.0, 15.0), (5.0, 17.0), 1.0, 0.2), ((40.0, 30.0), (36.0, 28.0), 0.77, 0.3), ((200.0, -12.0), (197.0, -10.0), 0.5, 2.0),
             ((0.0, 0.0), (5.0, 0.0), 0.5, 0.5), ((40.0, 88.0), (220.0, 87.0), 0.5, 0.5), ((179.0, 5.0), (-179.0, 5.0), 0.3, 0.3)]
    worst = 0.0
    for pos, neg, sp, sn in cases:
        ref = C.gaussian_bipole(pos, neg, sp, sn, 1e22)["effective"]
        new = blocked_effective(pos, neg, sp, sn, 1e22)
        rel = {k: abs(new[k] - ref[k]) / max(abs(ref[k]), 1e-300) if k in ("D_g", "phi_pos", "phi_neg", "D_bal_g") else abs(new[k] - ref[k]) for k in keys}
        worst = max(worst, max(rel.values()))
        print(pos, neg, sp, sn, "leading", ref["leading"], new["leading"], "max diff", f"{max(rel.values()):.2e}", max(rel, key=rel.get), flush=True)
    print("worst difference (relative for fluxes/D, absolute deg for angles):", f"{worst:.2e}", flush=True)
    # geometry of HARP 7511 (100 G ingredients, read from the map) -> 187 M cells
    cat = pd.read_csv(P.CATALOGUE, usecols=P.CAT_COLS, low_memory=False)
    pop, _ = P.population(cat); s = P.draw(pop); r = s[s.HARPNUM == 7511].iloc[0]
    br, bm, h = P.fits_reader()(r.HARPNUM, r.T_REC); ing = P.ingredients(br, bm, h, 100.0); rr = ing["r_cm"]
    sa = [math.degrees(math.sqrt(ing[a] / (2 * math.pi * rr * rr))) for a in ("area_pos", "area_neg")]
    t = time.time()
    e = blocked_effective((ing["lon_pos"], ing["lat_pos"]), (ing["lon_neg"], ing["lat_neg"]), sa[0], sa[1], ing["phibar"], r_cm=rr)
    print("HARP 7511 blocked:", f"{time.time() - t:.1f} s", "peak RSS", f"{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576:.2f} GB",
          {k: round(e[k], 6) if isinstance(e[k], float) else e[k] for k in ("phi_pos", "phi_neg", "sep_deg", "tilt_deg")}, flush=True)
