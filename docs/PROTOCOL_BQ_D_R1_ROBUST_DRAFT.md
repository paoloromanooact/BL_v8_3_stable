# BQ-D R1 — dipendenza della pendenza di Joy dal flusso con errori robusti (BOZZA, non congelata)

2 dicembre 2026, Claude, su richiesta dell'utente («procedi con la bozza R1»). Si congela con una ricevuta locale prima
di leggere qualunque tilt osservato.

**Non cieca, dichiarato:** scritta dopo BQ-D fase 1 (D3 +9,48 ± 3,34, L1), A1 (+5,56, IC 95 % [+0,64; +10,49]), A2a,
A2b, A4 (contrasti alla Will non distinguibili da zero; fit sul record di controllo inconclusivo) e dopo il §5 completo
(G_floor: 4 eventi su 20, oltre la soglia di 3: il confronto L1 non si legge come rilevazione).

## Perché

Il §5 mostra che il confronto L1 gaussiano può favorire D3 quando il flusso cambia solo la **dispersione** dei tilt
(G_floor). Lì la stima del coefficiente resta corretta in media, ma la sua incertezza e il confronto di verosimiglianza
dipendono dal modello di varianza. R1 stima lo stesso coefficiente con **minimi quadrati ordinari ed errori robusti
raggruppati** (sandwich), che restano validi se la varianza dipende dal flusso e se i residui sono correlati dentro un
gruppo. La calibrazione sintetica, fatta **prima** del congelamento, dice se il test controlla i falsi positivi anche
sotto G_floor.

## Modello e stima

- **Campione:** quello di BQ-D (`bq_design.design_frame()`, 2485 HARP, record primari), stessa risposta γ di BQ.
- **Media (D3 di BQ-D):** γ_i = Σ_c k_c·1[cella_i = c]·s_i + β_a·a_i·s_i + β_ℓ·ℓ_i·s_i, con s = sin|λ|, a = attività − 1,
  ℓ = log₁₀(Φ_P1/10²¹ Mx) − mediana esatta, celle = ciclo × emisfero (le colonne di `bq_d_l1.design_for(d0, "D3")`).
- **Stima:** minimi quadrati ordinari.
- **Errore principale:** sandwich CR1 raggruppato per **emisfero × blocco di 10 rotazioni consecutive** (blocchi
  ⌊t/10⌋ sul calendario BQ); le famiglie di ricorrenza durano poche rotazioni e cadono quasi sempre in un solo blocco;
  il blocco assorbe anche la correlazione temporale breve dei residui di cella. Riferimento: t di Student con G − 1 gradi
  di libertà (G = numero di gruppi).
- **Test principale:** β_ℓ = 0, bilaterale al 5 %.

## Calibrazione sintetica (prima del congelamento, nessun dato osservato)

- **Generatori:** i cinque del §5 (`bq_d_l1.GENERATORS`: G_none, G_a, G_l, G_l_small, G_floor), stessa funzione di
  `bq_d_l1.simulate` (latenti AR(1) di cella, effetti di famiglia, dispersione dipendente dal flusso, pavimento in
  G_floor); solo i semi cambiano: `default_rng(36_474_000 + 200·indice del generatore + replica)`, repliche 0–199.
- **Soglia:** sotto G_none, G_a e G_floor, rifiuti di β_ℓ = 0 **≤ 16 su 200** (5 % nominale più circa due deviazioni
  standard binomiali). Si riportano i tassi con l'intervallo di Clopper–Pearson al 95 %, e la potenza sotto G_l
  (β_ℓ = −5) e G_l_small (β_ℓ = −2,5).
- **Se un nullo supera la soglia:** il test principale è «non calibrato» e il dato osservato non si legge come
  rilevazione; le sensibilità restano descrittive.

## Lettura del dato osservato (fissata ora)

- Calibrazione superata e |t| > t_{0,975; G−1}: «dipendenza dal flusso rilevata con errori robusti», con il segno
  (positivo = direzione opposta al quenching locale; negativo = direzione del quenching locale).
- Calibrazione superata e |t| ≤ soglia: «dipendenza dal flusso non rilevata con errori robusti» (non «assente»).
- Calibrazione non superata: «test non calibrato, nessuna lettura».
- Si riportano sempre β̂_ℓ, errore robusto, t, p, G, e β̂_a.

## Sensibilità (descrittive, stessa lettura testuale ma senza verdetto)

1. Blocchi di 5 e di 20 rotazioni.
2. Raggruppamento a due vie: famiglia e blocco di 10 rotazioni × emisfero (Cameron, Gelbach e Miller).
3. Sottocampione senza HARP con più numeri NOAA (come A2b).
4. ℓ da USFLUX invece del flusso P1 (come A2a).
5. D2 (senza termine di attività).
Ciascuna sensibilità ha la propria calibrazione sintetica con gli stessi generatori e semi; i tassi si riportano.

## Ricevuta e controlli

Ricevuta locale (schema `bq-d-r1-local-v1`): `authorized` vero, `approval` e `not_blind` stringhe non vuote, ora di
congelamento con fuso, impronte del protocollo, del codice (con le dipendenze che costruiscono disegno e risposta), degli
input (catalogo P1, SILSO) e della calibrazione sintetica (CALIBRATION.json e REPLICATES.csv); al momento della lettura il
verdetto di calibrazione si riconta dalle righe di REPLICATES.csv e deve coincidere con quello salvato (revisione di Codex). Il controllo rifiuta campi nulli o vuoti e
qualunque elenco diverso da quello atteso. La risposta osservata dei record primari deve coincidere con la risposta BQ.

## Costo

Calibrazione: 1000 repliche × (1 principale + 6 sensibilità) fit OLS, pochi minuti su un processo. Dato osservato: secondi.
