# Scheda di lettura — ARISE v4.0 (Wang R., Jiang & Luo; catalogo e documentazione dati)

**Livello di lettura:** documentazione dati letta integralmente il 14 dicembre 2026: README v4.0, note interne dei due file
xlsx, codice `ARparameters.py`, `ARdetection.py` (funzioni `Get_ARP`, `RemoveRepeatAR`), `Batch_processing_MG_param.py`;
pagina Zenodo v4.0. Articoli I e II: ripresi dalle schede del 9/12 (`../NOTE_LETTURA_20261209/2308.06914.md`,
`2405.06224.md`, testo integrale letto allora), con verifica oggi dei passi del paper II su SHARP, NOAA e «fully emerged
phase» (pp. 2, 5, 7 del PDF arXiv v1). Nessuna analisi dei dati: lette solo intestazioni, prima e ultima riga, conteggi.
**Passaggio documentato:** sorgente all'emersione (Dᵢ, Dᵢᴮ, flussi, posizioni delle polarità) e trasporto verso i poli
(D_f, D_fᴮ con λ_R = 6,44°). Nessun elemento sulla dipendenza dal tasso.

## Domanda chiave: ARISE consente un confronto regione per regione con la nostra e_i?

**In parte sì, ma non con chiavi comuni.** Dettaglio:

| Requisito | ARISE v4 | Esito |
|---|---|---|
| Chiave HARP | assente | **no** |
| Chiave NOAA | assente (il NOAA compare solo come esempio nel paper II, Fig. 2: «NOAA number is 08936») | **no** |
| Tempo | solo il numero di CR della sinottica (`CR`) e un indice nella CR (`Label`); nessuna data | parziale |
| Posizione | latitudine e longitudine di Carrington dei baricentri pesati col flusso: polarità positiva, negativa e regione intera | **sì**: aggancio possibile per CR + posizione |
| Fase della regione | un record per regione, dalla sinottica, cioè al passaggio al meridiano centrale. Le ripetizioni (rapporto di flusso con la CR precedente > 0,85) e le regioni «non completamente emerse» (flusso nella CR successiva > flusso attuale, soglia 1) sono rimosse da `RemoveRepeatAR` | simile al nostro record primario (il più vicino al meridiano centrale, \|LON_FWT\| ≤ 30°). Ma ARISE tiene **un solo passaggio**, quello a flusso pieno, non necessariamente il primo |
| Dipolo iniziale per regione | `Di (G)`: (3/4π) ∬ B sin λ cos λ dλ dφ sui pixel della regione, dopo bilanciamento dei flussi; `Di_bmr (G)`: (3/4πR²) Φ̄ Δλ cos λ | **sì** |
| Flusso | `Flux(pos, Mx)`, `Flux(neg, Mx)`, aree per polarità in μHem, `Bmax(G)` | **sì** |
| Tilt e separazione | non sono colonne; si ricavano dai baricentri delle polarità (funzioni `Tilt` e `Distance` del codice) | ricavabili |
| Segno di Hale | non dato | va ricavato (ciclo × emisfero × ordine delle polarità) |

**Che cosa è possibile.**
- Aggancio per CR intera e distanza fra baricentri di Carrington. Il nostro catalogo ha `CR` (parte intera di CAR_ROT),
  `lon_pos`, `lat_pos`, `lon_neg`, `lat_neg` in gradi di Carrington e `NOAA_AR` (`docs/CATALOGUE_DICTIONARY.md:18–31`).
  L'aggancio va quindi fatto per posizione, non per identificativo. [nostro calcolo, non fatto]
- Una e_i «ARISE» indipendente dalla nostra: dalla Dᵢ_bmr per unità di flusso,
  Δλ cos λ = Dᵢ_bmr · 4πR²/(3 Φ̄), e quindi e_i ≈ R · Δλ cos λ, a meno del segno di allineamento al ciclo.
  Con la Dᵢ a pixel si ottiene la versione «mappa», cioè la verifica proposta in `docs/EQ8_BL_LITERATURE_AND_NEXT_TEST.md:9`
  (D_i = 3/(4πR²) ∫ B_r sin λ dA, diviso per ΣΦ). [nostro calcolo]
