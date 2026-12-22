"""Independent recount by Claude of M-AQ stage D1 (docs/PROTOCOL_EQ8_D_MAQ.md § 6): reads D1_OBS_FIT.json,
D1_REPLICATES.jsonl and D1_ADEQUACY.json in the given directory and recomputes, with an own implementation of the joint
criterion (not the driver's joint_maxz), Z_obs, the leave-one-out threshold, the counts and the decision; the observed
quasi-likelihood and statistics are recomputed at the reported parameter with the driver's filter.
Usage: python3 claude_riconteggio_maq_d1.py DIR [--observed]. Nothing is written."""
import json, sys
import numpy as np
sys.path.insert(0, "scripts")
import eq8_maq_dynamo as M

out = M.Path(sys.argv[1])
observed = "--observed" in sys.argv
if observed:
    M.verify_receipt()
fo = json.loads((out / "D1_OBS_FIT.json").read_text())
res = json.loads((out / "D1_ADEQUACY.json").read_text())
reps = [json.loads(l) for l in (out / "D1_REPLICATES.jsonl").read_text().splitlines()]
keys_r = sorted(x["key"] for x in reps)
assert len(set(keys_r)) == len(keys_r), "chiavi duplicate"
good = [x for x in reps if not x.get("diverged") and x.get("ok") and x.get("stats")]
n_fail = sum(1 for x in reps if x.get("diverged") or not x.get("ok"))
n_unst = sum(1 for x in good if not x["stable"])
n_repl = sum(1 for x in reps if x.get("replaced"))
print("repliche", len(reps), "buone", len(good), "fallite", n_fail, "instabili", n_unst, "sostituite", n_repl)
# observed: recompute ll and statistics at the reported parameter
if observed:
    yb, ya = M.observed()
    data, A = M._data()
    ll = M.loglik(fo["p"], M.with_obs(A, yb, ya))
    st = M.adequacy_stats(fo["p"], A, yb, ya)
    print("ℓ osservato ricalcolato", ll, "riportato", fo["ll"], "scarto", abs(ll - fo["ll"]))
    print("max scarto statistiche", max(abs(st[k] - fo["stats"][k]) for k in st))


def z_own(x, col):
    col = col[np.isfinite(col)]
    if not np.isfinite(x) or len(col) == 0:
        return np.inf
    if np.all(col == col[0]):
        return 0.0 if x == col[0] else np.inf
    sd = col.std(ddof=1)
    return (x - col.mean()) / sd


keys = sorted(fo["stats"])
R = np.array([[np.nan if x["stats"].get(k) is None else x["stats"][k] for k in keys] for x in good], float)
undef = np.mean(~np.isfinite(R), axis=0)
kept = [j for j in range(len(keys)) if undef[j] <= 0.05]
zo = {keys[j]: z_own(fo["stats"][keys[j]] if fo["stats"][keys[j]] is not None else np.nan, R[:, j]) for j in kept}
Z = max(abs(v) for v in zo.values())
zl = []
for i in range(len(R)):
    Mi = np.delete(R, i, axis=0)
    kk = [j for j in range(len(keys)) if np.mean(~np.isfinite(Mi[:, j])) <= 0.05]
    zl.append(max(abs(z_own(R[i, j], Mi[:, j])) for j in kk))
zs = np.sort(zl)
thr = float(np.quantile(zl, 0.95)) if np.all(np.isfinite(zs[:int(np.ceil(0.95 * len(zl)))])) else np.inf
adequate = bool(np.isfinite(thr) and Z <= thr and len(R) >= 20)
calibrated = bool(n_fail <= 0.05 * len(reps) and n_unst <= 0.10 * max(len(good), 1) and np.isfinite(thr)
                  and n_repl <= 0.05 * len(reps))
proceed = bool(adequate and calibrated and fo["stable"])
print("Z", Z, "riportato", res["Z_obs"], "| soglia", thr, "riportata", res["Z_threshold"])
print("adeguato", adequate, res["adequate"], "| calibrato", calibrated, res["calibrated"], "| procede", proceed, res["proceed"])
print("statistiche tolte", [keys[j] for j in range(len(keys)) if j not in kept], res["statistics_dropped"])
top = sorted(zo.items(), key=lambda kv: -abs(kv[1]))[:8]
print("z maggiori", [(k, round(v, 2)) for k, v in top])
dz = max(abs(zo[k] - res["z"][k]) for k in zo if np.isfinite(zo[k]))
print("max scarto z per statistica", dz)
ok = (abs(Z - res["Z_obs"]) < 1e-9 and abs(thr - res["Z_threshold"]) < 1e-9 and adequate == res["adequate"]
      and calibrated == res["calibrated"] and proceed == res["proceed"] and n_fail == res["failed"]
      and n_unst == res["unstable"] and dz < 1e-9)
print("CONFERMO: nessuna discordanza" if ok else "DISCORDANZA")
