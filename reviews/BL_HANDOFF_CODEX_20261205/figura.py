"""Reproduce the two-panel summary from the archived result tables."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).parent
cadence = json.loads((root/'campione_12h/RISULTATO.json').read_text())
sensitivity = json.loads((root/'sensibilita_pilota/SENSIBILITA.json').read_text())
fig, (a, b) = plt.subplots(1, 2, figsize=(10.8, 4.2), layout='constrained')
for j, hours in enumerate(('24h','12h')):
    row = cadence['counts'][f'common_{hours}']
    v = 100*row['estimate']
    lo, hi = 100*np.array(row['ci95_approx'])
    a.errorbar(v,j,xerr=[[v-lo],[hi-v]],fmt='o',color='#145779',capsize=4)
    a.text(hi+1.5,j,f'{v:.0f}%',va='center')
a.set(xlim=(0,64),yticks=[0,1],yticklabels=['24 ore','12 ore'],
      title='Supporto comune prima/dopo',xlabel='Regioni con ≥ 0,10 dex P1 comune (%)')
a.invert_yaxis()
for j,(key,flux,label) in enumerate([('40','P1','±40°, P1'),('40','USFLUX','±40°, USFLUX'),
                                    ('50_same_HARP','P1','±50°, P1'),
                                    ('50_same_HARP','USFLUX','±50°, USFLUX')]):
    row=sensitivity[key][flux]['C_w_minus_C_b']
    v=row['estimate']; lo,hi=row['ci95_pivot']
    b.errorbar(v,j,xerr=[[v-lo],[hi-v]],fmt='o' if j==0 else 's',
               color='#145779' if j==0 else '#88511e',capsize=4)
    b.text(hi+.13,j,f'{v:+.2f}°',va='center',fontsize=9)
b.axvline(0,color='#687078',linewidth=.8,linestyle='--')
b.set(xlim=(-2.8,8.0),yticks=range(4),yticklabels=['±40°, P1','±40°, USFLUX','±50°, P1','±50°, USFLUX'],
      title='Tilt dentro meno tra regioni',xlabel='Contrasto a 16° (gradi per decade di flusso)')
b.invert_yaxis()
for ax in (a,b):
    ax.spines[['top','right']].set_visible(False)
    ax.grid(axis='x',alpha=.2)
fig.savefig(root/'CONTRASTI_E_SUPPORTO.png',dpi=180)
