"""Descriptive, declared, not blind (22/12, before writing the M-AQ protocol): where does the kurtosis of the standardized
innovations of a come from? Innovations of the frozen D-L filter at the D1 M1 optimum, by observation block, with the
pilot error scales (kappa_a, kappa_b) = (1, 1) and (0.35, 0.8). Frozen D-L code imported unchanged; nothing in results/."""
import json, sys
import numpy as np
sys.path.insert(0, "scripts")
import eq8_dl_dynamo as DL
yb, ya = DL.observed(); data, A0 = DL._data()
p = json.loads((DL.OUT / "D1_OBS_FIT.json").read_text())["p"]
ev = data["ev"]; blk = ev.a_block.to_numpy(); fac = blk == "faculae"
def kurt(z):
    return float(np.mean(((z - z.mean()) / z.std()) ** 4) - 3)
for ka, kb in ((1.0, 1.0), (0.35, 0.8)):
    A = dict(A0, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya)); A["sda"] = A0["sda"] * np.where(fac, 1.0, ka)
    sb0 = DL.SIGMA_B; DL.SIGMA_B = sb0 * kb
    ll, ib, ia = DL.loglik(p, A, innovations=True); DL.SIGMA_B = sb0
    print(f"kappa_a={ka} kappa_b={kb} ll={ll:.2f}")
    m = np.isfinite(ia); z = ia[m]
    print(f"  tutte le a: n={m.sum()} sd={z.std():.3f} curtosi_ecc={kurt(z):.2f} |z|>4: {int((np.abs(z) > 4).sum())}")
    for b in sorted(set(blk[m])):
        zz = ia[m & (blk == b)]
        t = ev.t.to_numpy()[m & (blk == b)]
        big = t[np.abs(zz) > 3.5]
        print(f"  {b:10s} n={len(zz):4d} {t.min():.1f}-{t.max():.1f} sd={zz.std():.3f} media={zz.mean():+.3f} "
              f"curtosi_ecc={kurt(zz):6.2f} |z|>3.5: {len(big)} {np.round(big, 2).tolist()[:12]}")
    z = ia[m & ~fac]
    zs = np.sort(np.abs(z))[::-1]
    print("  dieci |z| maggiori (magnetogrammi):", np.round(zs[:10], 2).tolist())
    keep = np.abs(z) < zs[9]
    print(f"  curtosi senza i 10 maggiori: {kurt(z[keep]):.2f}")
    zb = ib[np.isfinite(ib)]
    print(f"  b: sd={zb.std():.3f} curtosi_ecc={kurt(zb):.2f}")
# observation sd by block
for b in sorted(set(blk) - {""}):
    s = ev.sd_a.to_numpy()[blk == b]
    print(f"sd_a {b:10s} min={s.min():.4f} mediana={np.median(s):.4f} max={s.max():.4f}")
print("sdc", dict(zip(data["blocks"], np.round(data["sdc"], 4))))