- Il rapporto Dᵢ/Φ **non dipende dal fattore 1,36** fra MDI e HMI, perché entrambi sono lineari in B. [nostro calcolo]
- La resa dopo il trasporto per unità di flusso, D_f/Φ, per regione: serve al test della resa polare (trasporto verso
  i poli), non a ε all'emersione.

**Che cosa non è possibile.**
- Nessuna chiave HARP o NOAA: l'aggancio per posizione resta ambiguo nei complessi di attività e per regioni vicine.
- Le regioni non coincidono per costruzione: ARISE rileva su sinottiche radiali con soglie 30 G (crescita, HMI) e area
  ≥ 351 pixel (≈ 412 Mm²), poi fonde frammenti vicini (dilatazione di 23 pixel). Le HARP hanno altri contorni.
- La fase non è l'emersione: è il passaggio al meridiano a flusso pieno. Né ARISE né il nostro record primario misurano
  la regione all'emersione.
- Nessuna incertezza per regione su Dᵢ, D_f, posizioni o flussi.
- Il tempo è solo la CR: per il nostro Ṫ (w = 7 CR) basta, ma l'età della regione non c'è.

**Alternativa con chiave HARP (solo ciclo 24).** Il paper II (p. 2) ricorda che Yeates (2020) fornisce Dᵢ e D_f per il
ciclo 24 «based on SHARPs data». Secondo la scheda `../NOTE_LETTURA_20261209/2008.03203.md` (righe 11–34) il database è su
Harvard Dataverse (doi 10.7910/DVN/1Z7YMT), un magnetogramma per SHARP, 3 maggio 2010 – 5 aprile 2020, 1090 BMR. Per un
confronto regione per regione **con la stessa HARP** è la fonte più diretta; ARISE copre in più il ciclo 25.

## 1. Riferimento completo (verificato)

- Dataset: Wang, R., Jiang, J. (supervisore), Luo, Y., «Active Region database for Influence on Solar cycle Evolution
  (ARISE): v4.0», Zenodo, 2 marzo 2026, doi **10.5281/zenodo.18830004**, licenza MIT. Il record madre di Zenodo è
  10.5281/zenodo.15076075 (v3.0, citato in arXiv:2506.01416). Verificato sulla pagina Zenodo (via WebFetch; l'API Zenodo
  rispondeva 403 da questa rete) e sul rilascio GitHub `v4.0` del 2 marzo 2026.
- Codice e file: https://github.com/Wang-Ruihui/A-live-homogeneous-database-of-solar-active-regions (tag v4.0).
- Articoli di riferimento citati dal README: paper I, ApJS 268, 55 (2023), doi 10.3847/1538-4365/acef1b; paper II, ApJ 971,
  110 (2024), doi 10.3847/1538-4357/ad5b5f (vedi schede del 9/12).
- Copia locale (fuori dal repository): `/storage/shared/gianluca/ARISE/ARISE_v4.0_github.tar.gz` (18,1 MB, SHA-256
  `2e8a44b60047be52264ed6f1b860f5e4217e7d855f3ae590e0d2a4aeec1a0914`), estratta in
  `/storage/shared/gianluca/ARISE/A-live-homogeneous-database-of-solar-active-regions-4.0/`. Lo zip Zenodo (18,1 MB) ha la
  stessa dimensione dichiarata; non è stato scaricato separatamente.

## 2. Che cosa misurano

Catalogo di regioni attive bipolari da sinottiche radiali MDI (`mdi.synoptic_Mr_96m`, CR 1909–2096) e HMI
(`hmi.Synoptic_Mr_720s`, dal CR 2097), con posizione, area, flusso, campo massimo e contributo al dipolo assiale
iniziale (Dᵢ) e finale (D_f), calcolati sulla configurazione reale e con l'approssimazione bipolare.

## 3. Dati e periodo

- README v4: CR **1909–2303**, maggio 1996 – ottobre 2025, cicli 23, 24 e 25. «Data from subsequent CRs will be
  continuously added.»
- **Incoerenza interna:** la nota nella prima cella di entrambi i file xlsx dice ancora «CR 1909 to 2290 … November 2024».
  Le righe arrivano però a CR 2303 (lettura dei file). Fa fede il contenuto; la nota non è aggiornata.
