# Pilota LOS sulle patch a polarità singola — lettura descrittiva (7 dicembre 2026, Claude da solo)

Selezione a posteriori dichiarata (6 casi di Codex, due per strato); LOS diviso per μ come campo radiale approssimato;
proiezione ortografica (errore ≈ 0,3° vicino al bordo). Prodotti: `LOS_ANELLI.csv`, `LOS_CONTROLLI.csv`, script
`anelli_los.py`; file a disco intero in `/storage/shared/gianluca/HMI_M720s_B1_pilot/` (manifest con SHA-256). Niente di
questo cambia B1: è un controllo su dove sta la polarità mancante.

**Controlli:** la latitudine calcolata al centro del disco coincide con B0 entro 0,03°; in tutti e 6 i casi il flusso entro
1° dal centro pesato della HARP ha il segno della polarità maggioritaria.

**Che cosa si vede (100 G; 50 G simile):**
- Nel riquadro la polarità mancante è assente in 5 casi su 6 (in 11328, strato «più flusso opposto locale», è il 14 % della
  maggioritaria); nell'anello 0–2° è sotto lo 0,4 % in 4 casi, 4 % in 11495 e 22 % in 11328.
- La polarità **maggioritaria** continua fuori dal riquadro: già nell'anello 0–2° il suo flusso è dal 40 % al 180 % di quello
  nel riquadro. Le patch sembrano pezzi di plage unipolari più estese, non bipoli tagliati dal riquadro.
- Anello 2–5°: in 11921, 12968 e 11393 il flusso opposto è dall'1 al 16 % della maggioritaria nel riquadro; in 11328, 12505 e
  11495 è paragonabile o maggiore (0,9–1,6), ma in tutti e tre c'è un'altra HARP entro quella distanza (11314/11326, 12471,
  11469), quindi il flusso non si può attribuire alla patch.
- Oltre 5° dominano le regioni vicine (rapporti da 2 a 25).

**Lettura prudente:** in questi 6 casi la polarità opposta non sta subito fuori dal riquadro SHARP; dove compare a 2–5° c'è
sempre un'altra regione. È compatibile con l'esclusione dal bilancio principale come regola dichiarata (patch non
bilanciabili, 3,00 % del flusso di W), senza dire quale contributo polare manchi. Sei casi scelti a posteriori non sono un
campione: nessuna generalizzazione.
