# Stato della sessione autonoma del 21/12

## Registro

- **11:15** — Avvio. Letti COMPITO.md e le due risposte di Codex sul compito (ACCETTO al round 2). `C_LUNGO_CHIUSO` assente:
  protocolli e codice di S1–S3 si scrivono e si fanno rivedere, ma congelamenti e corse di S1–S3 aspettano quel file.
  `eq8_c_long.py` non è in esecuzione. Memoria: 31 GB totali, 15 disponibili; 16 core.
- **11:19** — Bozza del protocollo S1 scritta (`docs/PROTOCOL_EQ8_S1_SSN_MONTHLY_DRAFT.md`, rev. 1), con la mia revisione
  della serie SILSO di Codex (provvisori esclusi, finestre al minimo non definite, minimi emisferici in sensibilità).
  Ricerca del catalogo Kodaikanal avviata in parallelo.
- **11:20** — **Codex non risponde**: `codex exec` esce con «Error: Not logged in» (`codex_exec_s1_r1.log`);
  `~/.codex/auth.json` non c'è più (i due round del compito alle 11:13–11:14 erano riusciti). Nessun congelamento possibile
  finché Codex non torna: proseguo con codice e protocolli e riprovo periodicamente.
- **11:22** — Codex di nuovo raggiungibile (`auth.json` ricomparso); il log del tentativo fallito è conservato in
  `codex_exec_s1_r1_fallito_login.log`.
- **11:29** — **S1 (§§ 3, 6, 10.1): ACCETTO di Codex al terzo giro** (R1 MODIFICO 5 punti, R2 MODIFICO 2 punti, tutti
  recepiti). Protocollo `docs/PROTOCOL_EQ8_S1_SSN_MONTHLY_DRAFT.md` rev. 3, codice `scripts/eq8_s1_ssn_monthly.py`
  (selftest e prova a secco superati). Congelamento e corsa **in attesa di `C_LUNGO_CHIUSO`** (il comando `freeze` rifiuta
  senza quel file).
- **11:29** — K: il catalogo esiste. NOAA/NCEI `Kodaikanal_Tilt` (Sivaraman, Gupta & Howard 1993; Howard, Gupta &
  Sivaraman 1999), 1906–1987, file annuali `gsptkYY.dat`/`ssptkYY.dat`, ~27 MB; tilt già in convenzione di Joy firmata
  (verificato sul 1950); **nessuna polarità** (niente Hᵢ), aree ombrali, nessun identificativo di gruppo; licenza non
  dichiarata (dati del governo USA). Nessun catalogo di tilt KoSO moderno pubblicato (VizieR, Zenodo, sito KSO verificati).
