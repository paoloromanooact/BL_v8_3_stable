#!/usr/bin/env python3
"""D3-R2, reading of the diagnosis (step 1 of reviews/AUTONOMA_20261224/COMPITO.md). SYNTHETIC records only.
For every replicate and every start of S0/S1/S3: optimizer message, admissibility detail of the end point (divergence,
dominant period, sd of b on the fixed-seed admissibility run), omega violation, end log-likelihood (-fun, finite whenever
viol = 0) against the log-likelihood at the generating parameter, parameters at the bounds and the dynamical end point.
Nothing written to results/; eq8_d3_dynamo imported unchanged. Output: analisi_diagnosi.json and .txt in this folder.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import eq8_d3_dynamo as M  # noqa: E402

HERE = Path(__file__).resolve().parent
REPS = [3, 4, 38, 32, 49, 56, 69, 71, 16, 0, 1]
DYNK = ("al0", "om", "ta", "tb", "tbl", "tom", "q", "sig")


def main():
    out, lines = {}, []
    obs = json.loads((HERE.parents[1] / "results/EQ8_D3/D1_OBS_FIT.json").read_text())["p"]
    ok0, det0 = M.admissible(obs, detail=True)
    lines.append(f"generatore (fit osservato di M1): ammissibile={ok0} {det0} regime={M.regime(obs)}")
    for r in REPS:
        d = json.loads((HERE / f"DIAGNOSI_{r}.json").read_text())
        llg = d["ll_at_generating_parameter"]
        rr = dict(ll_gen=llg, strategies={})
        lines.append(f"\n=== replica {r}  ll(generatore) = {llg:.3f}")
        for sname in ("S0", "S1", "S3"):
            st = d[sname]["starts"]
            recs = []
            for s in st:
                if "u" not in s:
                    recs.append(dict(kind=s["kind"], error=s.get("error")))
                    continue
                p, viol = M.from_unit(np.asarray(s["u"]), M.FREE["M1"])
                ok, det = M.admissible(p, detail=True)
                ll_end = -s["fun"] if s["fun"] < M.PENALTY / 2 and viol == 0.0 else None
                recs.append(dict(kind=s["kind"], msg=s["msg"][:40], nit1=s["nit1"], success=s["success"],
                                 admissible=ok, adm=det, viol=s["viol"], ll_end=ll_end,
                                 dll_vs_gen=None if ll_end is None else ll_end - llg, ok_strict=s["ok_strict"],
                                 at_bound=s["at_bound"], dyn={k: round(p[k], 4) for k in DYNK}))
            rr["strategies"][sname] = recs
            fin = [x for x in recs if x.get("ll_end") is not None]
            best = max(fin, key=lambda x: x["ll_end"]) if fin else None
            n_ok = sum(1 for x in recs if x.get("ok_strict"))
            lines.append(f"  {sname}: partenze {len(recs)}, convergenti {n_ok}, non ammissibili "
                         f"{sum(1 for x in recs if x.get('admissible') is False)}, "
                         f"periodi {sorted(round(x['adm'].get('period', float('nan')), 1) for x in recs if 'adm' in x)}, "
                         f"sd_b {sorted(round(x['adm'].get('sd_b', float('nan')), 2) for x in recs if 'adm' in x)}")
            if best:
                lines.append(f"     miglior punto d'arrivo: ll - ll(gen) = {best['dll_vs_gen']:+.2f}, ammissibile "
                             f"{best['admissible']}, {best['adm']}, dyn {best['dyn']}, ai bordi {best['at_bound']}")
        out[r] = rr
    (HERE / "analisi_diagnosi.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    (HERE / "analisi_diagnosi.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
