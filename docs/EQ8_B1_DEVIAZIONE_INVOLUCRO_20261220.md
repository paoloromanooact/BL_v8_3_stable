# Eq. (8), B1 — deviazione registrata: involucro della griglia del rumore (20/12/2026)

Il protocollo `docs/PROTOCOL_EQ8_B1_MWO.md` (rev. 7, congelato con il commit `2354810`, ricevuta `a4da212`) non si
modifica. Questa nota registra una discrepanza fra il testo del protocollo e il codice congelato, trovata dopo la corsa.

## Discrepanza

- **Testo (rev. 3, § 3, «Involucro»).** Per ciascuna coordinata, l'involucro va dal quantile 2,5% del nodo più basso al
  97,5% del nodo più alto (`numpy.quantile`, metodi `lower` e `higher`).
- **Codice congelato (`scripts/eq8_b1_mwo.py`, righe 546–547).** Prende il minimo dei quantili 2,5% e il massimo dei
  quantili 97,5% su tutti i nodi: è il rettangolo che contiene tutti gli involucri ottenibili dai quantili dei nodi.
- **Chi l'ha trovata.** Codex, nel riconteggio automatico del riepilogo
  (`reviews/CATENA_20261220/RISPOSTA_CODEX_B1_RIEPILOGO.txt`, verdetto MODIFICO).
- **Perché è sfuggita.** La svista è passata in tutte le revisioni del protocollo e del codice, a Claude e a Codex.
- **Effetto sulla catena.** La catena (`reviews/CATENA_20261220/catena.log`) si è fermata alle 15:24 al controllo del
  riconteggio. Lo stop è arrivato prima della lettura automatica di `fit_access` e la catena resta ferma.

## Lettura primaria

Vale il testo pre-registrato. «Nodo più basso/più alto» di una coordinata è il nodo con il centro minimo o massimo in
quella coordinata. Questa interpretazione è esplicitata **dopo la corsa**.

- **Centri.** Mediane in float64 a precisione piena, calcolate dal codice congelato.
- **Parità.** In caso di parità vale l'indice di nodo minore.
- **Quantili.** Metodi `lower` e `higher`.
- **Nodi estremi.** Per ln sd il più basso è il nodo 1 e il più alto il 6; per AR(1) il più basso è il 6 e il più
  alto il 5. Nei nodi 0–2 i centri di ln sd differiscono di 0,001–0,013.

Il riepilogo depositato (`SUMMARY_B1_C2.json`, codice) resta intatto e si riporta accanto.

| Involucro | ln sd basso | ln sd alto | AR(1) basso | AR(1) alto |
|---|---|---|---|---|
| testo (primaria) | 1,96473 | 2,86566 | −0,04606 | 0,21919 |
| codice (depositato) | 1,87796 | 2,89829 | −0,04606 | 0,22356 |

## Differenze, sulle repliche di verifica C2 (conteggi su 200, testo contro codice)

- **inside:** −50 in totale, negli slot 2, 3, 7, 9, 12, 13, 16, 17, 19, 20, 22, 31, 32 e 50–57.
- **Esclusioni O2:** excl_0.1 −1, excl_0.2 −5, excl_0.3 −11, cioè 17 decisioni in tutto, negli slot 3, 9, 50, 51, 52,
  53 e 56.
- **published:** −2, nello slot 53 (18 contro 20).
- **Slot che entrano nei criteri O2** (1, 5–8, 23–32): cambia solo `inside`, negli slot 7, 31 e 32. Le frequenze di
  esclusione usate da O2 sono identiche.
- **O1:** non dipende dall'involucro.

Riconteggio indipendente di Codex (`reviews/CATENA_20261220/RICONTEGGIO_CODEX_B1_RIEPILOGO.json`, codice
`riconteggio_b1.py`) e verifica di Claude (`scripts/eq8_b1_envelope_text.py`): i conteggi coincidono.

## Robustezza a qualunque lettura del testo

Le soglie e l'assegnazione ai nodi non dipendono dall'involucro. L'involucro del codice è il rettangolo che contiene
ogni involucro ottenibile scegliendo per coordinata i quantili di un nodo. In `decide()` la variabile `inside` entra solo in
AND, in `excl_m` e in `published`. Quindi un involucro più stretto può solo abbassare le frequenze di esclusione sotto
M1 (O2) e di pubblicazione di τ (O3). O1 resta invariato.

- **O2.** Con il codice l'esclusione a δ = 0 è al massimo 0,72 (30%, centrale), sotto lo 0,80 richiesto.
- **O3.** Con il codice la pubblicazione è al massimo 0,175 (limite inferiore di Wilson al massimo 0,1286), sotto
  lo 0,80 richiesto.
