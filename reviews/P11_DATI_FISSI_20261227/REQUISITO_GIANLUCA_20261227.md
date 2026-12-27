# Requisito di Gianluca per P11 (27/12/2026, dopo la proposta rev. 1)

«Dall'analisi dei dati dobbiamo ottenere informazioni sulle formule dell'eq. 8 e su τ, ovviamente con errori e percentuali di
probabilità. Quello che proponi potrebbe andare bene; revisionati mutuamente con Codex.»

Conseguenze per il protocollo di P11 (da fissare prima delle corse):
- **Uscite obbligatorie sul dato congiunto (L1, con L2 se adottato):**
  1. probabilità delle forme P(M0), P(M1), P(M2 | tutti i dati) in percentuale, con sensibilità ai prior e **verifica di affidabilità**
     sui sintetici (classi di probabilità, Brier); se non affidabili, scriverlo accanto al numero, senza ometterlo;
  2. τ: stima puntuale, intervallo di credibilità (5–95 %) e intervallo di confidenza calibrato (Neyman/inversione del profilo), con
     copertura verificata; P(τ > 0,5 anni), P(τ > 1 anno), P(τ > 2 anni) contro i valori del prior; se l'intervallo tocca i bordi,
     riportare il limite superiore (o inferiore) con il suo livello;
  3. a, b (o δ a T fissato) con errori (1σ e 95 %) e limite superiore calibrato al 95 % sul termine dinamico;
  4. Λ₂₁, Λ₁₀ congiunti con p-value calibrati, potenza e MDE (L3).
- Ogni numero porta la sua etichetta di affidabilità (calibrato / nominale / non affidabile), senza letture sopra il dato.
