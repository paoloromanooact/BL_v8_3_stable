#!/usr/bin/env python3
"""Independent numerical review of the Eq. (1), (2), (8), (13), (15)–(17), (24) comparison.

Read the corrected, post-hoc Bayesian likelihood grids for the 15 definitions of T.
Recompute trapezoid integrals without importing the fitting runner. Produce all model
probabilities, conditional tau posterior summaries, and the actual posterior densities.
No observed fits are performed here.
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

C = np.round(np.arange(0, .8001, .02), 4)
TAU_PRIORS = {'primary': (.1, 5.), 'short': (.1, 2.), 'long': (.5, 10.), 'wide': (.05, 10.)}
C_PRIORS = {'primary': .5, 'narrow': .3, 'wide': .8}
X = np.unique(np.r_[np.linspace(np.log10(.05), np.log10(10), 31), np.log10(sorted({x for p in TAU_PRIORS.values() for x in p}))])
LABELS = ['01 SSN mensile', '01b SSN, segno dopo SG', '01c SSN alle CR', '02 SSN per CR', '03 Bᵣ HMI mascherato', '04 Bᵣ senza maschera', '04b Bᵣ − minimo', '05 Bᵣ MDI+HMI', '06 Bᵣ MDI+HMI soglia', '07 Tₛᵧₙ diretto', '07b Tₛᵧₙ integrale', '08 SHARP giornaliero', '09 Aree', '10 Bφ vettoriale pilota', '11 SIGNED globale']


def area(x, y):
    widths = np.diff(x).reshape((-1,) + (1,) * (y.ndim - 1))
    return np.sum(widths * (y[1:] + y[:-1]) / 2, axis=0)


def integrate(grid, cmax, bounds):
    ci = C <= cmax + 1e-12
    lo, hi = np.log10(bounds)
    ti = (X >= lo - 1e-12) & (X <= hi + 1e-12)
    x, c = X[ti], C[ci]
    l0 = grid['l0']
    l1 = np.asarray(grid['l1'])
    l2 = np.asarray(grid['l2'])
    shift = max(l0, l1.max(), l2.max())
    assert np.isclose(l1[0], l0) and np.allclose(l2[0], l0)
    z0 = np.exp(l0 - shift)
    z1 = area(c, np.exp(l1[ci] - shift)) / cmax
    u = area(c, np.exp(l2[np.ix_(ci, ti)] - shift)) / cmax
    normalization = area(x, u)
    z2 = normalization / (hi - lo)
    p = np.array([z0, z1, z2]) / (z0 + z1 + z2)
    density = u / normalization
    cdf = np.r_[0, np.cumsum(np.diff(x) * (density[1:] + density[:-1]) / 2)]
    cdf /= cdf[-1]
    q = 10 ** np.interp([.05, .5, .95], cdf, x)
    return p, np.log10([z1 / z0, z2 / z1, z2 / z0]), q, 1 - np.interp(0, x, cdf), (hi - max(lo, 0)) / (hi - lo), x, density


def draw(ordered, summary, density, output):
    primary = summary[(summary.prior_c == 'primary') & (summary.prior_tau == 'primary')]
    d = density[(density.prior_c == 'primary') & (density.prior_tau == 'primary')]
    fig, axes = plt.subplots(5, 3, figsize=(11.7, 12.6), sharex=True, sharey=True)
    max_y = max(d.density_log10_tau.max(), d.prior_density_log10_tau.max())
    for ax, version, label in zip(axes.flat, ordered, LABELS):
        for level, color, ls in [('R1', '#155c89', '-'), ('C2', '#b34b32', '--')]:
            g = d[(d.version == version) & (d.level == level)]
            assert len(g)
            ax.plot(g.tau_years, g.density_log10_tau, color=color, ls=ls, label=level, lw=1.6)
        ax.plot([.1, 5], [1 / np.log10(50)] * 2, color='#444444', ls=':', label='Prior', lw=1.3)
        ax.axvline(1, color='#aaaaaa', lw=.7)
        ax.set_title(label, fontsize=10)
        ax.set_xscale('log')
        ax.set_xlim(.1, 5)
        ax.set_ylim(0, max_y * 1.08)
        ax.set_xticks([.1, .3, 1, 3, 5], labels=['0,1', '0,3', '1', '3', '5'])
        ax.grid(axis='y', alpha=.2)
    axes[0, 0].legend(loc='upper left', fontsize=8, frameon=False)
    fig.suptitle('Eq. (2), (8), (15)–(17) — posteriore del tempo τ per ogni definizione di T\nForma dinamica M2, risposta HMI, prior primari', fontsize=14)
    fig.supxlabel('τ (anni), prior log-uniforme 0,1–5 anni', y=.047)
    fig.supylabel('Densità di log₁₀ τ, condizionata a M2')
    fig.tight_layout(rect=(.025, .08, 1, .95))
    fig.text(.5, .017, 'R1: regioni  •  C2: rotazione × emisfero  •  c ∼ U(0; 0,5)  •  Estensione post hoc del passo A, rumore fisso', ha='center', fontsize=9)
    fig.savefig(output / 'T4_posteriore_tau_tutti_T.png', dpi=180, bbox_inches='tight')
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(12, 8.5), sharey=True)
    for ax, level in zip(axes, ['R1', 'C2']):
        g = primary[primary.level == level].set_index('version').loc[ordered]
        iy = np.arange(len(g))[::-1]
        ax.scatter(g.P_M2, iy+.14, label='P(M2 | dati), tre modelli', color='#b34b32', marker='o', s=32)
        ax.scatter(g.P_M2_given_quenching, iy-.14, label='P(M2 | dati, M1 o M2)', color='#155c89', marker='D', s=30)
        ax.axvline(1/3, color='#b34b32', lw=1, ls=':')
        ax.axvline(.5, color='#155c89', lw=1, ls=':')
        ax.set_yticks(iy, LABELS)
        ax.set_xlim(0, 1)
        ax.set_xlabel('Probabilità a posteriori')
        ax.set_title(f'{level}: ' + ('regioni' if level == 'R1' else 'rotazione × emisfero'))
        ax.grid(axis='x', alpha=.2)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', bbox_to_anchor=(.5, .045), fontsize=9, frameon=False, ncol=2)
    fig.text(.5, .018, 'Righe punteggiate: probabilità a priori di 1/3 (tre modelli) e 1/2 (M1 o M2).', ha='center', fontsize=9)
    fig.suptitle('Eq. (1)–(2) e (8) — probabilità della forma dinamica M2\nPrior equiprobabili entro i modelli confrontati; risposta HMI', fontsize=14)
    fig.tight_layout(rect=(0, .1, 1, .95))
    fig.savefig(output / 'T5_probabilita_forma_dinamica_tutti_T.png', dpi=180, bbox_inches='tight')
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    results = args.root / 'results/EQ8_A_ALL_T'
    args.output.mkdir(parents=True, exist_ok=True)
    grids = json.loads((results / 'GRIDS.json').read_text())
    pm = pd.read_csv(results / 'A_ALL_T_MODEL_PROB.csv').set_index(['version','level','prior_c','prior_tau'])
    bf = pd.read_csv(results / 'A_ALL_T_BF.csv').set_index(['version','level','prior_c','prior_tau'])
    t = pd.read_csv(results / 'A_ALL_T_TAU.csv').set_index(['version','level','prior_tau'])
    bic = pd.read_csv(args.root / 'results/EQ8_BIC/BIC_TAU_BY_T_VERSION.csv').set_index(['version','level'])
    assert len(grids) == 30 and len(pm) == len(bf) == 360 and len(t) == 120
    assert pm.index.is_unique and bf.index.is_unique and t.index.is_unique
    assert set(grids) == {f'{v}/{l}' for v,l in bic.index}
    rows, densities = [], []
    max_diff = dict(p=0., log10BF=0., posterior=0.)
    for key, grid in grids.items():
        version, level = key.split('/')
        n = int(bic.loc[(version,level), 'n_rows'])
        for kc, cmax in C_PRIORS.items():
            for kt, bounds in TAU_PRIORS.items():
                k = (version,level,kc,kt)
                p, b, q, prob, prior_prob, x, density = integrate(grid,cmax,bounds)
                assert int(pm.loc[k,'n']) == int(bf.loc[k,'n']) == n
                max_diff['p'] = max(max_diff['p'], np.max(np.abs(p - pm.loc[k,['P_M0','P_M1','P_M2']].to_numpy(float))))
                max_diff['log10BF'] = max(max_diff['log10BF'], np.max(np.abs(b - bf.loc[k,['log10_BF10','log10_BF21','log10_BF20']].to_numpy(float))))
                if kc == 'primary':
                    tr = t.loc[(version,level,kt)]
                    tq = json.loads(tr.ci90_yr)
                    max_diff['posterior'] = max(max_diff['posterior'], np.max(np.abs(np.r_[q,prob,prior_prob] - [tq[0],tr.median_yr,tq[1],tr.P_tau_gt_1yr,tr.prior_P_tau_gt_1yr])))
                rows.append(dict(version=version,level=level,n=n,n_cr=int(bic.loc[(version,level),'n_cr']),prior_c=kc,prior_tau=kt,
                    P_M0=p[0],P_M1=p[1],P_M2=p[2],P_M2_given_quenching=p[2]/(p[1]+p[2]),log10_BF21=b[1],q05_tau_years=q[0],median_tau_years=q[1],q95_tau_years=q[2],P_tau_gt_1yr_given_M2=prob,prior_P_tau_gt_1yr=prior_prob))
                densities.extend(dict(version=version,level=level,prior_c=kc,prior_tau=kt,log10_tau_years=xx,tau_years=10**xx,density_log10_tau=dd,prior_density_log10_tau=1/np.log10(bounds[1]/bounds[0])) for xx,dd in zip(x,density))
    assert max(max_diff.values()) < 2e-10, max_diff
    summary, density = pd.DataFrame(rows),pd.DataFrame(densities)
    summary.to_csv(args.output/'A_ALL_T_RECOUNT_PROBABILITIES.csv',index=False)
    density.to_csv(args.output/'A_ALL_T_POSTERIOR_DENSITIES.csv',index=False)
    ordered=list(dict.fromkeys(summary.version))
    assert len(ordered)==15
    draw(ordered,summary,density,args.output)
    (args.output/'RECOUNT_VALIDATION.json').write_text(json.dumps({'cases':len(grids),'prior_combinations':len(summary),'max_abs_diff':max_diff},indent=2)+'\n')
    p=summary[(summary.prior_c=='primary') & (summary.prior_tau=='primary')]
    print(p[['version','level','n','P_M0','P_M1','P_M2','P_M2_given_quenching','median_tau_years','P_tau_gt_1yr_given_M2']].round(4).to_string(index=False))
    print('Validation:',max_diff)


if __name__ == '__main__':
    main()