- **Conclusione.** `fit_access = false` per ogni lettura del testo che scelga i quantili dei nodi, a soglie e assegnazioni fisse. L'argomento è stato verificato da Codex
  (`reviews/REVISIONE_MUTUA_EQ8_20261220/RISPOSTA_DEVIAZIONE_R1.txt`).

## Esito di B1 (C2 governa; identico con le due regole)

| Criterio | Esito |
|---|---|
| O1 | Non superato. Nulli centrali e angoli entro il 10%. Potenza a δ = 20%: 45,5% (Wilson inferiore 38,7%) contro l'80% richiesto |
| O2 | Nessun margine dichiarabile. Al 30% l'esclusione sotto M1 è 72% al centro, 63,5% con blocchi e 69,5% con errore su T |
| O3 | Nessuno dei 16 scenari superato, inclusi gli slot 15–20. Pubblicabilità di τ al massimo 17,5% |
| Specificità della forma 2 | Superata in simulazione: 5 positivi su 200 sotto M4 di sola crescita, Wilson superiore 5,72% |
| `fit_access` | false: il fit osservativo (P4) non si esegue |

**Lettura.** Con il catalogo dei tilt di Mount Wilson 1976–2012 e questo disegno, la forma dell'eq. (8) e τ restano
**indeterminati** per potenza insufficiente. Non è una prova di assenza dell'effetto. La specificità della forma 2 è
una proprietà del disegno simulato, non un'affermazione sui dati.

## Prodotti e impronte (SHA-256)

| File | SHA-256 | Dove |
|---|---|---|
| `results/EQ8_B1_MWO/REPLICATES_B1.jsonl` (24 319 repliche, 39 MB) | `bd6a799847e9908dc3f6333504b9dc865fc0ca09bbbe9fa0e97f4f7bb8dc52aa` | solo locale (escluso da Git, `.gitignore`) |
| `results/EQ8_B1_MWO/SUMMARY_B1_C2.json` (codice) | `233f6c7d73a2f38f5d665609a75802a399d46fa7590a30959ff59b7cf132d5eb` | Git; anche in `reviews/CATENA_20261220/summaries.sha256` |
| `results/EQ8_B1_MWO/SUMMARY_B1_R1.json` | `5fee9016974255ee0613f3ae7ceaa61ccb097ffb92b8776c447d5ea9ff9c50cf` | Git; idem |
| `results/EQ8_B1_MWO/SUMMARY_B1_C2_ENVELOPE_TEXT.json` (testo, primaria) | `ce570da63e03c06c268faf3ed41f3ada03ffb9c04fc61d45585686bc878906a0` | Git |
| `results/EQ8_B1_MWO/GENERATOR_B1.npz` | `a18c12c11319e15968adf62c267516619f5df0a325d24cb3f8620ab7293b4d7f` | Git |
| `results/EQ8_B1_MWO/FREEZE_B1.json` (ricevuta) | `88fd981f64c853c00740dc0e281b082409a72cd7a9ea6d20ec3febf22af737d7` | Git (`a4da212`) |
| `scripts/eq8_b1_mwo.py` (congelato) | `0369cc28e080ccf2e1821307e2bcbc659c82e86a96c142d862a86763f17bda63` | Git, uguale alla ricevuta |
| `docs/PROTOCOL_EQ8_B1_MWO.md` (congelato) | `65790a5a1e6c909aaf7008a4001a2821ba52208213c1fd9b73cb245f10b29318` | Git, uguale alla ricevuta |

**`GENERATOR_B1.npz`** contiene dati osservati, non solo sintetici. Sono la risposta osservata e i residui
osservati usati per generare le repliche: `y_obs`, `u_i` ed `eps`, 5780 voci ciascuno.

## Riproduzione

```bash
.venv/bin/python -B scripts/eq8_b1_envelope_text.py
```

Lo script:

1. controlla che `scripts/eq8_b1_mwo.py` coincida con la ricevuta;
2. esegue il `summarize()` congelato cambiando solo le due righe dell'involucro;
3. scrive `SUMMARY_B1_C2_ENVELOPE_TEXT.json`;
4. stampa le differenze slot per slot.

Serve `REPLICATES_B1.jsonl` locale con l'impronta indicata sopra. Log della corsa:
`reviews/REVISIONE_MUTUA_EQ8_20261220/EQ8_B1_ENVELOPE_TEXT_RUN.log`.
