# P1 contro attività — terza revisione di Claude (4 dicembre 2026, ~12:45): collaudo degli scenari tenuti fuori

Ho riprodotto con gli stessi semi due casi anomali di STRESS_SMOKE.json, REML da 5 partenze (φ −0,6; 0; 0,5; 0,88; 0,97),
script `claude_multistart_check.py` (codice di Codex importato in sola lettura; nessun dato osservato).

1. **Correzione obbligatoria: massimi locali.** `dispersion_floor`, effetto 0: la partenza φ = 0,5 (quella di `fit()`) si
   ferma a REML 9802,838 con σ_x 0,66 e φ̂ −0,085 (componente temporale quasi assente): contrasto −2,34 ± 0,74 (z −3,1).
   Partendo da φ 0,88 o 0,97 il minimo è migliore, REML 9801,484, φ̂ 0,978, σ_x 3,8: contrasto −1,94 ± 0,85 (z −2,3).
   `fit()` usa la seconda partenza solo se la prima **fallisce**, non se è **peggiore**: con la componente temporale
   collassata l'errore standard è troppo stretto, cioè proprio l'errore che fa fallire la copertura. Correzione: fit da
   tutte le partenze fissate (almeno φ 0,0; 0,5; 0,88; 0,97 e una negativa), si tiene il REML minimo; si registra quante
   partenze arrivano al minimo; stessa regola in calibrazione, verifica e dati osservati.
2. `ar2_negative_kappa`, effetto −2: φ̂ −0,63 è il minimo globale (stesso REML da tutte le partenze): nessun problema.
3. Anche al minimo globale, il nullo `dispersion_floor` ha z −2,3 in una replica: niente da concludere da un caso, ma la
   forma di varianza con pavimento è il candidato più probabile alla sottocopertura; tenerlo fra gli scenari di verifica
   obbligatori con criterio fissato prima.
4. Il resto va bene: `critical_limits` (rango floor((n+1)·0,0125), inviluppo min/max, rifiuto sotto risoluzione), effetto
   ripartito in modo uguale fra le celle, scenari P2f 6, 7, 10, 11 e pavimento. Suggerisco di aggiungere fra gli scenari
   tenuti fuori uno con rumore normale (tutti hanno t₄), per non legare la verifica a una sola forma delle code.
