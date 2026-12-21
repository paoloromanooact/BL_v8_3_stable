#!/usr/bin/env python3
"""Independent recount of D-L stage D1 (Claude, 21/12/2026 evening).

Re-implements, without calling eq8_d_dynamo.joint_maxz, the joint adequacy criterion of protocol D1 (rules of M-AQ rev. 6:
statistics undefined in more than 5% of the replicates dropped; undefined kept value -> |z| = inf; sd = 0 -> z = 0 only
for exact equality; leave-one-out 95% threshold, non-finite if any of the lowest 95% is infinite; fewer than 20
replicates -> not calibrated), the counts (failed, unstable, replaced), the calibration and proceed rules, and checks the
receipt, the regime and the reproducibility of the observed M1 fit (one refit with the frozen code: --refit).
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else ROOT / "results/EQ8_D_L"


def zvec(x, M):
    out = []
    for j in range(M.shape[1]):
        col = M[:, j][np.isfinite(M[:, j])]
        if not np.isfinite(x[j]) or len(col) == 0:
            out.append(math.inf)
            continue
        mu = col.mean()
        sd = col.std(ddof=1) if len(col) > 1 else 0.0
        out.append((x[j] - mu) / sd if sd > 0 else (0.0 if np.all(col == x[j]) else math.inf))
    return np.array(out)


def kept(M):
    return [j for j in range(M.shape[1]) if np.mean(~np.isfinite(M[:, j])) <= 0.05]


def joint(obs, reps):
    keys = sorted(set(obs) | set().union(*[set(r) for r in reps]))
    R = np.array([[np.nan if r.get(k) is None else r.get(k, np.nan) for k in keys] for r in reps], float)
    if len(R) < 20:
        return math.inf, math.nan, False, [], False
    kp = kept(R)
    xo = np.array([np.nan if obs.get(k) is None else obs.get(k, np.nan) for k in keys], float)
    Z = float(np.max(np.abs(zvec(xo[kp], R[:, kp])))) if kp else math.inf
    zl = []
    for i in range(len(R)):
        M = np.delete(R, i, axis=0)
        kk = kept(M)
        zl.append(float(np.max(np.abs(zvec(R[i, kk], M[:, kk])))) if kk else math.inf)
    low = np.sort(zl)[:int(math.ceil(0.95 * len(zl)))]
    thr = float(np.quantile(zl, 0.95)) if np.all(np.isfinite(low)) else math.inf
    cal = bool(np.isfinite(thr))
    return Z, thr, bool(cal and Z <= thr), [k for j, k in enumerate(keys) if j not in kp], cal


def main():
    if (OUT / "FREEZE_DL.json").is_file():
        rec = json.loads((OUT / "FREEZE_DL.json").read_text())
        bad = [p for p, h in rec["sha256"].items() if hashlib.sha256(Path(p).read_bytes()).hexdigest() != h]
        print(f"ricevuta: {len(rec['sha256'])} impronte, discordanti {bad}")
    res = json.loads((OUT / "D1_ADEQUACY.json").read_text())
    fobs = json.loads((OUT / "D1_OBS_FIT.json").read_text())
    reps = [json.loads(l) for l in (OUT / "D1_REPLICATES.jsonl").read_text().splitlines()]
    keys = sorted(x["key"] for x in reps)
    assert len(set(keys)) == len(keys), "chiavi duplicate"
    seeds = sorted(44_600_000 + x["r"] + (500 if x.get("replaced") else 0) for x in reps)
    good = [x for x in reps if not x.get("diverged") and x.get("ok") and x.get("stats")]
    n_fail = sum(1 for x in reps if x.get("diverged") or not x.get("ok"))
    n_unst = sum(1 for x in good if not x["stable"])
    n_repl = sum(1 for x in reps if x.get("replaced"))
    n_resc = sum(1 for x in reps if x.get("rescue"))
    Z, thr, adequate, dropped, cal_crit = joint(fobs["stats"], [x["stats"] for x in good])
    calibrated = bool(n_fail <= 0.05 * len(reps) and n_unst <= 0.10 * max(len(good), 1) and cal_crit
                      and n_repl <= 0.05 * len(reps))
    proceed = bool(adequate and calibrated and fobs["stable"])
    print(f"repliche {len(reps)} (indici {min(x['r'] for x in reps)}–{max(x['r'] for x in reps)}), semi {seeds[0]}–{seeds[-1]}; "
          f"fallite {n_fail}, instabili {n_unst}, sostituite {n_repl}, con riserva {n_resc}")
    print(f"Z_oss {Z:.4f}, soglia {thr:.4f}, adeguato {adequate}, criterio calibrato {cal_crit}, statistiche scartate {dropped}")
    print(f"calibrato {calibrated}, fit osservato stabile {fobs['stable']}, procede {proceed}")
    chk = dict(Z_obs=(Z, res["Z_obs"]), Z_threshold=(thr, res["Z_threshold"]), adequate=(adequate, res["adequate"]),
               failed=(n_fail, res["failed"]), unstable=(n_unst, res["unstable"]), replaced=(n_repl, res["replaced"]),
               calibrated=(calibrated, res["calibrated"]), proceed=(proceed, res["proceed"]))
    mism = {k: v for k, v in chk.items() if not (v[0] == v[1] or (isinstance(v[0], float) and math.isclose(v[0], v[1], rel_tol=1e-9)))}
    print("discordanze col riepilogo:", mism or "nessuna")
    zobs = res.get("z", {})
    top = sorted(zobs.items(), key=lambda kv: -abs(kv[1]))[:5]
    print("|z| maggiori (riepilogo):", [(k, round(v, 2)) for k, v in top])
    if "--refit" in sys.argv:
        sys.path.insert(0, str(ROOT / "scripts"))
        import eq8_dl_dynamo as L
        yb, ya = L.observed()
        data, A = L._data()
        B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
        f = L.fit("M1", B)
        print(f"rifit osservato: ll {f['ll']:.6f} (registrato {fobs['ll']:.6f}), stabile {f['stable']}")
        reg = L.regime(f["p"])
        print("regime ricalcolato:", reg["regime"], {k: round(v, 4) for k, v in reg["linear_mode"].items()},
              "(registrato:", res["regime"]["regime"], ")")


if __name__ == "__main__":
    main()
