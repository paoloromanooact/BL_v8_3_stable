"""Development only: synthetic P1/activity nulls on HMI metadata."""
import numpy as np
from scipy import stats
from scipy.linalg import cho_factor, cho_solve
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from sharpbl.bq_design import design_frame

d = design_frame()
rng = np.random.default_rng(2026120401)
cell = 2 * (d.cyc.to_numpy() == 25) + (d.hemisphere.to_numpy() == "S")
a = d.A_monthly.to_numpy()
cr = (d.CR - d.CR.min()).to_numpy()
hemi = (d.hemisphere == "S").astype(int).to_numpy()
_, family = np.unique(d.family_id, return_inverse=True)
n_cr = int(cr.max()) + 1
by_cell = np.eye(4)[cell]
quartiles = np.array([np.quantile(a[cell == k], [.25, .75]) for k in range(4)])
base = np.column_stack((by_cell, by_cell * d.sinlat.to_numpy()[:, None]))
x = np.column_stack((base, by_cell * (a - quartiles.mean(axis=1)[cell])[:, None]))
pinv = np.linalg.pinv(x)
contrast = np.r_[np.zeros(base.shape[1]), np.diff(quartiles).ravel() / 4]
weights = contrast @ pinv
print(f"HARP={len(d)}, CR={n_cr}, rank={np.linalg.matrix_rank(x)}/{x.shape[1]}")

for size in (5, 10, 20):
    _, block = np.unique(cr // size, return_inverse=True)
    offset = block.max() + 1
    graph = coo_matrix((np.ones(len(cr)), (block, family + offset)),
                       shape=(offset + family.max() + 1,) * 2)
    _, labels = connected_components(graph, directed=False)
    _, counts = np.unique(labels[block], return_counts=True)
    print(f"Union of family and {size}-CR blocks: {len(counts)} groups, two largest {sorted(counts, reverse=True)[:2]}")

cr_lags = np.abs(cr[:, None] - cr)
same_hemi = np.where(hemi[:, None] == hemi, 1., .5)
same_family = family[:, None] == family

n_reps = 400
flux = d.phi.to_numpy() / np.median(d.phi)
location = base @ np.linspace(.002, .008, base.shape[1])
z = np.zeros((n_cr, len(d)))
z[cr, np.arange(len(d))] = 1
block_maps = {size: np.eye(int(cr.max() // size) + 1)[cr // size].T for size in (5, 10, 20)}
for phi, heavy in ((0, False), (.65, True), (.9, True)):
    innovation = rng.standard_normal((n_cr, 2, n_reps))
    innovation[:, 1] = .5 * innovation[:, 0] + np.sqrt(.75) * innovation[:, 1]
    u = innovation.copy()
    for t in range(1, n_cr):
        u[t] = phi * u[t-1] + np.sqrt(1 - phi**2) * innovation[t]
    if heavy:
        noise = rng.standard_t(4, (len(d), n_reps)) / np.sqrt(2)
        scale = np.clip(flux**-.25, .5, 2.)[:, None]
    else:
        noise = rng.standard_normal((len(d), n_reps))
        scale = 1.
    fam = rng.standard_normal((family.max() + 1, n_reps))
    y = location[:, None] + .006 * u[cr, hemi] + .004 * fam[family] + .028 * scale * noise
    residual = y - x @ (pinv @ y)
    score = weights[:, None] * residual
    estimate = weights @ y
    scores_cr = z @ score
    print(f"phi={phi:.2f} tails={'t4' if heavy else 'normal'}", end="")
    for size, coef in block_maps.items():
        scores = coef @ score
        groups = len(coef)
        se = np.sqrt(np.sum(scores**2, axis=0) * groups / (groups - 1))
        n = np.count_nonzero(np.abs(estimate) > stats.t.ppf(.975, groups - 1) * se)
        print(f"  block{size}={n}/{n_reps}", end="")
    for lag in (9, 19):
        var = np.sum(scores_cr**2, axis=0)
        for k in range(1, lag + 1):
            var += 2 * (1-k/(lag+1)) * np.sum(scores_cr[k:] * scores_cr[:-k], axis=0)
        n = np.count_nonzero(np.abs(estimate) > stats.norm.ppf(.975) * np.sqrt(var))
        print(f"  HAC{lag}={n}/{n_reps}", end="")
    # Reference with the generating covariance known, to distinguish a design limit
    # from a failure of these uncertainty estimators. This is unavailable on observed data.
    covariance = .006**2 * phi**cr_lags * same_hemi + .004**2 * same_family
    covariance.flat[::len(d)+1] += .028**2 * np.broadcast_to(np.asarray(scale).ravel(), len(d))**2
    cinv_x = cho_solve(cho_factor(covariance), x)
    coef = np.linalg.solve(x.T @ cinv_x, contrast)
    oracle_se = np.sqrt(contrast @ coef)
    oracle_estimate = coef @ cinv_x.T @ y
    oracle_n = np.count_nonzero(np.abs(oracle_estimate) > stats.norm.ppf(.975) * oracle_se)
    print(f"  known_cov_reference={oracle_n}/{n_reps}")
