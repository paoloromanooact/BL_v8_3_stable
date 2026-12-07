"""Convergence-free screen of five-block power, conditional Gaussian iid errors."""
import json
from pathlib import Path

import numpy as np
from bq_d_a3 import appendix, cv, BUFFER

design = appendix.L1.design(False)
X = appendix.bayes_design(design, "D1").X
z = appendix.bayes_design(design, "D3").X[:, -1]
sigma = 25.0
beta = 2.2 / np.sin(np.deg2rad(16))
n_reps = 8192
rng = np.random.default_rng(2026120703)
folds, E = [], []
for block in cv.cv_blocks(design.n_t, 5):
    train, test = cv.cv_masks(design, block, BUFFER)
    inverse = np.linalg.pinv(X[train])
    ztr = z[train] - X[train] @ (inverse @ z[train])
    zte = z[test] - X[test] @ (inverse @ z[train])
    norm = ztr @ ztr
    leverage = (zte @ zte) / norm
    folds.append((train, test, inverse, ztr, zte, norm))
    E.append(dict(n_train=int(train.sum()), n_test=int(test.sum()), oracle_nats=.5*(beta/sigma)**2*(zte @ zte),
                  extra_fit_cost_nats=.5*leverage))

scores = {m: [] for m in (0, 1, 2, 2.4, 3)}
for batch in range(n_reps // 256):
    eps = rng.standard_normal((len(z), 256))
    for m in scores:
        g = np.zeros(256)
        for train, test, inverse, ztr, zte, norm in folds:
            bhat = m*beta/sigma+(ztr @ eps[train])/norm
            e0 = (m*beta/sigma)*zte[:, None] + eps[test] - X[test] @ (inverse @ eps[train])
            delta = zte[:, None]*bhat[None, :]
            g += np.sum(delta * e0 - .5 * delta**2, axis=0)
        scores[m].extend(g)
cut = float(np.quantile(scores[0], .95))
out = dict(seed=2026120703, reps=n_reps, sigma=sigma, beta_per_decade=beta, cutoff_one_sided_5=cut,
           folds=E, oracle_sum_nats=sum(e["oracle_nats"] for e in E),
           extra_fit_cost_sum_nats=sum(e["extra_fit_cost_nats"] for e in E),
           effects={str(m): dict(mean=float(np.mean(a)), sd=float(np.std(a, ddof=1)),
                   chance_positive=float(np.mean(np.asarray(a)>0)), power=float(np.mean(np.asarray(a)>cut)))
                    for m, a in scores.items()})
print(json.dumps(out,indent=2))
