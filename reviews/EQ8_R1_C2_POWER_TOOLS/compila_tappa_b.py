"""Stage-B tables from the variant-A power summaries (R1, C2): thresholds, false positives, power, tau, margins,
form-2 specificity, adequacy ranges and the SHA-256 the gate requires. Prints Markdown; reads no observed response."""
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "scripts")
import eq8_hmi_r1 as E  # noqa: E402

POWER = Path(os.environ.get("EQ8_POWER_DIR", "results/EQ8_HMI/R1/POWER"))
SCALE = sys.argv[1] if len(sys.argv) > 1 else "sqrt"


def pct(v):
    return f"{100 * v[0]:.1f}% [{100 * v[1]:.1f}; {100 * v[2]:.1f}]"


def name(t, v):
    s = t["kind"] + (f" δ={t['delta']:.2f}" if "delta" in t else "") + (f" ℓ={t['lag']}" if "lag" in t else "") + \
        (f" κ={t['kappa']}" if "kappa" in t else "")
    return s + (f" · {json.dumps(v)}" if v else "")


out = []
for level in ("R1", "C2"):
    p = POWER / f"POWER_{level}_{SCALE}.json"
    s = json.loads(p.read_text())
    th = s["thresholds"]
    out.append(f"\n### {level} (variante {'A' if SCALE == 'sqrt' else 'B'}), {s['n_replicates']} repliche\n")
    out.append(f"SHA-256 `{p}`: `{hashlib.sha256(p.read_bytes()).hexdigest()}`\n")
    out.append("| Soglia | Valore (max per scenario nullo) | Quantile congiunto (riferimento) |\n|---|---:|---:|")
    for k in ("detect", "form2", "s0", "pred1", "eq19"):
        out.append(f"| {k} | {th[k]:.4g} | {th['pooled_reference'][k]:.4g} |")
    out.append(f"| τ (profilo, ΔSSE/SSE) | {th['tau']:.4g} | |")
    for m, v in th["margin"].items():
        out.append(f"| margine {float(m):.0%} | {v:.4g} | |")
    out.append("\n| Scenario (verifica) | n | rilevazione | forma (2) | τ identificato | τ coperto | eq. 19 | previsione 1 |"
               "\n|---|---:|---:|---:|---:|---:|---:|---:|")
    for r in s["scenarios"]:
        cov = pct(r["covered"]) if "covered" in r else "—"
        out.append(f"| {name(r['truth'], r['variant'])} | {r['n']} | {pct(r['detect'])} | {pct(r['form2'])} | "
                   f"{pct(r['identified'])} | {cov} | {pct(r['eq19'])} | {pct(r['pred1'])} |")
    out.append("\n| Scenario M2 (centrale) | τ vero (giorni) | τ stimato q10/50/90 |\n|---|---:|---|")
    for r in s["scenarios"]:
        if r["truth"]["kind"] == "M2" and not r["variant"]:
            q = r.get("tau_hat_q10_50_90")
            out.append(f"| δ={r['truth']['delta']:.2f} | {r.get('tau_true_days', float('nan')):.0f} | "
                       f"{', '.join(f'{x:.0f}' for x in q) if q else '—'} |")
    out.append("\n| Margine | dichiarabile | controlli falliti (falsa esclusione Wilson sup. > 5% o esclusione a δ=0 < 80%) |"
               "\n|---|---|---|")
    for m, d in s["margins_declarable"].items():
        bad = [f"{k}: {pct(c['false_exclusion'])} / {pct(c['exclusion_at_zero'])}" for k, c in d["checks"].items()
               if c is None or not c["ok"]]
        out.append(f"| {float(m):.0%} | {'sì' if d['declarable'] else 'no'} | {'; '.join(bad) if bad else '—'} |")
    f2 = s["form2_specificity"]
    out.append(f"\nForma (2) sotto M4 di sola crescita (δ = 20%): {pct(f2['form2_under_M4_rise'])}; "
               f"{'criterio di specificità superato' if f2['form2_claimable'] else 'criterio di specificità non superato'}.\n")
    ident = any(r["identified"][0] >= 0.80 for r in s["scenarios"] if r["truth"]["kind"] == "M2" and not r["variant"])
    out.append(f"τ identificabile (≥ 80% in almeno uno scenario dinamico centrale): {'sì' if ident else 'no, solo limiti'}.\n")
    rows = [json.loads(l) for l in (POWER / f"REPLICATES_{level}_{SCALE}.jsonl").read_text().splitlines()]
    reps = [r for r in rows if r["phase"] == "ver" and r["variant"] == {} and r["truth"]["kind"] in ("M0", "M1", "M3", "M5", "M2")]
    out.append("| Adeguatezza (repliche di verifica centrali) | min | max | repliche finite |\n|---|---:|---:|---:|")
    for model in ("M1", "M2"):
        for st in ("sd_cell", "ar1_cell"):
            v = [r["adequacy"][model][st] for r in reps if r.get("adequacy") and r["adequacy"][model][st] is not None
                 and np.isfinite(r["adequacy"][model][st])]
            out.append(f"| {model} {st} | {min(v):.4g} | {max(v):.4g} | {len(v)} / {len(reps)} |")
print("\n".join(out))
