"""B1 (rev. 3, point 2): fast code against the frozen runner on the B1 path (families separated, O1-O3 statistics).
Synthetic responses only. Writes the maximum absolute difference of every decision statistic per replicate."""
import json, sys, time
sys.path.insert(0, "scripts")
import numpy as np
import eq8_b1_mwo as B, eq8_hmi_r1 as E, eq8_fast as F

S = B.setup()
summ = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/eq8_b1_dry/SUMMARY_B1_C2.json"))
ctx = dict(thr={int(k): v for k, v in summ["thresholds"].items()}, centre={int(k): v for k, v in summ["node_centres"].items()},
           scale=summ["scale"], lo=summ["envelope"]["lo"], hi=summ["envelope"]["hi"])
S["gen"] = B.generator(B.synthetic_response(S), S)
KEYS = ("O1", "detect_general", "form2", "s0", "pred1", "eq19", "m1_over_m0", "delta", "a")
cases = [("C2", {"kind": "M1"}, 11), ("C2", {"kind": "M2", "delta": 0.2}, 12), ("C2", {"kind": "M2tau", "tau_yr": 3}, 13),
         ("C2", {"kind": "M5", "kappa": 3}, 14), ("C2", {"kind": "M2", "delta": 0.3}, 15), ("C2", {"kind": "M0"}, 16),
         ("R1", {"kind": "M2", "delta": 0.2}, 17),
         # rev. 5 (Codex): strong effects, so that O1 / tau publication / form 2 (which uses M4) are exercised
         ("C2", {"kind": "M2", "delta": 0.5}, 21), ("C2", {"kind": "M2tau", "tau_yr": 5, "amp": 0.2}, 22),
         ("C2", {"kind": "M4_rise", "delta": 0.3}, 23), ("C2", {"kind": "M2tau", "tau_yr": 2, "amp": 0.2}, 24),
         # rev. 6 (Codex): reduced noise (x 0.25, declared, synthetic only) so that tau publication and form 2 are positive
         ("C2", {"kind": "M2tau", "tau_yr": 2, "amp": 0.2, "noise": 0.25}, 31), ("C2", {"kind": "M2", "delta": 0.5, "noise": 0.25}, 32),
         ("C2", {"kind": "M2tau", "tau_yr": 5, "amp": 0.2, "noise": 0.25}, 33), ("C2", {"kind": "M2", "delta": 0.3, "noise": 0.25}, 34)]
for level, truth, seed in cases:
    rng = np.random.default_rng(90_810_000 + seed)
    t = {k: v for k, v in truth.items() if k != "noise"}
    y = B.mean_for(t, S["gen"], S) + truth.get("noise", 1.0) * B.noise(rng, S["gen"], S, B.CENTRAL, {})
    truth = t
    lv, P = S["lv"][level], S["P"][level]
    yy = lv.aggregate(y)
    tt = B.tau_true_of(truth, S["ref"])
    F.uninstall(E); t0 = time.time(); a = B.procedure(yy, lv, P, S["ref"], S["masks"][level], tt, y); ta = time.time() - t0
    F.install(E); t0 = time.time(); b = B.procedure(yy, lv, P, S["ref"], S["masks"][level], tt, y); tb = time.time() - t0
    row = dict(level=level, truth=truth, t_runner=round(ta, 1), t_fast=round(tb, 1),
               diffs={k: float(abs(a[k] - b[k])) for k in KEYS}, tau=[a["tau"], b["tau"]],
               margins=max(abs(a["margins"][m] - b["margins"][m]) for m in a["margins"]),
               tau_profile=float(np.max(np.abs(np.array(a["tau_profile"]) - np.array(b["tau_profile"])))),
               tau_true_profile=float(abs(a.get("tau_true_profile", 0) - b.get("tau_true_profile", 0))),
               adequacy=max(abs(a["adequacy"][m][s] - b["adequacy"][m][s]) for m in ("M1", "M2") for s in ("sd_cell", "ar1_cell")))
    if level == "C2":
        da, db = B.decide(a, ctx), B.decide(b, ctx)
        row["decisions_equal"] = da == db
        row["decisions"] = da
        k = da["node"]
        row["min_distance_to_threshold"] = min(abs(a[s] - ctx["thr"][k][s]) for s in ("O1", "detect_general", "m1_over_m0", "form2"))
    print(json.dumps(row), flush=True)
