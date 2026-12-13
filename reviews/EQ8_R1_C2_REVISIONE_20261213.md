# Revisione della bozza R1/C2, rev. 1 → rev. 2 (13 dicembre 2026)

Codex non era disponibile (login assente; l'utente ha chiesto un'autorevisione). La rev. 1 di
`docs/PROTOCOL_EQ8_HMI_R1_C2_DRAFT.md` (commit 8a8981b) è stata rivista due volte:
- da Claude;
- da un revisore indipendente (agente nuovo, senza il contesto di chi ha scritto la bozza, in sola lettura e
  senza leggere colonne di risposta).

Claude ha verificato sui file le affermazioni numeriche principali:
- con il proxy mascherato a w = 7 ci sono 2243 regioni, 353 celle (292 con almeno tre HARP) e 197 CR, contro
  2428/373/312 con l'integrale;
- C1 usava il proxy integrale (`EQ8_HMI_MASK_RESULTS.md`, riga 9);
- il seme 37_250_000 è in uso in `scripts/polar_multi_origin.py`, righe 173 e 209.

Tutti i rilievi sono accolti nella rev. 2, salvo dove indicato.

## Rilievi di Claude

1. τ_a = √(b/a) non era in giorni, perché i predittori erano riscalati con l'IQR. → Scale fisse (T/10 G,
   tasso/0,05 G/d).
2. τ_w (finestra) non è il τ della nota. → τ profilato in M2 = 1 + a(T² + τ²Ṫ²); finestra solo come sensitività.
3. Lo studio di potenza non aveva errore di misura su T. → T* latente + η a due livelli.
4. La selezione di w, ℓ e m non era nella calibrazione. → Le repliche rieseguono l'intera procedura.
5. δ cambiava significato con w. → δ a w = 7 fisso.

## Rilievi del revisore indipendente

| # | Gravità | Rilievo | Esito nella rev. 2 |
|---|---|---|---|
| 1 | bloccante | La centratura sul Q1 rompe la forma di D; τ senza unità | accolto: scale fisse, τ in giorni |
| 2 | bloccante | τ_w ≠ τ; il criterio di accordo τ_a–τ_w non ha base | accolto: τ profilato con w = 7; criterio tolto |
| 3 | bloccante | Campioni e origini dei blocchi cambiano con w | accolto: campione comune, origine CR 2100 |
| 4 | bloccante | Nessun errore nelle variabili | accolto: T* + η, varianza da mascherato/integrale e SPLIT |
| 5 | bloccante | Logica dei margini non calibrata | accolto: inversione del test sotto δ = m, regola di dichiarabilità |
| 6 | bloccante | Conteggi e attribuzioni sbagliati (integrale vs mascherato) | accolto e verificato |
| 7 | bloccante | Collisione di semi con polar_multi_origin | accolto: nuova zona 37_300_000–37_399_999, verificata libera |
| 8 | importante | Segno opposto impossibile con b ≥ 0 | accolto: contrasto lineare non vincolato |
| 9 | importante | τ imposto oltre a δ e a; «emerso»; w = 21 al bordo | accolto: τ derivato, dicitura corretta, w = 21 tolto |
| 10 | importante | Mancano nulli M4, M5, Joy diversa, anti-Hale dipendente da Φ | accolto; «forma (2) sostenuta» distinta da «dinamica rilevata» |
| 11 | importante | Collinearità T²–Ṫ² (0,37–0,47) | accolto: da riportare per ogni w prima del congelamento |
| 12 | importante | Latitudine come mediatore; manca l'età | accolto: effetto diretto primario, totale come variante, età come covariata |
| 13 | importante | Pesi per flusso: n di Kish ≈ 776; C2 senza peso dichiarato | accolto: varianti di peso; C2 a peso uguale |
| 14 | importante | Inferenza sottospecificata; lag HAC; trasferibilità | accolto: statistiche adimensionali, lag max(12, w−1), controllo di adeguatezza |
| 15 | importante | Post-selezione, pareggi, argmin con b = 0 | accolto: tolleranza 10⁻⁸ fissata prima |
| 16 | importante | Potenza da congelare prima; troppe combinazioni | accolto: due tappe, disegno ridotto, generatore anche per C2 |
| 17 | importante | Test 3 senza regola; test 4 e previsione 1 non dichiarati | accolto: regola per il test 3; gli altri dichiarati fuori |
| 18 | importante | Storia di M3 e M5 e lacune | modificato: κ ≤ 8, nucleo troncato a 3κ, M5 sul proprio campione |
| 19 | importante | Zero di T; cicli sovrapposti al minimo | accolto: sensitività T − T_min e ±6 CR al minimo |
| 20 | minore | Convenzione del tilt | accolto: γ = sign(λ)·asin(sin α) di P2 |
| 21 | minore | m usato per due cose | accolto: κ per M5 |
| 22 | minore | Definizione di T_sharp; zeri/NaN in P0; n = 164 | accolto |
| 23 | minore | Formula del BIC; quartili | accolto |
| 24 | minore | Fascia di esclusione con w grandi | accolto: max(3, (w−1)/2) |
| 25 | minore | Primaria non dichiarata | accolto: R1 primaria, C2 replica |

## Restano aperti

- **Valori di letteratura** del generatore (J_c, σ_γ(Φ), frazione anti-Hale), da citare con le fonti.
- **Varianza di η.** Le due stime disponibili condividono le regioni, quindi la stima è un'ipotesi.
- **Controlli preliminari sui soli predittori**, da fare prima della tappa A: campione comune, leva con i pesi,
  collinearità, inventario T_REC.
