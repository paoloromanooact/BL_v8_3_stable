# Equazione (8), passo H2 — sorgente BL cumulata contro variazione successiva del momento polare (§ 10.6, § 8.4 della nota)

**Congelato il 16/12/2026** (ricevuta `results/EQ8_HMI/H2_CUMULATIVE_SOURCE/FREEZE_H2.json`) con il via permanente di
Gianluca (15/12: «sì, via permanente dopo l'ACCETTO di Codex»); revisioni di Codex: MODIFICO, MODIFICO, MODIFICO, ACCETTO al
quarto giro (`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H2_R1..R4.txt`). Testo identico alla bozza rev. 3
(`docs/PROTOCOL_EQ8_H2_CUMULATIVE_SOURCE_DRAFT.md`), con l'avvertenza sull'avvolgimento nella lettura (quarto giro).

**BOZZA rev. 3** (Claude, sessione autonoma del 16/12/2026; rev. 2 recepisce il MODIFICO del primo giro di Codex,
`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H2_R1.txt`, con una controproposta al punto 2, accolta da Codex al
secondo giro; rev. 3 i tre punti del secondo giro, `RISPOSTA_CODEX_H2_R2.txt`), da rivedere con Codex prima del congelamento (via permanente di
Gianluca dopo l'ACCETTO di Codex). Passo H2 del programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md` (§ 9, riga H2): «sorgente
cumulata firmata contro variazione del momento polare nei due emisferi, sul tratto del ciclo 24 coperto da HMI dal 2010;
origine, ritardo e lacune fissati prima; esito descrittivo per § 10.6». Nota `docs/sharp_bl_diagnostics.pdf`: § 10.6
(«compare the cumulative source with the subsequent change in the polar caps»), § 8.4 (serie del campo radiale delle calotte
polari), eq. (9)–(10) per N e S. La previsione 5 (resa condizionata a T, |χ|) resta al test 5 (C esteso, 17/12).

## 0. Stato e cecità

**Post hoc, descrittivo.** Il momento polare HMI (fascia 60–75°) è già stato visto nella corsa C (test 5) e la sorgente
firmata per regione in SOURCES (somme per ciclo ed emisfero lette il 16/12 nel preparare questa bozza; nessuna serie
cumulata né alcun rapporto R/S calcolato). B1 aveva coperto solo il Nord 2025–26. Nessun verdetto: si riportano stime con
intervalli e la frase «l'intervallo contiene / non contiene lo zero». Nessuna affermazione causale.

## 1. Dati (impronte verificate prima della corsa)

- **Sorgente per regione:** `results/EQ8_HMI/SOURCES/SOURCE_AND_JOY_BY_HARP.csv`, colonna `source_flux_mx_cm`
  (= Φᵢ dᵢ cos λᵢ sin αᵢ,Joy · Hᵢ, eq. 9; positiva per una regione con tilt di Joy e polarità di Hale normali), una riga per
  HARP (2485, tutte `valid_bl` = 1), colonne `cycle` (24/25), `cr`, `hemisphere`, `phi_mx`. Impronta uguale a quella
  fissata nella ricevuta di C (`results/EQ8_HMI/C_TEST5/FREEZE_C_TEST5.json`), altrimenti la corsa si ferma.
- **Momento polare:** `results/EQ8_HMI/C_TEST5/POLAR_MOMENT_BY_CR.csv` (D_h per CR, fascia 60–75°, convenzione di segno
  del dipolo comune ai due emisferi), prodotto della corsa C: la sua impronta deve essere quella di
  `RUN_RECEIPT_C_TEST5.json`, e la ricevuta di corsa deve essere legata a `FREEZE_C_TEST5.json` (campo
  `freeze_receipt_sha256`). D̄_h = `dbar(moments, 5)` di `scripts/eq8_c_test5.py` (media centrata su 7 CR con almeno 5 mappe
  valide; impronta dello script uguale a quella fissata in C): completa sulle CR 2099–2313 in N e S.
- Nessun altro dato. Nessuna SSN.

## 2. Costruzione

Segno per ciclo s_c = +1 (ciclo 24), −1 (ciclo 25), come in C (D̄ cresce durante l'inversione del ciclo 24 in entrambi gli
emisferi). Per ciclo c ed emisfero h:
- s_h(j) = Σ `source_flux_mx_cm` delle regioni del ciclo c in h con `cr` = j (0 se nessuna); φ_h(j) = Σ Φᵢ delle stesse.
- δ_h(j) = D̄_h(j) − D̄_h(j − 1); coppia di calendario (s_h(j), ρ_h(j)) con ρ_h(j) = s_c δ_h(j + Δ).
- k0 = prima CR con una regione del ciclo c in h (attese: ciclo 24, 2096 in N e S; ciclo 25, 2229 N, 2219 S);
  k_end = ultima CR con una regione del ciclo c in h (ciclo 24: 2226 N, 2230 S), limitata a 2313 − Δ (ciclo 25 in corso).
- Cumulate, k0 ≤ k ≤ k_end: S_h(k) = Σ_{j=k0..k} s_h(j); F_h(k) = Σ φ_h(j);
  R_h(k; Δ) = Σ_{j=k0..k} ρ_h(j) = s_c [D̄_h(k + Δ) − D̄_h(k0 − 1 + Δ)] (identità verificata dalla corsa).
- Ritardo Δ = **13 CR primario**, 26 controllo, 7 descrittivo. Δ trasla incrementi di **una CR** di D̄: la cumulata
  R_h(k_end) è la differenza fra due estremi, D̄(k_end + Δ) e D̄(k0 − 1 + Δ), distanti k_end − k0 + 1 CR (≈ 131–135 CR nel
  ciclo 24). L'effetto annuale di B₀ dipende quindi dalla fase annuale dei due estremi, non solo da Δ; Δ = 7 resta
  descrittivo per continuità con C.

## 3. Statistiche (tutte descrittive)

Per ogni (c, h, Δ), accanto ai rapporti si riportano sempre **ΔD̄ firmato = R_h(k_end) (G), S_h(k_end) (Mx cm) e
F_h(k_end) (Mx)**, per rendere visibili cancellazione nella sorgente, sovrapposizione e dipendenza dagli estremi.
- **Resa cumulata finale** Y_h = R_h(k_end)/S_h(k_end), in G per 10³³ Mx cm. Con una sorgente netta negativa il rapporto
  resta firmato (segnalato da S); con denominatore nullo non è definito.
- **Riferimento non firmato:** Y^Φ_h = R_h(k_end)/F_h(k_end), in G per 10²⁴ Mx.
- **Pendenza per l'origine** b_h di R_h(k) su S_h(k), k = k0..k_end, e R² centrato (1 − SS_res/SS_tot, può essere
  negativo; le cumulate sono fortemente autocorrelate e R² è solo descrittivo).
- **Totale N + S:** Y_tot = (R_N + R_S)/(S_N + S_S) e **differenze N − S** di Y, Y^Φ e b, etichettate «sui rispettivi
  tratti» (k0 e k_end diversi fra N e S); accanto, la variante «stesse CR» (§ 5) con entrambi gli emisferi su
  [max k0, min k_end].

## 4. Intervalli e stabilità (descrittivi, non calibrati)

**Controproposta di Claude al punto 2 di Codex.** I blocchi mobili troncati di C sottorappresentano le CR agli estremi
del calendario (≈ 4–5 % delle repliche contro ≈ 75 % per una CR interna, verifica di Codex), e per la resa cumulata gli
estremi contano. Invece di ridurre l'intervallo a diagnostica, si usa il **bootstrap a blocchi circolari** (Politis e
Romano 1992): inizi uniformi su tutto il calendario, blocchi di L CR avvolti sul calendario, concatenati e troncati a |J|;
ogni CR ha la stessa probabilità di essere estratta (verificato nel selftest). **Limite:** l'avvolgimento accosta in
uno stesso blocco fasi lontane del ciclo (fine e inizio del calendario); si dichiara accanto ai percentili. Si applica **solo alle statistiche
invarianti per ordine** (Y, Y^Φ, Y_tot, N − S di Y e Y^Φ): la pendenza b dipende dalla traiettoria, che il riordino dei
blocchi altera, quindi per b **nessun intervallo bootstrap**.
- Calendario del gruppo: J = [min_h k0, max_h k_end] del ciclo c. **L = 26 CR** (sensibilità 13 e 39 al solo Δ = 13), 2000
  ricampionamenti, percentili 2,5 e 97,5. N e S condividono le posizioni estratte; una posizione entra nell'emisfero h solo
  se k0_h ≤ j ≤ k_end_h. Le repliche con somma di sorgente ricampionata ≤ 0 si tengono (rapporto firmato) e si contano
  per emisfero; si registrano seme e repliche valide per ogni variante e, per **ciascun rapporto**, il numero di repliche
  con valore finito (quelle che entrano nei percentili). Calendari più corti di 2L: nessun ricampionamento (le omissioni
  restano, se |J| > L).
