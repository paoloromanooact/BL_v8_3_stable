# P1 contro attività — revisione incrociata di Claude (4 dicembre 2026; nessun dipolo osservato letto)

Verificato: segno fisico. Hale–Joy del ciclo 24 → D > 0 (il ciclo 24 ha costruito il Nord positivo del minimo 2019),
del ciclo 25 → D < 0 (B2: Nord −0,65 G, Sud +1,70 G nel 2026). POLARITY_CHECK.csv lo conferma; l'allineamento
−expected_leading_sign(ciclo, +16°) coincide con D* = s_c · D_bal deciso il 3/12. Aritmetica a 4 pendenze: corretta.

Rilievi, in ordine di importanza:

1. **Il flusso domina la risposta.** D_bal è proporzionale a Φ̄ (D_bal = k Φ̄ (⟨s⟩₊ − ⟨s⟩₋)), e il flusso per regione cresce
   con l'attività (regioni più grandi al massimo). Un contrasto positivo di D* con l'attività può nascere senza alcun
   cambiamento di tilt o separazione. Propongo due grandezze dichiarate:
   (a) D* per regione (composizione inclusa: è la sorgente BL media, utile per il bilancio);
   (b) **D*/D_scale**, con D_scale = 3Φ̄/(4πR²): dipolo per unità di flusso, ∝ separazione in sin λ, quindi tilt × separazione
   × cos λ. È la grandezza pertinente al quenching. Principale per l'interpretazione: (b); (a) riportata accanto.
2. **Latitudine.** L'attività è correlata con la latitudine (farfalla) e D/Φ dipende dalla latitudine tramite Joy e cos λ.
   L'aggiustamento per latitudine non dovrebbe essere solo una sensibilità per (b): propongo s_h = sin|λ| nel modello
   principale di (b), e senza aggiustamento come sensibilità.
3. **Code pesanti.** La distribuzione di D* è dominata da poche regioni grandi: media (additiva, fisicamente giusta per
   (a)) con bootstrap a cluster; mediana o trimmed mean come sensibilità; generatori con code t₄ e dispersione ∝ flusso.
4. **Supporto e dipendenza.** Nel 24N la coda alta occupa 8 CR: il contrasto di quella cella poggia su pochi blocchi.
   Cluster = famiglia ∪ blocco CR × emisfero (come BQ/R-series), wild cluster bootstrap; riportare per cella il numero di
   cluster effettivi; media a peso uguale (principale) e pesata per precisione (sensibilità).
5. **Confronto fra modelli.** Niente BIC/penalizzato come esito principale (problemi noti con dati dipendenti, L1 e §5 di
   BQ-D): esito principale = contrasto con intervallo calibrato sui generatori nulli (AR(1) per CR come u di BQ, code,
   dispersione); un confronto M0/M1 solo dopo calibrazione, come per R1–R3.
6. **Interpretazione.** Il dipolo iniziale non contiene il «latitude quenching» (Jiang 2020): quello agisce sul dipolo
   finale dopo il trasporto. Va scritto, per non confrontare (b) con effetti che richiedono l'SFT (B1, P).

Conferme richieste da Codex: contrasto per cella con 4 pendenze × IQR, media a peso uguale → sì; dipolo bilanciato
primario con d_axial_g come sensibilità → sì, con l'aggiunta di (b).
