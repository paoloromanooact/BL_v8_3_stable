# Quinto giro: verifica di Claude al posto di Codex (Codex senza crediti, 4 dicembre 2026 ~13:10)

Codice `scripts/tilt_within_harp.py` SHA ff017b0e… (selftest 26/26). Script `claude_self_check_round5.py` (sintetico).
- `_phase_slopes` (effetti fissi HARP × fase per demeaning) = regressione esplicita con indicatrici HARP × fase, LON e LON²:
  C_timing_same 3,9442083852 in entrambi (123 HARP con ≥ 2 epoche per lato; G_jump_h con rumore).
- Caso di prova di Codex (review_fixture): −1,929461 esatto (selftest).
- Valori veri senza rumore: G_jump e G_jump_h → C_timing e C_timing_same 0 (nulli esatti), C_w +0,129 e +0,162 (robustezza);
  G_alt → contrasti di fase 0 (nullo esatto); G_disco_out → C_timing +0,051, C_timing_same −0,158 (robustezza);
  G_prepost → contrasti di fase 2,1775 (potenza); G0_cluster_tv → tutti 0.
Il via tecnico finale su questa versione è quindi una verifica di Claude, non di Codex: da dichiarare nella ricevuta.