- **Stabilità a omissione di blocchi contigui** (proposta di Codex), ordine mantenuto: per ogni inizio a di una finestra
  di L CR contigue nel calendario J, si tolgono le coppie di quelle CR (in N e S) e si ricalcolano tutte le statistiche
  (b e R² compresi) sulle restanti nell'ordine originale; si riporta l'escursione [min; max].
- L'intervallo bootstrap è **descrittivo e non calibrato** (nessuna prova di copertura): la lettura dice se contiene lo
  zero come descrizione, non come test.
- Semi: default_rng(37_700_000 + 10 000·(c − 24) + 100·Δ + L), intervallo **37_700_000–37_719_999** registrato in
  `docs/SEED_REGISTRY.md` al congelamento (verificato libero il 16/12).

## 5. Sensibilità (una scelta alla volta; stesse statistiche, intervalli e omissioni dove definiti)

1. Sorgente senza cos λ: `signed_tilt_source_mx_cm` (Φ d sin α_Joy H).
2. D̄ con 7/7 mappe valide: lacune a 2201–2207 in N e S. R(k) si calcola solo dove D̄(k + Δ) e D̄(k0 − 1 + Δ) sono definiti;
   b e R² sui punti definiti anche se manca l'estremo finale (n.d. se la cumulata della sorgente è identicamente nulla);
   Y e Y^Φ solo se l'estremo finale è definito; S e F riportati accanto; **nessun intervallo** (gli incrementi non sono
   definiti nella lacuna).
