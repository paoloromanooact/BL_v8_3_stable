# Stima approssimata della potenza del confronto predittivo D3 − D1 (Claude, 7 dicembre 2026)

Conto a mano, prima della simulazione B2 concordata; nessun tilt letto. Ipotesi: effetto del flusso come in R1/R2
(+2,18° a 16° per decade, proporzionale a sin λ), DS di log10 Φ nel campione S 0,489 dex, quindi DS dello spostamento medio
dovuto al flusso 1,17°; scala dei residui dal fit Joy osservato (σ0, q, σ_x, σ_f), mediana 25°; record indipendenti,
previsione gaussiana.

- Guadagno atteso in log-punteggio con i parametri veri (oracolo): Σ Δμ²/(2σ²) ≈ 3,6 nat su 2.485 record.
- Costo di stima del termine in più fuori campione: circa 0,5 nat per blocco, 2,5 nat su cinque blocchi.
- Guadagno netto atteso ≈ 1 nat; DS della differenza totale ≈ 2,7 nat (solo rumore fra record, senza la variazione fra
  blocchi né le correlazioni per rotazione e famiglia, che la aumentano).
- Rapporto segnale/rumore ≈ 0,4: il confronto non distingue D3 da D1 con l'effetto stimato. Servirebbe un effetto circa
  1,9 volte più grande per il 50 % di potenza e circa 2,4 volte per l'80 % (z ≈ 2,8).

Proposta: fare la simulazione B2 concordata in forma economica (fit plug-in L1, punteggio predittivo gaussiano per blocco,
gamma di effetti 1×, 2×, 3×) per confermare o smentire questo conto. Se la conferma, il confronto predittivo si dichiara non
informativo prima di farlo e il collaudo di convergenza B4 (circa 5 ore di notte con il budget raddoppiato) non si esegue.
Nota su A3: i 6 fallimenti tecnici erano ESS bulk 338–388 contro 400 con 1.000 estrazioni (budget), i 3 punteggi non
stabiliti erano errore Monte Carlo dello SMC; con questo rapporto segnale/rumore anche una A3 riuscita non avrebbe dato un
verdetto.
