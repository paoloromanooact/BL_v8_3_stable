# L0 — scelte d'implementazione dove il protocollo non era esplicito (agente autore del codice, riviste da Claude, 28/12/2026)

Codice: `scripts/local_dq_l0.py` (SHA-256 b5ed24653865001a…). Da confermare da Codex.

1. Coppie di rumore: mappa giornaliera selezionata (12:00) + mappa `fits/` della stessa HARP a esattamente ±h ore; un'epoca può
   dare due coppie allo stesso ritardo; nessuna coppia fra due mappe orarie (riproduce esattamente i conteggi del protocollo).
2. Mappe orarie senza manifesto: SHA calcolato alla lettura e registrato, non verificabile.
3. Metadati: 1800 righe (HARPNUM, T_REC) duplicate identiche fra file mensili eliminate; duplicati non identici tenuti al primo e
   contati (0 nella prova).
4. Terzili di NPIX per proxy sulle mappe giornaliere valide per quel proxy (quantile lineare), classi ≤q1, (q1,q2], >q2;
   cella = 3·terzile + classe |LON|, seme 961 000 100 + 10·cella + k.
5. Regola d'instabilità applicata anche nelle celle qualificate (σ = √γ_cella(1 h)); la scala alternativa √(γ(1 h)/2) solo per le
   unità in cui la regola scatta; conteggi di sensibilità se scatta in almeno un'unità usata; senza γ(1 h) globale tutti i
   conteggi dipendenti dal rumore di quel proxy = NaN.
6. Bootstrap: SE = SD (ddof=1) sulle repliche con ≥ 2 ritardi (numero registrato); instabile se intercetta ≤ 0 o non finita o
   SE > 50 % dell'intercetta.
7. Derivata: epoche consecutive = mappe valide consecutive della HARP; anche la mappa centrale deve essere valida (il suo T
   entra in |Δ ln T|); Ṫ in G/giorno.
8. σ_c: Ṫ* ~ N(Ṫ_oss, D Σ_T Dᵀ) per HARP (Cholesky), Σ ristretta alle derivate primarie della HARP; HARP in ordine crescente,
   un generatore per proxy × scala; estrazioni solo per HARP con almeno una coppia candidata.
9. Coppie: nello stesso ramo a = epoca più antica; fra rami orientate crescita → decadimento. Simmetria: Ṫ_a·Ṫ_b < 0, entrambe
   |Ṫ| > 2σ_Ṫ, |c| ≤ σ_c. Miste: rami opposti con |c| > 2σ_c, qualunque segno. PAIRS.csv contiene tutte le candidate con
   |Δ ln T| ≤ 0,10, anche quelle «none».
10. t_max al bordo = prima o ultima ora valida sotto lo stesso filtro di t_max (|LON| ≤ 60°, QUALITY, USFLUX > 0); queste HARP e
    quelle senza t_max fuori da coppie e conteggi primari, riportate a parte.
11. Tabella § 8: «≥ 3 epoche consecutive» = almeno una derivata centrata; «almeno una |Ṫ| > 2σ_Ṫ» su tutte le derivate di
    qualunque ramo; distribuzioni come quantili (coppie per HARP q25/50/75/90 + max; |ΔLON| ed età q0/10/25/50/75/90/100, età
    delle due epoche insieme).
12. Criterio D-L1: coppie solo nelle celle N e S (EQ esclusi), T primario, scala primaria, tutto |ΔLON|; R: mediana su tutte le
    HARP con t_max, comprese quelle al bordo (variante senza bordo in RESULT.json).
13. Copertura § 9: ora valida = QUALITY ∈ {0, 0x80}, USFLUX > 0, variabile finita (anche per AREA_ACR); finestre di R = 49 record
    orari presenti e validi a |LON| ≤ 50°; ramo stretto come § 5 (crescita se s+48 < t_max, decadimento se s > t_max); R
    indisponibile se denominatore ≤ 0 o manca ogni finestra o quella alle 12 TAI; numeratore negativo non escluso. Frazione di
    copertura: intervalli di crescita se finiscono ≤ t_max, di decadimento se iniziano ≥ t_max (non stretta, altrimenti l'ultimo
    incremento verso il massimo andrebbe perso). HARP = tutte quelle della selezione.
14. Latitudine esattamente 0: né positiva né negativa. p99,9 con interpolazione lineare di numpy.
15. Protezione aggiunta: `--dry` richiede `--limit-harps` e `--out` sotto /tmp.
