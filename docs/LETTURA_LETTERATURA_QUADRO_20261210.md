# Letteratura e risultati BL-HMI: quadro dopo la lettura integrale (10 dicembre 2026)

Nota di Claude, basata sulle 74 schede di `literature/NOTE_LETTURA_20261209/` (indice: `INDICE.md`), lette pagina per pagina.
Non è una bozza di articolo: serve a rivedere con Codex e Gianluca che cosa replichiamo, che cosa aggiungiamo e dove le
nostre citazioni erano da correggere (`CORREZIONI_DA_APPLICARE.md`, `docs/ERRATA_LETTERATURA_20261210.md`).

## 1. Tilt e quenching

**Che cosa dice la letteratura (verificato).**
- Fra cicli: Dasi-Espuig et al. 2010 usano ⟨α⟩/⟨λ⟩ per ciclo (non pendenze per ciclo); Jiao et al. 2021 trovano un
  coefficiente di Joy che cala con l'ampiezza (T = −0,00107 S_n + 0,61, r = −0,85, cicli 15–24, luce bianca); Tlatova et al.
  2018 e Javaraiah 2023 danno correlazioni deboli o dipendenti dalla pesatura; McClintock & Norton 2013 trovano il calo a sud
  e sul Sole intero, non a nord. La rassegna di Petrovay (2020) lo definisce «still controversial» sul piano osservativo.
- Campo locale: Jha et al. 2020 vedono un calo del coefficiente di Joy di almeno ~15° sopra ~2 kG (forma 1/[1+(B/2,9 kG)^5,8],
  χ²_rid 30,9); il seguito AutoTAB lo vede sopra 2,5 kG ma lo dichiara «very preliminary»; Qin et al. 2025 non trovano
  dipendenza da B_max fra 1 e 3 kG (B_max su sinottiche, scala diversa).
- Flusso: Sreedevi et al. 2024, +3,19 ± 0,75° di ⟨γ⟩/⟨sin λ⟩ per 10²² Mx (≈ 0,9° di tilt a 16°); Stenflo & Kosovichev 2012
  non rivelano una dipendenza (MDI, 160 079 BMR); Weber et al. 2012, nei tubi di flusso con convezione, nessuna dipendenza.
- Evoluzione: Schunker et al. 2020 e Sreedevi et al. 2025 descrivono come la legge di Joy si stabilisce dopo l'emersione;
  Will et al. 2024 vedono il tilt medio raddoppiare con la fase di emersione a pendenza quasi invariata.
- Teoria: Karak & Miesch 2017, nel loro modello, 1–2° di riduzione bastano a limitare la crescita (≈ 10–13 % del tilt di Joy,
  soprattutto a 20–30° di latitudine); non è una soglia universale e Jiang 2020 la cita soltanto.

**Che cosa misuriamo noi (HMI, cicli 24–25).** Quenching con l'attività non rilevato (β = −2,44 [−5,88; +1,06], sensibilità
bassa); Joy 25 − 24 compatibile con zero (+1,78° [−1,27; +4,61]); campo locale a parità di flusso: segno opposto al calo di
Jha (+3,48° ± 1,39°, descrittivo; potenza 62 % per un effetto della taglia di Jha); pendenza col flusso dentro la regione
maggiore che fra regioni (+3,81° [+1,30; +6,33] entro ±40°, attenuazione a ±50° non spiegata); salto al massimo di flusso
escluso (3f); evoluzione graduale non separabile (3g).

**Comparabilità.** Diretta solo per Sreedevi (stessa definizione, A4: +0,76 ± 0,97 contro +3,19 ± 0,75, ampiezza non
riprodotta). Qualitativa per Jha, AutoTAB e Qin (misure del campo e grandezze diverse). Fra cicli: noi tilt magnetici HMI
su due cicli, la letteratura luce bianca su molti cicli: non sostituibili. **Che cosa aggiungiamo:** test con sensibilità
misurata, separazione entro/fra regione, vincolo sul salto al picco, campo locale a flusso fissato. **Aperto:** il confronto
predittivo D3–D1 (collaudo B4-30 non superato, 29/30, blocco 24).

