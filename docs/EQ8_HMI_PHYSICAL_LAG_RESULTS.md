# Formule fisiche (1) e (2), ritardo e disponibilità del proxy azimutale

11 dicembre 2026. **La formula (2) non migliora la previsione rispetto alla (1) sulla misura primaria di efficienza, né con il proxy integrale né con quello mascherato.** Il [protocollo congelato](PROTOCOL_EQ8_HMI_PHYSICAL_LAG.md) confronta direttamente entrambe le forme del [PDF](sharp_bl_diagnostics.pdf) e una forma ad ampiezza ritardata. Le risposte sono quelle già costruite su flusso, area e area minima. Il confronto è descrittivo su dati già analizzati in precedenza. Su 292 celle comuni fra proxy integrale e mascherato, 279 su 167 CR hanno entrambi i proxy anche per tutti i ritardi da 0 a 4 CR. Ci sono 16 blocchi di verifica.

## Il proxy mascherato e i fit

Il [pilota con maschere](EQ8_HMI_MASK_RESULTS.md) ha prodotto una serie magnetica utilizzabile. Nelle 292 celle comuni, la regressione con coefficiente libero su (dT/dt)² aumenta l'errore quadratico medio dell'efficienza in flusso dell'1,01% con la maschera reale, e dell'1,16% con il proxy integrale sulla stessa selezione. I risultati qui sotto rispondono alla domanda più specifica sul fit diretto delle forme fisiche, con un campione comune di 279 celle anche per il modello ritardato.

| Proxy | Risposta | RMSE sulle celle di stima (1) / (2) / ritardo | RMSE fuori blocco (1) / (2) / ritardo |
|---|---|---|---|
| Integrale | ε flusso, Mm | 12,27621 / 12,27621 / 12,27617 | 12,45793 / 12,46063 / 12,54431 |
| Mascherato | ε flusso, Mm | 12,27621 / 12,27621 / 12,27080 | 12,45793 / 12,45793 / 12,54249 |
| Integrale | ε area, Mm | 12,51275 / 12,51275 / 12,51275 | 12,68887 / 12,68910 / 12,77596 |
| Mascherato | ε area, Mm | 12,51275 / 12,51275 / 12,50829 | 12,69010 / 12,69010 / 12,78376 |
| Integrale | ε minima | 0,15298 / 0,15298 / 0,15243 | 0,15981 / 0,15981 / 0,15905 |
| Mascherato | ε minima | 0,15269 / 0,15269 / 0,15207 | 0,15929 / 0,15929 / 0,15861 |

Per il flusso mascherato il ritardo selezionato sull'intero campione è 3 CR. La forma ritardata migliora leggermente l'adattamento, mentre fuori blocco il suo MSE è maggiore dell'1,36% e migliora solo 7 dei 16 blocchi. Sull'efficienza minima il ritardo riduce il MSE di circa 0,85–0,95%, con vantaggio in 8 blocchi su 16 e senza un riscontro nell'efficienza principale.

Nel fit a campione intero della (2), per flusso e area i coefficienti a e b si fermano al bordo zero per entrambi i proxy. Anche l'effetto d'ampiezza, nella specifica fisica vincolata, resta senza sostegno in quel campione. Per il proxy minimo b resta a zero. Il pareggio della (2) con la (1) non identifica τ, e la curva in ampiezza della (1) è soltanto il riferimento più semplice di questo confronto. Il risultato non dimostra l'assenza del meccanismo dinamico sul Sole.

I 16 blocchi riproducono gli RMSE e le somme di errori delle sei combinazioni. Il collaudo sintetico ha recuperato coefficienti positivi iniettati e b≈0 nel caso ampiezza sola. Code, soglie numeriche e selezione delle rotazioni restano quelle del protocollo.

## Sinottiche vettoriali HMI

La richiesta pubblica di metadati JSOC per `hmi.b_synoptic_small[2097-2316]` ha restituito **220 record** senza rotazioni mancanti e con `QUALITY=0x00000000`. Il segmento azimutale si chiama `Bp`. Ho verificato la lettura di un vero FITS per **CR 2284**, griglia 720×360. Il server dei dati reindirizza il link pubblico; il FITS scaricato come archiviato riporta la matrice, mentre le coordinate CEA si ottengono dai metadati DRMS del record. In quella mappa la fascia 0–40° ha copertura finita completa in entrambi gli emisferi. La media con segno è −1,89 G a Nord e +2,26 G a Sud. Un record verifica formato, coordinate e scala del singolo campo azimutale. Una derivata richiede finestre consecutive e un confronto sistematico con le sinottiche radiali. [Documentazione HMI delle sinottiche vettoriali](https://spd.aas.org/solarnews/2016/18/) · [Cameron et al. 2018, campo azimutale medio](https://arxiv.org/abs/1710.07126)

La verifica successiva è un pilota sulle sole immagini in finestre continue che coprano crescita e declino nei due emisferi, includendo episodi distinti dal blocco 2280–2291. Si fisseranno segno, proiezione, copertura e controlli di campo debole prima di misurare la derivata Bφ. Si confronterà poi questa serie con i due proxy radiali, prima di riutilizzare le efficienze. I criteri e i meccanismi concorrenti sono nella [rassegna bibliografica pubblicata](EQ8_BL_LITERATURE_AND_NEXT_TEST.md).

Il [pilota vettoriale successivo](EQ8_HMI_VECTOR_RESULTS.md) documenta la misura delle derivate Bφ e il limite trovato nel ciclo 24.

## Riproduzione

```bash
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B scripts/eq8_hmi_physical.py run --out results/EQ8_HMI/ANALYSIS/PHYSICAL_LAG.json
```

Per l'inventario: interfaccia `jsoc_info`, operazione `rs_list`, serie `hmi.b_synoptic_small[2097-2316]`, chiavi `CAR_ROT,T_OBS,QUALITY`, segmento `Bp`. I metadati e il FITS del controllo restano locali.

| Prodotto locale | SHA-256 |
|---|---|
| `PHYSICAL_LAG.json` | `e5e78d3140016a43485dc0f8e33b4668d765b67878a833b1b192d97e1adaa771` |
| inventario JSOC | `41f879040f46c37eb5eaccc110c03f14405921d1c8231f158b3816c861c52bc6` |
| FITS vettoriale Bp CR 2284 | `4d2d23d7a035c55f1b8fae9c68c170e2bac618d6a754f74da4bd0a2d4fab2ec8` |
| metadati CEA JSOC CR 2284 | `fa4f49dcc74bbed970e81bcf555481e4b2efeb19153eb160ec0d0d601f94860a` |

La [calibrazione di potenza successiva](EQ8_HMI_POWER_RESULTS.md) misura quanto il disegno
può distinguere la forma (2) dalla forma (1) e dal ritardo.
