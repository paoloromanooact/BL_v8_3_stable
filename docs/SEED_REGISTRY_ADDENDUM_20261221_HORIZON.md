# Addendum al registro dei semi — studio di orizzonte del test prospettico HMI (21 dicembre 2026)

- **Codice:** `scripts/eq8_prospective_horizon.py`. **Protocollo congelato:** `docs/PROTOCOL_EQ8_PROSPECTIVE_HORIZON.md`.
  **Ricevuta:** `results/EQ8_PROSPECTIVE_HMI/HORIZON/FREEZE_HORIZON.json`.
- **Riserva:** 38 000 000–38 999 999, libera al 21/12. Verificata da Codex nei registri e negli script; l'intervallo
  40 000 000–43 600 000 è già usato da `hmi_followups.py` e `t3_mwo_analysis.py`.
- **Semi del disegno:**
  - disegno futuro: 38 000 000;
  - traiettoria d'errore su T: 38 000 001;
  - convergenza della griglia: 38 099 000–38 099 007.
- **Repliche:** 38 100 000 + 100 000·fase + 10 000·verità + r, con r < 4096.
  - Fasi: centre 0, cal 1, ver 2, phase_m13 3, phase_p13 4, flux_sel 5, t_error 6, noise_node0 7, noise_node8 8.
  - Verità: 0–8 (per i centri, l'indice del nodo).
  - Totale: 112 396 semi distinti (prova 13 del selftest).
- **Selftest:** semi fissi locali (3, 5, 7, 12345, 100·ti + r, 1000·ti + r) su dati sintetici, fuori dalla riserva e senza
  uso nei risultati.
