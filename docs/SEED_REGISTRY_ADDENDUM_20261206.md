# Registro dei semi — aggiunta del 6 dicembre 2026

`docs/SEED_REGISTRY.md` resta identico alla versione fissata dalla ricevuta Joy 24–25
(`docs/PROTOCOL_JOY_24_25_FREEZE.json`, `seed_registry_sha256` f451f25f…): la coda Joy con gli effetti noti
controlla quell'impronta. La riga del 3a, aggiunta al registro nel commit di congelamento 3a7bbf6, ha interrotto la coda
alle 10:04 del 6/12 ed è stata spostata qui. Va riportata nel registro principale quando la validazione Joy sarà chiusa.

| Zona | Uso | Regola | Stato |
|---|---|---|---|
| 36_800_000–36_800_999 (usate 0–499) | Tilt, controllo sintetico 3a degli artefatti legati alla distanza dal meridiano (`scripts/tilt_disk_artefact_synth.py`, `docs/PROTOCOL_TILT_DISK_ARTEFACT_SYNTH.md`) | default_rng(36_800_000 + replica), repliche 0–499, stessi semi in tutti i 19 scenari (numeri casuali comuni); selftest e prova breve di 8 repliche con default_rng(0), default_rng(7) e repliche 0–7 | registrata il 6 dicembre |
