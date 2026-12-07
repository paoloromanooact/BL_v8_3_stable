"""Common-support audit and field-noise anchors, entirely without tilt."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr


def quantile(values, q):
    return [float(v) for v in np.quantile(values, q)]


def common_support(d, node, width=500):
    """Intersection of central 90% flux ranges on either side of the node, within cycle and hemisphere."""
    result = []
    eligible = pd.Series(False, index=d.index)
    for (cycle, hemisphere), group in d.groupby(["cycle", "hemisphere"]):
        below = group.loc[group.Bmax_G.between(node - width, node, inclusive="left"), "log_flux"]
        above = group.loc[group.Bmax_G.between(node, node + width), "log_flux"]
        if min(len(below), len(above)) < 20:
            raise ValueError(f"{cycle} {hemisphere}: too few covariates to estimate the 5th and 95th percentiles")
        low1, high1 = quantile(below, [.05, .95])
        low2, high2 = quantile(above, [.05, .95])
        lo, hi = max(low1, low2), min(high1, high2)
        eligible.loc[group.index] = group.log_flux.between(lo, hi)
        pool = group[eligible.loc[group.index]]
        result.append(dict(node_G=node, cycle=int(cycle), hemisphere=hemisphere, log_flux_low=lo, log_flux_high=hi,
                           support_n=len(pool), under=int((pool.Bmax_G < node).sum()), at_or_over=int((pool.Bmax_G >= node).sum()),
                           flank_under=len(below), flank_at_or_over=len(above)))
    return eligible, result


def noise_anchors(p, column):
    p = p[p.T_REC != p.T_REC_control]
    delta = p[f"control_{column}"] - p[column]
    center = float(delta.median())
    mad = float(np.median(np.abs(delta - center)))
    return dict(n=len(p), median_shift_G=center, mad_G=mad, scaled_mad_G=1.4826 * mad,
                q10_q50_q90_G=quantile(delta, [.10, .50, .90]))


def report(out):
    d = pd.read_csv(out / "CAMPO_PRIMARI.csv")
    p = pd.read_csv(out / "CAMPO_APPAIATO.csv")
    d["log_flux"] = np.log10(d.phi_mx)
    d["quartile"] = pd.qcut(d.log_flux, 4, labels=False) + 1
    assert len(d) == d.HARPNUM.nunique() == 2485 and len(p) == 128
    assert np.isfinite(d[["Bmax_G", "Bp999_G", "log_flux", "LON_FWT", "n_pixels"]]).all().all()
    assert (d.Bp999_G <= d.Bmax_G).all() and (d.Bmax_G <= d.Bmax_bitmap1_G).all()
    table, nodes, counts = [], {}, []
    for node in (2000, 2500):
        support, by_cell = common_support(d, node)
        table.extend(by_cell)
        d[f"common_{node}"] = support
        d[f"at_or_over_{node}"] = d.Bmax_G >= node
        rank = float((d.Bmax_G < node).mean())
        robust = float(np.quantile(d.Bp999_G, rank))
        nodes[str(node)] = dict(primary_tail=int((d.Bmax_G >= node).sum()), empirical_cdf_below=rank, percentile_node_G=robust,
                                percentile_tail=int((d.Bp999_G >= robust).sum()), common_n=int(support.sum()),
                                common_below=int((support & (d.Bmax_G < node)).sum()),
                                common_above=int((support & (d.Bmax_G >= node)).sum()))
        for (c, h, q), g in d.groupby(["cycle", "hemisphere", "quartile"]):
            s = g[f"common_{node}"]
            z = g[f"at_or_over_{node}"]
            counts.append(dict(node_G=node, cycle=c, hemisphere=h, quartile=q, below=int((~z).sum()),
                               at_or_over=int(z.sum()), common_below=int((s & ~z).sum()), common_at_or_over=int((s & z).sum())))
    covars = {"abs_lon": d.LON_FWT.abs(), "log_pixels": np.log10(d.n_pixels), "log_flux": d.log_flux}
    corr = {f: {c: float(spearmanr(d[f], x).statistic) for c, x in covars.items()} for f in ("Bmax_G", "Bp999_G")}
    legacy_delta = d.Bmax_bitmap1_G - d.Bmax_G
    output = dict(sample_n=len(d), support_rule="intersection of 5%-95% log10(P1) ranges within ±500 G flanks, per cycle×hemisphere",
                  nodes=nodes, spearman_r=corr,
                  paired={c: noise_anchors(p, c) for c in ("Bmax_G", "Bp999_G")},
                  legacy_mask_audit=dict(n_changed=int((legacy_delta != 0).sum()), max_abs_diff_G=float(legacy_delta.max()),
                                         n_cross_2500=int(((d.Bmax_bitmap1_G >= 2500) != (d.Bmax_G >= 2500)).sum())))
    d.to_csv(out / "DISEGNO_CAMPO.csv", index=False)
    pd.DataFrame(table).to_csv(out / "SUPPORTO_PER_CELLA.csv", index=False)
    pd.DataFrame(counts).to_csv(out / "CONTEGGI_PER_QUARTILE_CELLA.csv", index=False)
    (out / "RIEPILOGO_A1_A3.json").write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
    print(json.dumps(output, indent=2, allow_nan=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out", type=Path)
    report(ap.parse_args().out)
