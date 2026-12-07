# Registro dei semi — aggiunta del 7 dicembre 2026

`docs/SEED_REGISTRY.md` resta identico alla versione fissata dalla ricevuta Joy 24–25 (`seed_registry_sha256`
f451f25f…), come per l'aggiunta del 6 dicembre. Le righe vanno riportate nel registro principale quando la validazione
Joy sarà chiusa.

| Zona | Uso | Regola | Stato |
|---|---|---|---|
| 36_799_900, 36_799_901 | Joy 24–25, fit osservato (`scripts/joy_24_25_observed.py`): bootstrap-t del §3 sulla finestra simmetrica (36_799_900) e sulla finestra T2 (36_799_901) | bootstrap SeedSequence((seme, 1)); tentativi default_rng(seme·7 + 3 + …), come nel codice congelato; selftest con il seme 123 su una risposta sintetica (default_rng(7)) | registrata il 7 dicembre, prima della lettura del tilt osservato |

Le due zone sono fuori dalla zona Joy (36_700_000–36_749_999), da quella di D1 (36_750_000–36_759_999) e da quella del 3a
(36_800_000–36_800_999).
