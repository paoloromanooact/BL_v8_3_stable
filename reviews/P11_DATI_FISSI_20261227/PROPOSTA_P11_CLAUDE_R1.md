# P11 — Far bastare i dati che ci sono (proposta di Claude, rev. 1, 27/12/2026)

**Mandato di Gianluca (27/12 pomeriggio):** «i dati sono questi e dobbiamo farceli bastare, non ci sono altri dati disponibili;
dobbiamo fare qualcosa»; ogni passo rivisto mutuamente con Codex. Domanda della nota: eq. (8) nelle due forme e τ (§ 3; eq. 2, 4, 17).

**Punto di partenza (P1–P10c chiusi, c2efac5).** Ogni dato preso da solo dà «non decidibile per potenza»: Λ₂₁ osservato = 0 ovunque,
potenza a δ = 20 % fra 15 % e 40 % dove calibrato; τ non identificato (P10c: regione di Neyman con l'origine); unico limite calibrato
O2 di A-T-V (δ < 0,20 C2). Nessun trucco statistico crea informazione: le sole leve legittime a dati fissi sono (i) **sommare
l'informazione di dati indipendenti** che condividono lo stesso parametro fisico, (ii) **usare un modello d'errore più efficiente**
(lo stimatore attuale è gaussiano a rumore fisso), (iii) **porre la domanda a cui i dati possono rispondere** (limiti, non scoperte).

## Leve proposte (in ordine di priorità)

**L1 — Analisi congiunta calibrata con τ comune.** Verosimiglianza congiunta su risposte indipendenti con τ (anni) condiviso e
scala a_k, α_k e composizione propri di ciascun dato (le scale di T differiscono, τ = √(b/a) è fisico):
(a) efficienza HMI 2010–2025 (una sola versione primaria di T, scelta prima: proposta 03 come P10c, oppure 01b come A-T-V);
(b) resa polare secolare 1907–2016 (A-L; risposta diversa, ma: verificare sovrapposizione con HMI nel ciclo 24);
(c) efficienza Mount Wilson 1976–2012 (B1; sovrapposizione temporale con HMI 2010–2012 da escludere o modellare).
ARISE MDI+HMI escluso o solo sensibilità (contiene HMI). Test Λ₂₁ congiunto (nullo composito: forma 1 con a_k liberi), Λ₁₀
congiunto, O2 congiunto per inversione (limite su δ comune, definito a T fissato per ogni dato), O3/regione di τ. Calibrazione per
simulazione con generatori dei singoli passi (E-b, G1/G2, B1), semi distinti per calibrazione e verifica. **Non cieco:** i Λ₂₁ osservati
sono già noti (tutti 0), quindi il Λ₂₁ congiunto osservato è prevedibilmente 0 → l'esito ottenibile è un **limite calibrato congiunto
su δ (e sulla regione di τ)**, più stretto dei singoli, oppure «nessun margine». Da dichiarare nel protocollo.

**L2 — Modello d'errore più efficiente sull'efficienza HMI (R1).** Se la dispersione delle efficienze regionali dipende dal flusso
(o dalla fase/emisfero), una verosimiglianza eteroschedastica (varianza ∝ Φ^−γ, γ stimato o fissato da criterio non legato a ε
nei confronti fra modelli) o con effetti casuali per CR × emisfero può aumentare la potenza senza nuovi dati. Prima: diagnosi
descrittiva della struttura dei residui sotto M0 (non sotto M1/M2), regola di scelta fissata prima, poi ricalcolo di potenza su
sintetici con la stessa struttura. Va confrontato con l'adeguatezza del rumore già fatta in P10c.

**L3 — Effetto minimo rilevabile (MDE) per dato e congiunto.** Per ogni disegno, δ a cui la potenza di Λ₂₁ raggiunge l'80 %
(limite inferiore di Wilson), con le simulazioni già esistenti dove possibile; tabella «cosa questi dati possono e non possono dire».
Costo basso; utile per la nota e per l'eventuale scaletta.

## Cosa NON si fa
Nessun nuovo dato, nessuna quarta famiglia di dinamo (D1), nessun prior informativo su τ spacciato per informazione, nessun prodotto
di evidenze dipendenti (versioni di T sullo stesso campione), nessuna scelta guidata da ε osservata, nessuna bozza d'articolo.

## Domande per Codex
1. Le tre leve sono legittime e nell'ordine giusto? Ne manca una migliore (es. inferenza a livello di serie temporale/spazio di stato)?
2. L1: quali risposte sono davvero indipendenti e con quale τ comune difendibile (resa polare e efficienza misurano la stessa
   efficienza BL? il δ è confrontabile fra dati?); stima a priori del guadagno di potenza (somma delle non centralità) prima di spendere.
3. L2: la struttura dei residui giustifica un modello eteroschedastico? Come evitare circolarità?
4. Proposta di sequenza: L3 (subito, poche ore) → L1 (protocollo, codice, corsa) → L2 se la diagnosi lo motiva. D'accordo?
