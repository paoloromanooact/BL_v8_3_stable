# Pilota B_φ R2 — esito descrittivo (24/12/2026)

**Punto della nota:** § 6, eq. (15)–(17) (orientazione di B_φ), prerequisito di un eventuale nuovo confronto dell'eq. (8). Diagnostica
**descrittiva e non cieca**; nessun accesso a ε_BL, nessun τ. Protocollo congelato `docs/PROTOCOL_EQ8_BPHI_GRID_R2.md`; codice
`scripts/eq8_bphi_grid_r2.py` (Codex MODIFICO ai giri 1–2, ACCETTO al giro 3); manifest congelato prima della misura
(`MANIFEST_BPHI_R2.json`, 20:37); misura (`BPHI_R2_RESULTS.json`, 20:39, un processo); riconteggio indipendente di Codex: **CONFERMO**
(`reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_BPHI_RICONTEGGIO_R1.txt`): ricalcolo dai FITS con codice proprio di 44 punti in quattro
regioni (1028, 3686, 3563, 7737; scarto < 2·10⁻⁷ G) e verifica di 90 celle con il rettangolo candidato allargato; per tutte le 16 regioni
controllo di conteggi, transizioni e concordanza di A e C con il CSV storico.

**Controlli preliminari superati:** il driver originale riproduce `SHARP_SYNOPTIC.csv` byte per byte; HARP 1028 dà il segno atteso (+1) con
entrambe le mediane positive; per i 16 record coincidono forme Br/Bp, identità del record, chiavi WCS del record e intestazione del Br,
qualità zero (Br, record, sinottica), geometria e unità della sinottica. Limiti dichiarati: l'unità G del Bp SHARP segue la convenzione
della serie (il record locale ha BUNIT «Invalid KeyLink»); il verso ovest è la convenzione documentata e il controllo su HARP 1028 è una
verifica di coerenza interna; il tempo effettivo della sinottica non è documentabile con i metadati locali (riportato solo il passaggio
nominale al meridiano centrale).

**Misure:** A = SHARP nativo; B = lo stesso record ritagliato sulla griglia sinottica a istante fisso (sovrapposizione delle impronte
WCS calcolata per raffinamenti successivi, con convergenza al criterio di 10⁻⁵ in tutte le 459 celle; mediana 204 pixel per cella); C = sinottica originale. Undici punti fra i baricentri
delle polarità, 11/11 comuni in tutte le 16 regioni. A e C coincidono con le mediane storiche (nessun effetto dei vicini a peso zero né
della maschera comune in questo campione). «Corretto» = concordanza del segno della mediana con il segno atteso −leading_sign.
Distribuzioni dei pixel sovrapposti e finiti per regione e ciclo e mediane firmate: campi `coverage` e `rows` di `BPHI_R2_RESULTS.json`.

| Ciclo | A corretti | B corretti | C corretti | A→B | B→C |
|---|---|---|---|---|---|
| 24 (primario) | 7/8 (errato 3686) | 7/8 (errato 3686) | 4/8 (errati 1321, 3563, 3686, 4698) | 7 corretto→corretto, 1 errato→errato | 4 corretto→corretto, 3 corretto→errato (1321, 3563, 4698), 1 errato→errato |
| 25 (confronto) | 6/8 (errati 7737, 7871) | 7/8 (errato 7871) | 6/8 (errati 7871, 13691) | 6 corretto→corretto, 1 errato→corretto (7737: A −5,86 G, B +2,00 G), 1 errato→errato | 6 corretto→corretto, 1 corretto→errato (13691), 1 errato→errato |

Flag descrittivo |mediana| < 0,1 G: C in 1321, 3563, 4698, 4817 (ciclo 24) e 7871, 10413 (ciclo 25).

**Lettura (concordata con Codex):** nelle otto regioni del ciclo 24, A→B conserva sempre il segno (7/8 → 7/8). I tre nuovi disaccordi
emergono in B→C, dove si confondono composizione temporale, geometria e trattamento della mappa; in quei tre casi |C| è circa 116, 2125 e
5916 volte più piccolo di |B| (1321, 3563, 4698). Con otto regioni per ciclo, il pilota non consente di stabilire se esista una differenza
sistematica fra i cicli né di generalizzare per emisfero. Restano i limiti dichiarati su unità, verso e tempi. Il pilota riguarda il § 6,
eq. (15)–(17); il confronto fra le due forme dell'eq. (8) e la stima di τ restano aperti. La ricostruzione della composizione temporale
richiede un protocollo separato; un uso di B_φ in ε_BL (§§ 5–7 della nota) richiede criteri concordati di orientazione e copertura.
