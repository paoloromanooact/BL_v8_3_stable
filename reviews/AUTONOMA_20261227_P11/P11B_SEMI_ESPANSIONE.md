# P11b — espansione dei semi prima dell'assegnazione (Claude, 27/12/2026)

Regola: COMPITO.md «Semi di P11b» e P11b § 7. Fascia candidata **874_000_000–874_999_999** (estremi inclusi). Da rivedere e
ripetere indipendentemente da Codex prima del congelamento di P11b-1.

## 1. Formula di P11b e suo dominio

seme = 874_000_000 + 100_000·f + 1000·j + r, j = 7·(scenario − 1) + media, scenario 1–13, media 0–6 → j = 0–90;
f ∈ {0 prove, 1 timing, 2 pilota delle bande, 3 massimi delle bande, 5 calibrazione, 7 verifica, 9 riscontro sintetico
indipendente}; r = 0–31 (timing), 0–199 (pilota bande), 0–998 (massimi, calibrazione), 0–999 (verifica, prove, riscontro).
Massimo 874_000_000 + 900_000 + 90_000 + 999 = **874_990_999** ≤ 874_999_999. Iniettività: r < 1000 e 1000·j + r ≤ 90_999 <
100_000, quindi (f, j, r) ↦ seme è iniettiva. Blocchi f = 4, 6, 8 e la coda 874_991_000–874_999_999 restano riservati e inutilizzati.
Generatore: `PCG64(SeedSequence(seme))` con figli fissi (`spawn`) per cataloghi, componenti comuni e innovazioni.

## 2. Ricerca nel repository (scripts/, python/, docs/SEED_REGISTRY.md)

1. **Letterali interi ≥ 10⁸** (regex sui file .py .sh .c .pro .md .txt .json): nessuno nella fascia. Quelli presenti non sono
   semi o sono fuori fascia: 100_120_999 (limite delle prove a secco P10c nel registro), 123_456_789 (prove MDI), 125_000_000
   (frazione di secondo TAI), 257_949_154 (byte scaricati), 696_000_000 (RSUN_REF in metri), 2_026_1xx_xxx (semi bq/tilt/bt/
   morphology, > 2·10⁹), 2_147_483_648 (bandiera di qualità), 38_999_999_000 (prova a secco di eq8_c_long, usato senza
   offset: `synthetic_values(..., DRY_SEED)`), 202_405_080_312 (data), 2⁵³ (repro_compare).
2. **Costanti con nome SEED/BASE/OFF/STRIDE/DRY/SHIFT ≥ 6·10⁷** (169 costanti): massimo fra le basi ordinarie 71_000_001;
   basi di prova 90_450_000–93_290_000 con scostamenti ≤ 300_000 (A-T-V 93_000_000 + 150_000·p + 2000·t + 1000·k + r ≤
   93_271_999; risposta 93_290_000); prove a secco P10a–c con +50_000_000 ≤ 100_120_999. Nessuna raggiunge 874·10⁶.
3. **Moltiplicatori nelle formule dei semi:** il massimo moltiplicatore letterale è 100_000 (hmi_followups 40_000_000 +
   100_000·cfg + k; t3_mwo 60_000_000 + 100_000·i + k; t5 31/32_000_000 + 100_000·n + k; eq8_prospective_horizon
   SEED_BASE + 100_000·fase + 10_000·ti + r); per arrivare a 874_000_000 servirebbero indici ≥ 7740 (cfg, i, n, fase sono
   contatori di configurazione o scenario con domini di poche unità o decine, come registrati nelle rispettive righe del registro).
   Formule con passo simbolico: eq8_hmi_compare `SEED + phase·10_000 + index·REPS + i` (SEED e REPS piccoli, verificati).
4. **Domini non interi o indeterminati:** `bq_sid_study.py:127` usa `default_rng()` (entropia del sistema a 128 bit, nessun
   seme intero: non può coincidere con un seme intero registrato se non con probabilità trascurabile ~2⁻¹²⁸); le `SeedSequence`
   a più componenti ([base + i, j, e] di P10a/P10b, [seed, emisfero, …] di eq8_c_long) hanno entropia diversa da quella a un
   solo intero usata da P11b e non collidono con essa.
5. **Registro (docs/SEED_REGISTRY.md):** massimo valore registrato 100_120_999 (prove P10c), poi semi > 2·10⁹; nessuna
   prenotazione nella fascia 800–900·10⁶.

**Esito di Claude:** nessuna intersezione; nessun dominio indeterminato che possa raggiungere la fascia. Riserva da registrare
in `docs/SEED_REGISTRY.md` al congelamento di P11b-1 (prima del primo lancio), con le liste di chiavi delle prove (f = 0) e del
riscontro indipendente (f = 9) fissate prima del lancio.