## 2. Sorgente e trasporto locale

**Letteratura (verificato).** Gottschling et al. 2022: 17 regioni deboli; lo SFT riproduce il flusso in un disco di 5° per
5 giorni se parte dopo t₉₀% (90 % del massimo del flusso non segnato, medie di 12 ore); prima, il flusso non è ancora emerso.
**Nessun confronto con la persistenza.** Ugarte-Urra et al. 2015: flusso previsto entro un fattore 2. Yeates 2020: il bipolo
sovrastima del 24 % la variazione netta del dipolo 2010–2020 e mostra già la dispersione per regione (53 su 1090 di segno
opposto); Luo et al. 2026: bipoli simmetrici 54–96 % di errore sulla variazione osservata, mappe realistiche 1,6 %.

**Noi.** BT preregistrato: sui baricentri e sul dipolo locale il trasporto perde contro persistenza e sola rotazione; L²
della mappa migliora quasi sempre (anche per lisciatura), flussi per polarità quasi mai (perdita dovuta alla diffusione
esplicita, prova di griglia). Le 48 coppie finiscono al massimo di USFLUX: fase di crescita, non quella di Gottschling.
**Aggiungiamo:** il confronto con riferimenti semplici, che in letteratura manca; i quantili mappa–bipolo per classe di
flusso e per tipo. **Aperto:** errore osservativo (non stimato), fase dopo il picco (campione nuovo).

## 3. Campo polare

**Letteratura (verificato).** Wang, Jiang & Luo (v1 = v2 nei numeri): previsione di un anno senza sorgenti future, flusso 1
tarato sul campo polare HMI ad alta latitudine (periodo non dichiarato; gli autori ammettono che include l'hindcast); un solo
hindcast (CR 2266); σ ≈ 0,185 G e ±0,21 G distinti; incoerenza fra l'eq. 2 stampata (coefficiente 3) e testo/fig. 1 (3,5).
Upton & Hathaway: previsioni giudicate a vista. ARISE e la simulazione 2010–2024: parametri scelti sugli stessi dati che
descrivono. Solar Orbiter: verifica indipendente su due istantanee. **Nessun lavoro letto misura l'errore della previsione
polare su molte origini con parametri fissati prima.**

**Parametri del nostro trasporto (scoperta della lettura).** η 466,8 km²/s e D_u 0,025 km/s sono di Whitbread et al. 2018
(cicli 21–23); Yeates 2020 li riporta ma con il ciclo 24 non li adotta (campo polare troppo forte) e usa η 350, D_u 0,041.
Va deciso quale coppia è principale per B1 e per la previsione a più origini, prima dei congelamenti.

**Noi.** B2: Nord −0,65 G contro −0,72 ± 0,21 previsti (un punto per emisfero). B1 (attribuzione) e la previsione a più
origini (bozza) aggiungerebbero ciò che manca in letteratura: attribuzione per regione e valutazione fuori campione.

## 4. Correzioni principali alle nostre citazioni

Le più rilevanti: attribuzione di η/D_u a Yeates 2020; Karak & Miesch e la soglia di 1–2° (non 16–32 % a 15°); McClintock &
Norton (il calo c'è, a sud e sul Sole intero); Sreedevi (unità dell'ampiezza di Joy); saturazione di B_max (Sreedevi 2024, non
Jha 2020); Wang Z.-F. 2021 (nessun uso di SHARP, sovrastima solo per le regioni asimmetriche); il «24 %» solo di Yeates 2020;
formula exp(−λ²/252) di Whitbread 2018. Elenco completo con file e righe in `CORREZIONI_DA_APPLICARE.md`.
