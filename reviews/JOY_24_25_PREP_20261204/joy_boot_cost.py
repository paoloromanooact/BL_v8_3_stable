"""Cost batch (synthetic only, real BQ design): outer replicate = AR(1) phi 0.9 null; plug-in fit + parametric
bootstrap-t with B inner replicates simulated from psi-hat (Gaussian working model), psi re-estimated in each,
warm start from psi-hat. Reports seconds per fit, failures, and the t-interval."""
import sys, time, math, numpy as np
sys.path.insert(0, "/home/gianluca/BL_v8_3_stable/python")
from scipy.optimize import minimize
from sharpbl import bq_core as B, bq_design as W
dd = W.design_frame()
t_ = dd.CR.to_numpy() - dd.CR.min(); hem = (dd.hemisphere.to_numpy() == "S").astype(int)
_, fam = np.unique(dd.family_id.to_numpy(), return_inverse=True)
d = B.Design(t=t_, h=hem, s=dd.sinlat.to_numpy(), a=dd.A_monthly.to_numpy() - 1.0, lphi=np.log10(dd.phi.to_numpy() / 1e21),
             cell=(dd.cyc.to_numpy() == 25).astype(int) * 2 + hem, fam=fam, n_t=int(t_.max()) + 1, n_cell=4, with_beta=False)
C = np.array([-0.5, -0.5, 0.5, 0.5]); nf = fam.max() + 1

def simulate(rng, sig0, q, sx, phi, kap, sf, k):
    u = np.zeros((d.n_t, 2)); L = np.linalg.cholesky(np.array([[1, kap], [kap, 1]]) * sx ** 2)
    u[0] = L @ rng.standard_normal(2)
    for t in range(1, d.n_t):
        u[t] = phi * u[t - 1] + math.sqrt(1 - phi ** 2) * (L @ rng.standard_normal(2))
    return k[d.cell] * d.s + u[d.t, d.h] + sf * rng.standard_normal(nf)[fam] + sig0 * 10 ** (q * d.lphi) * rng.standard_normal(d.n)

def fit(y, x0):
    r = minimize(lambda x: -B.log_post(d, x, y), x0, method="L-BFGS-B")
    _, st, cov = B.loglik(d, r.x, y, return_post=True)
    return r, float(C @ st[:4]), math.sqrt(C @ cov[:4, :4] @ C), st[:4]

rng = np.random.default_rng(777); Bn = int(sys.argv[1]) if len(sys.argv) > 1 else 199
x0 = np.array([math.log(12), 0.0, math.log(2), 0.5, 0.5, math.log(2)])
for rep in range(2):
    y = simulate(rng, 15.0, -0.2, 3.0, 0.9, 0.8, 3.0, np.full(4, 30.0))
    t0 = time.time(); r, c, se, k = fit(y, x0); p = r.x
    ps = dict(sig0=math.exp(p[0]), q=p[1], sx=math.exp(p[2]), phi=math.tanh(p[3]), kap=math.tanh(p[4]), sf=math.exp(p[5]))
    ts, fails, nfev = [], 0, []
    for b in range(Bn):
        yb = simulate(rng, ps["sig0"], ps["q"], ps["sx"], ps["phi"], ps["kap"], ps["sf"], k)
        rb, cb, seb, _ = fit(yb, p)
        fails += not rb.success; nfev.append(rb.nfev); ts.append((cb - c) / seb)
    lo, hi = np.quantile(ts, [0.975, 0.025])
    el = time.time() - t0
    print(f"rep {rep}: c {c:.2f} se {se:.2f}; boot-t CI [{c - lo * se:.2f}, {c - hi * se:.2f}]; {Bn + 1} fits in {el:.1f} s "
          f"({el / (Bn + 1):.3f} s/fit), median nfev {np.median(nfev):.0f}, failures {fails}; phi-hat {ps['phi']:.3f}", flush=True)
