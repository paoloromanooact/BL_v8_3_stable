"""Timing pilot (synthetic response only, real BQ design, no tilt read): type-II MAP of psi with bq_core.log_post and the
analytic Gaussian of the cell slopes k given psi-hat; contrast [(k25N-k24N)+(k25S-k24S)]/2 with its SD."""
import sys, time, math, numpy as np
sys.path.insert(0, "/home/gianluca/BL_v8_3_stable/python")
from scipy.optimize import minimize
from sharpbl import bq_core as B, bq_design as W
dd = W.design_frame()
t_ = dd.CR.to_numpy() - dd.CR.min(); hem = (dd.hemisphere.to_numpy() == "S").astype(int)
_, fam = np.unique(dd.family_id.to_numpy(), return_inverse=True)
d = B.Design(t=t_, h=hem, s=dd.sinlat.to_numpy(), a=dd.A_monthly.to_numpy() - 1.0, lphi=np.log10(dd.phi.to_numpy() / 1e21),
             cell=(dd.cyc.to_numpy() == 25).astype(int) * 2 + hem, fam=fam, n_t=int(t_.max()) + 1, n_cell=4, with_beta=False)
print("n", d.n, "n_t", d.n_t, flush=True)
rng = np.random.default_rng(12345)
sig0, q, sx, phi, kap, sf = 15.0, -0.2, 3.0, 0.9, 0.8, 3.0
u = np.zeros((d.n_t, 2)); C = np.array([[1, kap], [kap, 1]]) * sx ** 2; Lc = np.linalg.cholesky(C)
u[0] = Lc @ rng.standard_normal(2)
for t in range(1, d.n_t):
    u[t] = phi * u[t - 1] + math.sqrt(1 - phi ** 2) * (Lc @ rng.standard_normal(2))
k = np.array([30.0, 30.0, 30.0, 30.0])
y = k[d.cell] * d.s + u[d.t, d.h] + sf * rng.standard_normal(fam.max() + 1)[fam] + sig0 * 10 ** (q * d.lphi) * rng.standard_normal(d.n)
x0 = np.array([math.log(12), 0.0, math.log(2), 0.5, 0.5, math.log(2)])
t0 = time.time(); ll = B.log_post(d, x0, y); t1 = time.time()
print(f"one log_post: {t1 - t0:.3f} s", flush=True)
res = minimize(lambda x: -B.log_post(d, x, y), x0, method="L-BFGS-B")
t2 = time.time()
ll, st, cov = B.loglik(d, res.x, y, return_post=True)
c = np.array([-0.5, -0.5, 0.5, 0.5])                    # cells 0=24N 1=24S 2=25N 3=25S
print(f"MAP: {t2 - t1:.1f} s, nfev {res.nfev}, success {res.success}; psi {np.round([math.exp(res.x[0]), res.x[1], math.exp(res.x[2]), math.tanh(res.x[3]), math.tanh(res.x[4]), math.exp(res.x[5])], 3)}")
print(f"k-hat {np.round(st[:4], 2)}; contrast {c @ st[:4]:.2f} +- {math.sqrt(c @ cov[:4, :4] @ c):.2f} (true 0)")
