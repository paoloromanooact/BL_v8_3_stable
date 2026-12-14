# Revisione di Claude del lavoro di Codex sull'equazione (8), 11–13 dicembre 2026

Letti: EQ8_HMI_DESIGN, PROTOCOL_EQ8_HMI, EQ8_HMI_RESULTS, EQ8_HMI_PHYSICAL_LAG_RESULTS, EQ8_HMI_POWER_RESULTS,
EQ8_HMI_VECTOR_RESULTS, EQ8_HMI_VECTOR_ORIENTATION_RESULTS, confrontati con la nota di aprile (5 pagine, lette integralmente).

**Punti forti.** Protocolli congelati prima delle risposte, calibrazioni sintetiche con criteri scenario per scenario, riconteggi
indipendenti, verifica fuori blocco; il confronto diretto delle forme (1) e (2) e la potenza sono esattamente le domande del
§1 della nota; il pilota sul campo azimutale Bφ è l'idea più vicina al B_φ della nota.

**Rilievi.**
1. **Scala (sostanziale).** Tutti i test (C1, forme fisiche, potenza) usano il proxy HMI diretto al posto di T. Nella nota
   T = ±√SSN ∝ B_φ e SSN misura il flusso emerso (∝ B_φ²); il proxy HMI misura lo stesso flusso, quindi corrisponde a B_φ²:
   con il proxy diretto la forma (1) diventa 1 + a B_φ⁴, la (2) non è quella della nota e i τ simulati (174–724 giorni)
   vanno letti su quella scala. Sono la **variante B**. La variante A (T = √proxy) non è stata ancora provata. Annotato nel
   README (fd1cd8b); proposta: una riga uguale in testa a EQ8_HMI_RESULTS, _PHYSICAL_LAG_RESULTS e _POWER_RESULTS.
2. **Forma del test in C1.** Il modello dinamico aggiunge c·(dT/dt)² in modo additivo; la nota propone le forme moltiplicative
   (1)–(2) e, come test 1, l'eq. 19 con χ, χ² e Tχ firmati. C1 è un sottoinsieme dell'eq. 19 senza χ lineare né Tχ. Va
   detto nei risultati (il confronto esatto 18/19 con predittori firmati è nella nota delle sorgenti, a12cdb4: bene).
3. **Risultato da mettere in evidenza.** Nel fit fisico a = b = 0: anche il quenching d'ampiezza (forma 1) non ha sostegno
   nell'efficienza di cella. È coerente con i risultati del filone tilt e merita una riga nel README.
4. **Potenza a livello di cella** 52–55% al 30% di soppressione: giustifica il passaggio al livello di regione (R1).
5. **Soglie numeriche** del confronto fisico ~10⁻¹² con falsi positivi fino a 7,5% (integrale): la rev. 3 di R1/C2 usa il
   massimo dei quantili per scenario.
6. **Bφ vettoriale.** È il proxy più vicino al segno e al ruolo di B_φ, ma è fotosferico (non il toroidale profondo) e nel
   ciclo 24 il verso medio non regge (0/20 centri). Proposta: sensibilità solo ciclo 25 dopo R1, dichiarata; non primario.
7. **Test della nota non ancora fatti:** test 3 (residui di Joy; è secondario in R1), test 4 (asimmetria; descrittivo nella
   rev. 3), test 5 (resa del campo polare) e previsione 1 (aggiunta nella rev. 3).