- `database_remove_repeat_ARs.xlsx`: 2854 righe di dati, CR 1909–2303; **1632 dal CR 2097 (HMI)**.
- `database_allARs.xlsx`: 3081 righe; 1743 dal CR 2097. Il README avverte: usare i dipoli di questo file con cautela,
  perché le regioni longeve sono registrate più volte.
- Copertura del nostro campione comune (CR 2106–2309): ARISE copre fino a CR 2303; **mancano le CR 2304–2309**.
- Colonne (17): CR, Label, Lat/Lon(pos), Lat/Lon(neg), Lat/Lon(whole), Area(pos, μHem), Area(neg, μHem), Flux(pos, Mx),
  Flux(neg, Mx), Bmax(G), Di (G), Df(G), Di_bmr(G), Df_bmr(G).
- `ARmaps.zip` (20,8 MB compressi, 3042 file, circa 4,9 GB decompressi): mappe 180 × 360 di ogni regione, nominate per
  giorno d'emersione relativo a CR 1912. **Non decompresso.** `ARmaps(Luo2026).zip`: mappe usate da Luo, Jiang & Wang 2026.

## 4. Metodo ed equazioni (dal codice v4; numerazione del paper II dove esiste)

- Rilevazione (paper I): soglia adattiva, chiusura e apertura morfologica, crescita di regione (50 G MDI, 30 G HMI),
  rimozione delle regioni piccole, fusione e rimozione delle unipolari (sbilancio > 0,5).
- Rimozione ripetizioni (`RemoveRepeatAR`): la regione è derotata alla CR precedente e alla successiva con
  ω(λ) = (13,562 − 13,20) − 2,040 sin²λ − 1,487 sin⁴λ °/giorno su 27,27 giorni. È tolta se il rapporto di flusso con la
  precedente supera rt1 = 0,85 (ripetizione decaduta), o con la successiva supera rt2 = 1 (non ancora completamente
  emersa), in entrambi i casi con la condizione di polarità > −0,5. Il paper II (§2) usava T_fr = 0,7; v3 e v4 usano 0,85.
- Bilanciamento: ogni polarità è riscalata a (p + n)/2 (Yeates 2020), prima di Dᵢ e D_f.
- **Dᵢ** (paper II, eq. 3): (3/4π) Σ B sin λ Δφ Δ(sin λ), cioè (3/4π) ∬ B sin λ cos λ dλ dφ.
- **D_f** (eq. 8–9, metodo di Wang Z.-F. et al. 2021): A₀ Σ B erf(λ/(√2 λ_R)) Δφ Δ(sin λ), **A₀ = 0,21**.
- **Dᵢᴮ** (eq. 4): (3/4πR²) Φ̄ Δλ cos λ, con Φ̄ media dei due flussi non segnati e Δλ = lat(pos) − lat(neg).
- **D_fᴮ** (eq. 5–7): f_∞ Dᵢᴮ, f_∞ = (a/λ_R,eff) exp(−λ²/2λ_R,eff²), a = √(2/π)·8/9 (n = 7),
  λ_R,eff = √(λ_R² + (d/2)²), d separazione angolare delle polarità.
- **λ_R = 6,44°** in v4 (README; `Batch_processing_MG_param.py`, riga 56). Il paper II adottava 5° (ottimo MDI e
  complessivo; 7° per HMI). I D_f di v4 non coincidono quindi con quelli del paper.
- Tilt (funzione `Tilt`): atan2(−Δlat, Δlon cos λ), con Δ = positiva − negativa. Convenzione da allineare alla nostra
  (Joy positivo, segno di Hale).
- **Scala MDI–HMI.** README v4, «Note»: «the fluxes, Bmax, and dipole field of ARs from HMI synoptic magnetograms (i.e.,
  ARs after CR 2097 (included)) need to be multiplied by a factor of 1.36». Il codice non applica 1,36 (nessuna occorrenza).
  Ne segue che nei file v4 i valori HMI sono **sulla scala HMI** e vanno moltiplicati dall'utente per passare alla scala
  MDI. Nel paper II (§3.3) i dipoli HMI erano invece già × 1,36. Lettura del testo; non verificata sui numeri.

