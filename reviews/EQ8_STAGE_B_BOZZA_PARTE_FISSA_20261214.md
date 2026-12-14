# Equazione (8), R1/C2 — tappa B (compilata il 14/12/2026, prima di leggere le risposte osservate)

Protocollo: [`PROTOCOL_EQ8_HMI_R1_C2.md`](PROTOCOL_EQ8_HMI_R1_C2.md). Tappa A congelata il 14/12 (commit e1b09cd, ricevuta
`results/EQ8_HMI/R1/FREEZE_STAGE_A.json`). Emendamento: [`PROTOCOL_EQ8_HMI_R1_C2_AMENDMENT_B.md`](PROTOCOL_EQ8_HMI_R1_C2_AMENDMENT_B.md).
Schema di partenza: [`EQ8_R1_C2_STAGE_B_TEMPLATE.md`](EQ8_R1_C2_STAGE_B_TEMPLATE.md).

Questo testo fissa ciò che il fit osservato della variante A può dichiarare. È compilato dai soli riepiloghi dello studio
di potenza; nessuna risposta osservata (tilt, eᵢ, efficienze) di R1 o C2 è stata letta. Le tabelle in fondo sono prodotte
da `reviews/EQ8_R1_C2_POWER_TOOLS/compila_tappa_b.py`. La potenza della variante B non è un prerequisito (decisione di
Gianluca e Codex, 14/12): B è descrittiva e si completa a parte.

## 0. Impronte dei riepiloghi (richieste dal gate)

<<IMPRONTE>>

## 1. Che cosa può dichiarare il fit — R1 (primario)

<<LETTURA_R1>>

## 2. Che cosa può dichiarare il fit — C2 (replica non cieca)

<<LETTURA_C2>>

## 3. Regole comuni (emendamento § 1)

- Verdetti solo dalla variante A a w = 7, con le soglie di ciascun livello. R1 è primario; C2 è la replica. Se i due livelli
  differiscono in stato, lettura o margini, l'esito si riporta come «non robusto al livello di aggregazione».
- «Non calibrato», senza verdetti, se il controllo di adeguatezza fallisce o una statistica della decisione manca o non è
  finita. Gli intervalli di adeguatezza sono quelli delle tabelle (minimo–massimo delle repliche di verifica centrali).
- τ: identificato solo se valgono entrambe le condizioni: (i) lo studio di potenza lo identifica in almeno l'80% delle
  repliche in almeno uno scenario dinamico centrale; (ii) nel fit osservato l'insieme sotto soglia è chiuso all'interno
  della griglia (ogni tratto in (0, 3000) giorni) e a è sopra il bordo numerico. Se manca (i), τ = null e si riportano solo
  i tratti della griglia sotto soglia; se manca (ii), τ non è identificato e, con a al bordo zero, τ = null.
- Margini: «soppressione ≥ m esclusa» solo per i margini dichiarabili; gli altri si riportano «insensibile a m».
- Forma (2): «sostenuta» solo con rilevazione, M2 sopra M4 oltre soglia, s₀ sopra soglia, τ identificato e specificità
  contro M4 di sola crescita (Wilson superiore ≤ 10%). Altrimenti «dinamica rilevata, forma non distinta» o «dinamica non
  rilevata».

## 4. Variante B, test 3 e sensibilità

- Variante B (T_syn diretto): descrittiva, nessun verdetto; la sua potenza si riporta a parte quando completa.
- Test 3 della nota: descrittivo, con la legge di Joy ristimata in ogni partizione (emendamento § 2).
- Sensibilità dichiarate (descrittive): finestre 3, 5, 11, 15 CR, con riscontro dei margini sulle soglie di w = 7; proxy
  integrale, anche con T − T_min; T_sharp (emendamento § 3); pesi uniformi e √Φ; effetto totale; minimo del ciclo escluso
  (in C2 coincide con il fit primario: nessuna cella entro ±6 CR da CR 2223); modello misto; contrasto HAC; test 2 e 4
  della nota; riscontri (11)/(14) e (12)/(14) in C2; profili di ℓ e κ; BIC nominale.

## 5. Precisazioni dalla revisione di Codex (14/12)

- In R1 la forma (2) risulta sostenuta in 0 repliche negli scenari dinamici centrali e in 1 su 200 nella variante con
  legge di Joy a radice e δ = 20%; il controllo di specificità contro M4 di sola crescita è 0 su 200.
- Gli estremi di adeguatezza di M1 e M2 quasi coincidono (minimo della deviazione standard 15,05238 per M1 e 15,05072 per
  M2). Solo 612 repliche su 1800 hanno entrambe le statistiche identiche fra M1 e M2, e a è al bordo in 362: il bordo
  spiega solo in parte la coincidenza.
- Una stima esplorativa sulle repliche R1 (errori fuori blocco totali, senza omissioni) indica che togliere M5 dai
  competitori non aumenta la potenza (al 30%: 12% con M5, 10% senza). Nessun secondo protocollo.

## 6. Ordine

Revisione di Codex di questo testo → via di Gianluca → commit di congelamento → ricevuta B
(`eq8_hmi_r1_observed.py freeze-b`) → fit osservato (`observed`) → riconteggio indipendente di Codex
(`scripts/eq8_hmi_r1_recount_codex.py`).

## Appendice — tabelle dei riepiloghi della variante A

<<TABELLE>>
