# Registro dei semi — aggiunta del 7 dicembre 2026, tilt 3e

File separato da `docs/SEED_REGISTRY_ADDENDUM_20261207.md`, la cui impronta è registrata nel fit Joy osservato.
`docs/SEED_REGISTRY.md` resta identico alla versione fissata dalla ricevuta Joy 24–25. Le righe vanno riportate nel
registro principale quando la validazione Joy sarà chiusa.

| Zona | Uso | Regola | Stato |
|---|---|---|---|
| 36_820_000–36_822_499 | Tilt 3e, calibrazione di produzione (`scripts/tilt_3e_calibrate.py`, che importa `scripts/tilt_3e_prepost.py`) | default_rng(36_820_000 + replica), repliche 0–2.499, **gli stessi semi in tutti i 23 scenari** (numeri casuali comuni, come nel 3a); confronti appaiati per replica, allineamento delle singole estrazioni solo parziale | registrata il 7 dicembre, prima della corsa |
| 36_829_000–36_829_009 | Tilt 3e, prova breve `tilt_3e_prepost.py --dryrun` (da ora in poi) | default_rng(36_829_000 + r) | registrata il 7 dicembre |
| 36_829_500–36_829_539 | Tilt 3e, selftest del lanciatore (3 scenari × 40 repliche, interruzione reale e ripresa) | default_rng(36_829_500 + r) | registrata il 7 dicembre |
| 36_829_900 | Tilt 3e, bootstrap del fit osservato (`scripts/tilt_3e_fit.py`, emendamento E1): una sola sequenza default_rng(36_829_900) per tutti gli intervalli, nell'ordine fisso del codice; selftest con default_rng(1) e risposte sintetiche default_rng(7) | registrato il 7 dicembre, prima del congelamento di E1 |
| 36_779_000–36_779_009 (già usati) | Tilt 3e, prove brevi `--dryrun` del 6 e 7 dicembre, prima dello spostamento | default_rng(36_779_000 + r) | usati; dentro la zona proposta da P1–attività |
| 36_779_500–36_779_539 (già usati) | Tilt 3e, selftest del lanciatore del 7 dicembre, prima dello spostamento | default_rng(36_779_500 + r) | usati; dentro la zona proposta da P1–attività |

**Sovrapposizione segnalata da Codex il 7/12.** La bozza P1–attività (`scripts/p1_activity.py`,
`docs/PROTOCOL_P1_ACTIVITY_DRAFT.md`) propone la zona 36_770_000–36_799_999, non ancora registrata e non ancora usata.
Il 3e si sposta quindi a 36_820_000–36_829_999. Dentro la zona di P1 cadono valori già usati: le prove 3e
36_779_000–36_779_009 e 36_779_500–36_779_539 e i semi del fit Joy osservato 36_799_900–36_799_901. P1 li deve escludere,
oppure prendere un'altra zona, prima del suo congelamento. Nessun risultato cambia: le prove 3e erano sintetiche e P1 non
ha ancora usato semi.

Tutte le zone di produzione sono fuori dalla zona Joy (36_700_000–36_749_999), da quella di D1 (36_750_000–36_759_999),
dal 3a (36_800_000–36_800_999) e dalla bozza tilt–flusso–LON (36_810_000–36_810_999). Il collaudo di Codex del 3e ha
usato 2026120701 + 100·i + r, fuori da tutte le zone.