## 5. Risultati numerici

Nessun risultato nuovo nella documentazione v4. I risultati del paper II (cD_f, cDᵢ, λ_R, regioni con segno che cambia)
sono nella scheda del 9/12 e si riferiscono a λ_R = 5° e alla versione del database fino a CR 2278.

## 6. Limiti dichiarati

- README: cautela sui dipoli di `database_allARs.xlsx` (regioni registrate più volte).
- Paper II (p. 5–6, verificato oggi): il modulo delle ripetizioni «may still miss some repeat regions or erroneously remove
  newly emerged flux»; le sinottiche, senza lato nascosto e a bassa cadenza, possono far sì che «not all detected ARs being
  in their fully emerged phase»; mancano regioni brevi emerse sul lato nascosto.
- Rilevazione limitata a ±60° (paper I).

## 7. Per la seconda formula dell'eq. (8)

- **Isola Ṫ a T fissato?** No. È un catalogo: nessuna analisi in funzione della fase o del tasso.
- **Comparabilità con il test HMI:** grandezza molto vicina. Dᵢᴮ/Φ̄ è, a meno di costanti e del segno, la nostra
  d cos λ sin γ (lo spostamento in latitudine Δλ = d sin γ). Dᵢ/Φ è la stessa grandezza calcolata sui pixel. Stessa
  epoca di misura (passaggio al meridiano). Campione diverso: 1632 regioni HMI senza ripetizioni (CR 2097–2303) contro
  2485 regioni SHARP con Φ ≥ 10²¹ Mx; soglie, contorni e regole di ripetizione diversi. Scala temporale: una misura per
  CR, compatibile con la nostra finestra di 7 CR.
- **Uso possibile:**
  1. **Riscontro** della risposta: rifare R1/C2 con una ε «ARISE» per cella (Σ Dᵢ allineato / Σ Φ, emisfero × CR),
     con gli stessi predittori T e Ṫ HMI. Verifica se l'esito descrittivo (a = 0, δ = 0) dipende dalla nostra
     identificazione delle regioni e dal bipolo. Andrebbe pre-registrato.
  2. **Riscontro regione per regione** dopo aggancio per CR e posizione: concordanza fra la nostra e_i e la e_i ARISE.
  3. **Trasporto verso i poli:** D_f/Φ per cella come risposta di resa polare, separata da ε all'emersione.
  4. Il catalogo copre anche il ciclo 23 (MDI): fuori dal perimetro «solo HMI» del progetto; solo come estensione futura.

## 8. Che cosa non dicono o lasciano ambiguo

- La nota interna dei file non è aggiornata (2290 contro 2303).
- Il README non dice in quale versione λ_R sia passato da 5° a 6,44°, né perché.
- Non è chiaro se il fattore 1,36 vada applicato anche a Dᵢ_bmr e D_f_bmr (il README dice «dipole field», senza
  distinguere).
- Nessuna convenzione di segno documentata per Tilt nel README (solo nel codice).

## 9. Verifica di ciò che dicono i nostri documenti

- `docs/EQ8_BL_LITERATURE_AND_NEXT_TEST.md:9`: la verifica con «il momento assiale iniziale integrato direttamente sui
  pixel», D_i = 3/(4πR²) ∫ B_r sin λ dA, **CORRETTA** come formula ed è esattamente la colonna `Di` di ARISE (paper II,
  eq. 3). Integrazione proposta: «ARISE v4 fornisce già questa D_i per regione dalle sinottiche (CR 1909–2303), senza
  chiave HARP».
- `README.md:142–144` («ARISE moltiplica i flussi HMI per 1,36 … flussi e dipoli … sulla scala MDI»): **CORRETTA come
  metodo** (paper I e II). Precisazione per i file v4: secondo il README v4 il fattore va applicato dall'utente. Testo
  proposto in aggiunta: «nei file v4 (CR 1909–2303) i valori HMI non sono riscalati: il fattore 1,36 va applicato
  dall'utente (README v4, Note)».
- `docs/EQ8_LITERATURE_RATE_DEPENDENCE_20261214.md`: ARISE non è citato.
