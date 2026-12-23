#!/usr/bin/env python3
"""Independent recount of D1 of D3-R (Claude, 23/12): reads only results/EQ8_D3/D1_OBS_FIT.json, D1_REPLICATES.jsonl and
D1_ADEQUACY.json; re-implements the joint criterion of PROTOCOL_EQ8_D3 § 6 / M-AQ rev. 3 (fixed list, statistic dropped if
undefined in > 5% of replicates, undefined observed -> |z| = inf, constant column decided on values, leave-one-out 95%
threshold, < 20 replicates or non-finite threshold -> non calibrato) without importing the frozen scripts."""
import json
import math
import sys
from pathlib import Path

import numpy as np

OUT = Path("results/EQ8_D3")


def fin(v):
    return v is not None and isinstance(v, (int, float)) and math.isfinite(v)


def zcol(x, col):
    vals = [v for v in col if fin(v)]
    if not fin(x) or not vals:
        return math.inf
    if all(v == vals[0] for v in vals):
        return 0.0 if x == vals[0] else math.inf
    mu = sum(vals) / len(vals)
    if len(vals) < 2:
        return math.inf
    sd = math.sqrt(sum((v - mu) ** 2 for v in vals) / (len(vals) - 1))
    return (x - mu) / sd if sd > 0 else math.inf


def kept(rows, keys):
    return [k for k in keys if sum(1 for r in rows if not fin(r.get(k))) / len(rows) <= 0.05]


def maxz(x, rows, keys):
    kk = kept(rows, keys)
    if not kk:
        return math.inf, {}, kk
    z = {k: zcol(x.get(k), [r.get(k) for r in rows]) for k in kk}
    return max(abs(v) for v in z.values()), z, kk


def main():
    obs = json.loads((OUT / "D1_OBS_FIT.json").read_text())
    reps = {}
    for line in (OUT / "D1_REPLICATES.jsonl").read_text().splitlines():
        if line.strip():
            x = json.loads(line)
            reps[x["key"]] = x  # last record per key
    reps = list(reps.values())
    n = len(reps)
    failed = [x for x in reps if x.get("diverged") or not x.get("ok")]
    good = [x for x in reps if not x.get("diverged") and x.get("ok") and x.get("stats")]
    unstable = [x for x in good if not x.get("stable")]
    replaced = [x for x in reps if x.get("replaced")]
    S = [x["stats"] for x in good]
    keys = sorted(set(obs["stats"]) | set().union(*[set(s) for s in S]))
    res = dict(replicates=n, keys_unique=len({x["key"] for x in reps}), failed=len(failed), unstable=len(unstable),
               replaced=len(replaced), good=len(good),
               failed_keys=sorted(x["key"] for x in failed), unstable_keys=sorted(x["key"] for x in unstable),
               failed_reasons=sorted({str(x.get("reason")) for x in failed}),
               rescue_used=sum(bool(x.get("rescue")) for x in reps),
               rescue_incomplete=sum(bool(x.get("rescue_incomplete")) for x in reps),
               starts_failed_total=sum(int(x.get("n_failed") or 0) for x in reps))
    if len(S) < 20:
        Z, thr, z, kk, cal = math.inf, math.nan, {}, [], False
    else:
        Z, z, kk = maxz(obs["stats"], S, keys)
        loo = [maxz(S[i], S[:i] + S[i + 1:], keys)[0] for i in range(len(S))]
        srt = sorted(loo)
        thr = float(np.quantile(loo, 0.95)) if all(math.isfinite(v) for v in srt[:math.ceil(0.95 * len(srt))]) \
            else math.inf
        cal = math.isfinite(thr)
    res.update(Z_obs=Z, Z_threshold=thr, dropped=[k for k in keys if k not in kk], criterion_calibrated=cal,
               adequate=bool(cal and Z <= thr),
               top_z=sorted(((k, v) for k, v in z.items()), key=lambda t: -abs(t[1]))[:6])
    res["calibrated"] = bool(res["failed"] <= 0.05 * n and res["unstable"] <= 0.10 * max(len(good), 1) and cal
                             and res["replaced"] <= 0.05 * n)
    res["observed_fit_stable"] = bool(obs.get("stable"))
    res["proceed"] = bool(res["adequate"] and res["calibrated"] and res["observed_fit_stable"])
    print(json.dumps(res, indent=1, default=float, ensure_ascii=False))
    adq = OUT / "D1_ADEQUACY.json"
    if adq.is_file():
        a = json.loads(adq.read_text())
        cmp = {}
        for k in ("replicates", "failed", "unstable", "replaced", "rescue_used", "rescue_incomplete",
                  "starts_failed_total", "adequate", "calibrated", "criterion_calibrated", "observed_fit_stable",
                  "proceed"):
            cmp[k] = (a.get(k), res[k], a.get(k) == res[k])
        for k in ("Z_obs", "Z_threshold"):
            av, mv = a.get(k), res[k]
            same = (av == mv) or (fin(av) and fin(mv) and abs(av - mv) <= 1e-9 * max(1.0, abs(av)))
            cmp[k] = (av, mv, bool(same))
        cmp["dropped"] = (a.get("statistics_dropped"), res["dropped"], a.get("statistics_dropped") == res["dropped"])
        allok = all(v[2] for v in cmp.values())
        print(json.dumps(dict(comparison=cmp, ALL_AGREE=allok), indent=1, default=float, ensure_ascii=False))
        return 0 if allok else 1
    print("D1_ADEQUACY.json non ancora presente: solo conteggio indipendente")
    return 0


if __name__ == "__main__":
    sys.exit(main())
