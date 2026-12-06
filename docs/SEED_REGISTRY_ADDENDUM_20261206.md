# Registro dei semi — aggiunta del 6 dicembre 2026

`docs/SEED_REGISTRY.md` resta identico alla versione fissata dalla ricevuta Joy 24–25
(`docs/PROTOCOL_JOY_24_25_FREEZE.json`, `seed_registry_sha256` f451f25f…): la coda Joy con gli effetti noti
controlla quell'impronta. La riga del 3a, aggiunta al registro nel commit di congelamento 3a7bbf6, ha interrotto la coda
alle 10:04 del 6/12 ed è stata spostata qui. Va riportata nel registro principale quando la validazione Joy sarà chiusa.

| Zona | Uso | Regola | Stato |
|---|---|---|---|
| 36_800_000–36_800_999 (usate 0–499) | Tilt, controllo sintetico 3a degli artefatti legati alla distanza dal meridiano (`scripts/tilt_disk_artefact_synth.py`, `docs/PROTOCOL_TILT_DISK_ARTEFACT_SYNTH.md`) | default_rng(36_800_000 + replica), repliche 0–499, stessi semi in tutti i 19 scenari (numeri casuali comuni); selftest e prova breve di 8 repliche con default_rng(0), default_rng(7) e repliche 0–7 | registrata il 6 dicembre |
| 36_750_000–36_759_999 (riservate 0–499; selftest 5000–5001) | Joy 24–25, emendamento D1 (deriva lenta senza salto, `scripts/joy_24_25_drift.py`, `docs/PROTOCOL_JOY_24_25_AMENDMENT_D1.md`) | default_rng(36_700_000 + 10 000·5 + replica), formula congelata con indice di scenario 5; bootstrap e tentativi come nel codice congelato; selftest: repliche 5000–5001 con B = 79 e default_rng(123) (un primo collaudo del 6/12 ha usato le repliche 0–1 con B = 79) | bozza del 6 dicembre, da confermare al congelamento di D1 |
