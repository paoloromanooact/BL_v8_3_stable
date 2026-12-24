<!-- INTESTAZIONE DI CONGELAMENTO (aggiunta da Claude il 24/12/2026; tutto ciò che segue la riga «CORPO R2» è il testo R2 identico byte per byte) -->
# Protocollo Bφ R2 — effetto della griglia sinottica a istante fisso (CONGELATO il 24/12/2026)

- **Punto della nota:** § 6, eq. (15)–(17) (orientazione di B_φ), prerequisito di un eventuale nuovo confronto dell'eq. (8).
  Diagnostica **descrittiva e non cieca**; nessun accesso a ε_BL, nessun test di τ.
- **Provenienza:** bozza R1 di Codex (24/12, 14:01; copie identiche in `/tmp/PER_CLAUDE_SPEC_BPHI_20261224.md` e nella radice
  del repository MWO); revisione di Claude R1 MODIFICO (aliasing, stencil, verso, tempi); R2 di Codex (14:07), **ACCETTO di Claude**
  alle 14:07:46 (chiamata `claude -p` di Codex, registro locale di Codex del 24/12) e accettazione di Codex invariata
  (`reviews/PILOTA_BPHI_20261224/REVISIONE_BPHI_R2.md`); seconda revisione di Claude (sessione interattiva, 24/12 14:14–14:15) e di Codex con **ACCETTO**
  (`reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_NOTA_D3_BPHI_R1.txt`, punti 4–5).
- **Impronte:** corpo R2 originale `reviews/PILOTA_BPHI_20261224/PROTOCOL_BPHI_R2_20261224.md` SHA-256 `fc6d3ddf31f3c2912fa443202ec4e55265cc7be76eba058075657f341c80d4dc` (il corpo qui sotto è identico); l'impronta di questo documento con
  intestazione è nella ricevuta `reviews/PILOTA_BPHI_20261224/RICEVUTA_CONGELAMENTO_BPHI_R2.md`.
- **Prima di ogni misura restano:** congelamento del manifest (percorsi, identificativi, tempi, hash FITS Br e Bp, metadati,
  geometrie, codice) e revisione reciproca del codice; dopo la corsa, riconteggio indipendente.
- **Nel resoconto:** con 8 regioni per ciclo uno scarto di 1–2 regioni resta descrittivo e non consente di concludere che esista
  una differenza sistematica fra i cicli. Prima di usare B_φ in ε_BL (§§ 5–7 della nota) servirà un protocollo separato con
  criteri concordati di orientazione e copertura.
- Non si modifica: una regola nuova richiede un nuovo protocollo.

<!-- CORPO R2 -->
# Bφ · §6, eq. (15)–(17) · R2 Codex dopo revisione Claude
24 dicembre 2026. Diagnostica descrittiva non cieca. Risultati già noti per cicli 24 e 25 rispettivamente: SHARP 7/8 e 6/8, sinottiche 4/8 e 6/8, stabilità emisferica 0/20 e 20/20. Ciclo 24 primario, 25 confronto. Nessuna selezione ulteriore.
## Dati e controlli preliminari
Usare in BL_v8_3_stable le 16 righe di results/EQ8_HMI/VECTOR/ORIENTATION/SHARP_SYNOPTIC.csv (SHA256 2b93ef7942a3379923497ac28bb0479014a51bad5b2a96ad91f0d7c01434e3d2). Applicare docs/PROTOCOL_EQ8_HMI_VECTOR_BRIDGES.md e docs/PROTOCOL_EQ8_HMI_VECTOR.md per geometria e convenzioni. Prima delle nuove misure congelare manifest con percorsi, identificativi, tempi, hash di FITS Br e Bp, metadati, geometrie, codice e protocollo. Verificare unità in G o equivalenti, WCS coincidenti Br/Bp dello stesso record, qualità e orientazione. Bp positivo verso ovest in entrambe le serie, atteso −leading_sign. Controllare su HARP 1028 già noto (atteso +1, entrambe mediane positive) e riprodurre byte per byte il CSV storico col driver originale. Fermarsi per incongruenze.
## Geometria e misura
Verifica Codex su 16 keys.json SHARP: 0,03° × 0,03° CEA. BP_JSOC_KEYS.json di hmi.b_synoptic_small: −0,5° × 0,005556 in sin latitudine, circa 176,85 pixel nativi per cella (λ CEA unitario). Verificare con WCS completa. Censire da metadati disponibilità di altre epoche e contributi temporali. Per ciascun punto registrare tempo SHARP, tempo effettivo sinottico e differenza C−A se documentabili, altrimenti NA con motivo. T_OBS globale insufficiente. Solo descrizione.
A SHARP nativo, B identico istante e ritaglio SHARP sulla griglia sinottica, C sinottica originale. Per B in longitudine Carrington e seno latitudine, gestire periodicità 360°, intersecare impronte WCS dei pixel nativi con la cella, affinando i bordi curvi fino a variazione della somma assoluta delle differenze di area per pixel divisa per area cella <10⁻⁵ fra due raffinamenti successivi (1,2,4,…,1024 segmenti per lato, altrimenti mancante). Richiedere area coperta ≥90% della cella e area finita ≥90% dell'intera cella. Media Bp pesata sulle aree finite normalizzata alla loro somma. Registrare N e F come numeri di pixel sovrapposti con area positiva totali e finiti, senza soglie sui conteggi. Nessuna estrapolazione.
Undici punti originali 20–80% fra centroidi positivo e negativo, bilineare nativa A e sinottica B,C, tutti i vicini a peso positivo finiti, longitudine sinottica periodica. Stessa maschera A,B,C. Meno di 9/11 comuni: riga mancante mantenuta. Nessuna sostituzione. Mediana zero indeterminata.
## Resoconto
Prima coperture, distribuzione N,F per regione e ciclo e motivi delle perdite. Poi mediane in G con modulo e segno, flag descrittivo già noto |mediana|<0,1 G, transizioni A→B e B→C per ciclo (corretto, errato, indeterminato, mancante), discordanti nei due versi e denominatori. A→B quantifica il cambio di griglia a tempo fisso. B→C confonde composizione, geometria e trattamento. Ricostruzione temporale con protocollo separato. Nessuna generalizzazione emisferica, nessuna deroga alle soglie originarie, nessun accesso a ε o stima di τ. Revisione reciproca del codice prima dell'esecuzione e riconteggio indipendente dopo.
