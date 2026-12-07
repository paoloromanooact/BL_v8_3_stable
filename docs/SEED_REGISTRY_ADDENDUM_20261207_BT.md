# Registro dei semi — aggiunta del 7 dicembre 2026, BT-HMI

| Zona | Uso | Regola | Stato |
|---|---|---|---|
| 36_845_000 | BT-HMI, bootstrap per componenti sulla verifica (`scripts/bt_hmi_verify.py`, letto dalla ricevuta) | un solo generatore default_rng(36_845_000) per tutti i confronti, nell'ordine fisso del codice | registrato il 7 dicembre, prima del congelamento |
| 36_845_001 | BT-HMI, PIT del raggio comune per coppia (`radius_pit`) | default_rng((36_845_001, i)), i = indice della coppia, 4.000 estrazioni | registrato il 7 dicembre, prima del congelamento |
| 2026120799 | BT-HMI, prove sintetiche di `scripts/bt_hmi.py --selftest` | default_rng(2026120799) | usato il 7 dicembre |

Fuori dalle zone del giorno (potenza a 20 blocchi 36_841_000–36_844_199, concordanza Joy 36_835_000–36_835_013).