3. Fine del ciclo 24 per sovrapposizione: k_end′ = min(k_end, k*), con k* la prima CR in cui la somma centrata su 7 CR di
   Φ delle regioni del ciclo 25 supera quella del ciclo 24 nello stesso emisfero (attese: S 2216; N 2228 > 2226, nessun
   effetto). Il taglio limita la finestra della sorgente; la risposta ritardata (fino a k_end′ + Δ) può ancora includere
   il ciclo 25.
4. Campione comune di C (`COMMON_SAMPLE.csv`, `common_integral` e ruolo primary/both: 2304 HARP), che sposta k0 da 2096
   a 2106; accanto, per isolare l'effetto della selezione, il **catalogo intero sulla stessa finestra** (inizio alla k0
   del campione comune).
5. **Stesse CR** in N e S: entrambi gli emisferi su [max k0, min k_end] (per N − S e N + S senza differenze di tratto).
Il ciclo 25 (in corso) si riporta sempre come descrizione parziale, accanto al ciclo 24 (collegamento con B1, Nord
debole).

## 6. Lettura (fissata prima del calcolo)

- Per il ciclo 24 (tratto coperto da HMI), Δ = 13, ogni emisfero: «post hoc, descrittivo: Y_h = x G per 10³³ Mx cm
  (ΔD̄ firmato, S, F); intervallo bootstrap circolare non calibrato [a; b] (contiene / non contiene lo zero); omissione di
  26 CR contigue [min; max]», e lo stesso per N − S sui rispettivi tratti e, affiancato, sulle stesse CR. Accanto Δ = 26 e Δ = 7, b e
  R² e le sensibilità, senza verdetto. Il ciclo 25 come descrizione parziale.
- Nessuna stima di τ, nessuna affermazione sulla dipendenza da T o χ (H2 non ha una variabile di controllo).
- Limiti dichiarati: trasporto (la variazione della fascia 60–75° dipende da flusso meridiano, diffusione e cancellazione,
  non solo dalla sorgente); regioni del ciclo 24 emerse prima di maggio 2010 non incluse; sovrapposizione col ciclo 25 (Sud
  dal 2219, contributi di segno opposto); momento di fascia ≠ dipolo assiale; un solo ciclo completo e due emisferi
  (nessuna inferenza su tendenze dell'efficienza); dati già visti (§ 0).

## 7. Codice, prodotti, ordine

- Script `scripts/eq8_h2_cumulative_source.py`: `selftest` (sintetico: resa nota recuperata da Y e b, identità
  telescopica, blocchi circolari di lunghezza |J| con probabilità uniforme anche agli estremi, omissione di blocchi,
  stesse CR e inizio posticipato, segno s_c, k0/k_end, regola di sovrapposizione, calendario vuoto rifiutato, D̄ con
  lacune, rapporto firmato con sorgente negativa, calendario corto senza ricampionamento, lettura con valori mancanti),
  `freeze --approval` (ricevuta pubblicata in modo atomico ed esclusivo), `run` (una corsa: rifiuta una corsa conclusa e
  distingue un tentativo interrotto, `RUN_STARTED` senza ricevuta di corsa; ricevuta di corsa pubblicata in modo atomico),
  `dryrun --out` (cartella nuova ed esclusiva fuori da `results/`; D sintetico: passeggiata casuale più resa nota; il file
  del momento osservato è letto solo come byte per l'impronta; tabella e cumulate marcate `synthetic_dry_run`).
- Ricevuta di congelamento: impronte di protocollo, script, `scripts/eq8_c_test5.py`, catalogo, campione comune, momento
  polare, ricevute di C; tutte calcolate prima di aprire il file della ricevuta. Prodotti in
  `results/EQ8_HMI/H2_CUMULATIVE_SOURCE/`: `H2_SUMMARY.json`, `H2_TABLE.csv` (una riga per variante × ciclo × emisfero × Δ),
  `H2_CUMULATIVE_SERIES.csv` (S, F, R per k nel primario), ricevuta di corsa. Costo: secondi.
- Ordine: revisione di Codex (protocollo e codice) fino ad ACCETTO → congelamento → corsa → riconteggio di Codex → sezione
  nel programma e riga D riviste da Codex.
