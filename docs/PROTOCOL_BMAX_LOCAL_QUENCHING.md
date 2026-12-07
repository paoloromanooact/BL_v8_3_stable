# Quenching locale: la pendenza di Joy diminuisce con il campo massimo della regione? (HMI)

Stato: **definitivo**, 7 dicembre 2026 (Claude; revisione mutua con Codex in tre giri, via tecnico al testo in
`reviews/REVISIONE_MUTUA_20261207/RISPOSTA_CODEX_7_CAMPO_LOCALE_TERZO.txt`; ultime due correzioni di Codex — catalogo P1 e SILSO
nella ricevuta, convergenza nel confronto con le 20 partenze — applicate da Claude con autorevisione). Accordo di partenza:
`reviews/BMAX_PREDICTION_CODEX_20261207/ESITO_REVISIONE_MUTUA.md` (A1–A5). Nessun tilt letto per questa bozza. **Non
cieca:** noti BQ-HMI (attività non rilevata), BQ-D (flusso, β_l = 9,48 ± 3,34), R1/R2, Joy 24–25 e la letteratura (Jha et
al. 2020: pendenza di Joy in calo di circa 15° sopra circa 2 kG, f = 1/(1 + (B/2,9 kG)^5,8)).

## 1. Domanda e grandezza

A flusso, latitudine, ciclo, emisfero e attività comparabili, la pendenza di Joy cala nelle regioni con campo locale più
intenso? Grandezza principale: il coefficiente lineare c del termine s·(B − 2 kG) aggiunto a D3, in gradi per unità di
sin λ per kG (negativo = quenching), riportato anche come cambio di tilt a 16° fra B = 2 e 3,5 kG.

## 2. Campo locale

**Proxy radiale ispirata a Jha** (accettata da Codex il 7/12 con questa descrizione): B = 1,4 × massimo, sulla maschera P1
(bitmap ≥ 33, |Br| ≤ 10 kG), del valore assoluto di Br **lisciato con segno** (pixel non finiti posti a 0, gaussiana di 3 pixel di FWHM, poi valore
assoluto); `reviews/BMAX_JHA_SCALE_20261207/CAMPO_JHA.csv`.
Jha et al. applicano lisciatura e fattore 1,4 a magnetogrammi **lungo la linea di vista** a disco intero; qui si lavora su Br
rimappato di SHARP CEA, quindi **2 kG sulle due scale non sono automaticamente equivalenti** e il confronto con la loro soglia
è solo indicativo. Campione S di BQ (Φ ≥ 10²¹ Mx), senza le regioni deboli. Il test lineare (§4) verifica un calo medio della
pendenza con il campo; la flessione sopra una soglia resta poco sensibile nelle simulazioni.

## 3. Campione

Regola di supporto di Codex (A1) sul campo di §2, nodo 2 kG: per ciclo × emisfero, le regioni con B nelle fasce
[1,5; 2) e [2; 2,5) kG; intersezione degli intervalli 5–95 % di log10 P1 delle due fasce; tutte le regioni della cella con
log10 P1 nell'intersezione. Le celle con meno di 5 regioni in una delle due fasce sono escluse. **1.603 regioni (815 sotto e 788 sopra il nodo).**

## 4. Modelli e test (L1, covarianza BQ: AR(1) bivariato per CR, famiglie, σ_i dipendente dal flusso)

- base0 = D3 (pendenze ciclo × emisfero, attività × s, log-flusso × s);
- base = base0 + s (B − 2 kG); alt = base + s max(B − 2 kG, 0).
- **Test principale R3:** LR(base contro base0) > 3,84 e c < 0 (calo lineare, unilaterale).
- **Test secondario R4:** LR(alt contro base0) > 5,99 e cambio della pendenza a 3,5 kG < 0 (forma libera, 2 gradi).
- R1 (flessione oltre il nodo sopra il termine lineare) solo descrittivo: non ha potenza (calibrazione v1).

## 5. Calibrazione sul disegno reale (fatta, `scripts/bmax_a4_calibration.py --v2`, 500 repliche per scenario)

| Scenario | R3 | R4 |
|---|---|---|
| Nullo | 3,8 % | 4,0 % |
| Dispersione che cala con B (−30 % fra 1,4 e 3,4 kG), media senza effetto | 1,8 % | 2,2 % |
| Effetto lineare positivo (+3 per kG) | 0,0 % | 2,6 % |
| Quenching di Jha intero | **61,8 %** | 55,0 % |
| Metà del quenching di Jha | 20,8 % | 16,0 % |
| Flessione −7 per kG oltre il nodo | 27,6 % | 24,4 % |

Lettura fissata ora: un esito R3 positivo si riporta con i falsi positivi misurati (fino al 3,8 % sotto il nullo, contro il
2,5 % nominale); un esito negativo non esclude effetti più piccoli di quello di Jha (potenza 21 % a metà effetto).
Incertezza Monte Carlo sulle proporzioni: circa ±2 punti.

## 6. Sensibilità (descrittive, fissate ora)

Cinque sensibilità oltre al principale: Nodo 2,5 kG; massimo radiale grezzo (scansione di Codex) a 2,5 kG; 99,9° percentile al nodo equivalente (1,995 kG);
|LON| (in unità di 10°) e log10 del numero di pixel ammissibili aggiunti insieme, entrambi moltiplicati per s; senza la regola di supporto (tutto il campione S, che mantiene Φ ≥ 10²¹ Mx).

## 7. Convergenza, partenze e sensibilità (Codex, 7/12)

- **Partenze:** il fit principale usa esattamente le partenze della calibrazione (parametri del fit L1 D3 osservato di BQ-D,
  ristretti ai limiti; base0 e base da quel punto, alt anche dall'ottimo di base): così i tassi calibrati valgono per la
  stessa procedura. La ricerca a 20 partenze si riporta solo come diagnostico: il verdetto principale resta quello della partenza calibrata;
  se il diagnostico darebbe un verdetto diverso, il cambio si riporta esplicitamente accanto al verdetto principale.
- **Mancata convergenza:** nella calibrazione 6 repliche su 3.000 hanno almeno un fit con L-BFGS-B non riuscito e sono
  state contate come valide; il fit osservato segue la stessa regola: il verdetto si calcola comunque e si riporta con il
  flag `converged = False` accanto, insieme al diagnostico a 20 partenze. Nessun nuovo fit, nessuna sostituzione.
- **Sensibilità (§6):** tutte descrittive, riportate senza verdetto e senza scegliere quella preferita. Se il fit principale o il diagnostico
  a 20 partenze non è valido, il confronto dei verdetti non si fa e si riporta che non è valido; lo stesso se uno dei due non
  è arrivato a convergenza (`converged = False`). La regola del verdetto principale resta quella calibrata.

## 8. Congelamento e fit

Script con cancelli: `scripts/bmax_local_fit.py` (ricevuta con impronte del testo, del codice (tutti i moduli del repository caricati, dipendenze operative comprese), degli ingressi effettivi —
file della partenza, tabelle del campo, riepilogo della calibrazione, catalogo P1, file SILSO —, vettore iniziale D3 dopo il taglio ai limiti,
impronta delle covariate e del campo del disegno principale (matrici base0/base/alt, CR, emisfero, cella, famiglie), chiavi del campione, commit completo, albero pulito); revisione mutua con
Codex (tre giri, 7/12); via di Gianluca; un solo fit, in `reviews/BMAX_LOCAL_FIT_20261207`.
