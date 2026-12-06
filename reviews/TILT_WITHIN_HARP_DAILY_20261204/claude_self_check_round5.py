"""Independent self-check of the HARP x phase model (Codex out of credits): explicit dummy regression vs _phase_slopes,
and noise-free truths of the generators for the timing contrasts."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "/home/gianluca/BL_v8_3_stable/scripts")
import tilt_within_harp as T
h = T.harp_table(); sel = pd.read_csv(T.SEL); tmax = T.flux_max_time(sel.HARPNUM.unique())
E = sel.assign(status="ok", valid_bl=1, npos=50, nneg=50, phi_mx=sel.USFLUX / 2.0, lat_mean_deg=sel.LAT_FWT, sintilt=0.0)
e = T.sample(E, h, tmax); npar = dict(sigma_w=8.0, rho=0.5, sigma_h=15.0)
e["y"] = T.simulate(e, npar, "G_jump_h", np.random.default_rng(9))
w = T.within(e)
# explicit dummies on the same-region subset
m = np.isfinite(e.A.to_numpy()); ev = e[m]
cnt = ev.groupby(["HARPNUM", "A"]).size().unstack(fill_value=0)
same = set(cnt.index[(cnt.get(0.0, 0) >= 2) & (cnt.get(1.0, 0) >= 2)])
ev = ev[ev.HARPNUM.isin(same)]
cell = pd.factorize(ev.HARPNUM.astype(str) + "_" + ev.A.astype(int).astype(str))[0]
x = ev.s.to_numpy() * (ev.ell - ev.groupby("HARPNUM").ell.transform("mean")).to_numpy()
A = ev.A.to_numpy(); lon = ev.LON_FWT.to_numpy()
# disk centred within HARP x phase = dummies + lon + lon^2
D = np.zeros((len(ev), cell.max() + 1)); D[np.arange(len(ev)), cell] = 1
X = np.column_stack([D, lon, lon ** 2, x * (1 - A), x * A])
b = np.linalg.lstsq(X, ev.y.to_numpy(), rcond=None)[0]
print("same-region HARPs", len(same), "| explicit dummies C_timing_same %.10f | _phase_slopes %.10f" % ((b[-1] - b[-2]) * T.SIN16, w["C_timing_same"]))
for g in ("G_jump", "G_jump_h", "G_alt", "G_disco_out", "G_prepost", "G0_cluster_tv"):
    tv = T.true_values(e, npar, g)
    print(f"{g:14s} truth: C_w {tv['C_w']:+.4f}  C_timing {tv['C_timing']:+.4f}  C_timing_same {tv['C_timing_same']:+.4f}")
