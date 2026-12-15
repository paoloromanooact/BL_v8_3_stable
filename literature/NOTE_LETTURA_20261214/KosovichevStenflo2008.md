# Scheda di lettura — KosovichevStenflo2008 (Kosovichev & Stenflo 2008)

**Livello di lettura:** testo integrale letto. Data 14 dicembre 2026. PDF della rivista (ApJ 688, L115–L118, 4 pagine,
accesso libero «bronze» su IOPscience); nessuna versione arXiv trovata (ricerca API arXiv per autori e titolo). PDF tenuto
solo nello scratchpad (`C/ks2008.pdf`), non copiato in `literature/pdf/` perché non ha id arXiv. Pagine L116 e L117 viste
come immagini (Fig. 1–3).
**Passaggio documentato:** sorgente all'emersione (osservazione): come si forma il tilt durante la crescita del flusso del
singolo bipolo. Non tratta fase del ciclo, trasporto o Ṫ emisferico.

## 1. Riferimento completo (verificato)

A. G. Kosovichev (Stanford) e J. O. Stenflo (ETH Zürich), «Tilt of Emerging Bipolar Magnetic Regions on the Sun», The
Astrophysical Journal **688**, L115–L118, 1 dicembre 2008 (ricevuto 30/9, accettato 9/10, pubblicato 24/10/2008).
DOI [10.1086/595619](https://doi.org/10.1086/595619). Nessun arXiv.
Verifica: intestazione del PDF; Crossref (ricerca bibliografica: 10.1086/595619, vol. 688, pp. L115–L118); Semantic Scholar
(nessun id arXiv).

## 2. Che cosa misurano o modellano

Variazione del tilt dei BMR durante l'emersione; relazione con latitudine, flusso, separazione delle polarità. Domanda:
il tilt nasce sotto la superficie o si forma dopo l'emersione (Coriolis su tubi in risalita, rilassamento E–O)? (p. L115).

## 3. Dati e periodo (o modello e parametri)

- Magnetogrammi SOHO/MDI a cadenza 96 minuti, da maggio 1996 «until now» (2008) (§2, p. L116).
- Da oltre 2000 regioni attive: **715 BMR** emersi entro 30° dal meridiano centrale e fuori da regioni già esistenti.
- Proiezione di Postels; tilt e separazione dai baricentri delle polarità.
- Crescita del flusso totale (di solito 2–3 giorni) divisa in **5 intervalli**; statistiche per intervallo e per l'intera
  emersione.

## 4. Metodo ed equazioni chiave (numerate come nel testo)

Nessuna equazione. Fit lineare del tilt contro sin(latitudine) con segno (rette in Fig. 2, pendenza negativa: tilt positivo a Sud). L'introduzione annuncia anche lo studio del «emergence rate»
(p. L116), ma **nessun risultato sul tasso di emersione** è mostrato.

## 5. Risultati numerici (con incertezze e posizione)

- **Esempio NOAA 8167** (Fig. 1, p. L116): emersa a ≈ 26° Sud; flusso al massimo entro 2 giorni; tilt con variazioni rapide
  all'inizio, massimo ≈ 15°, poi stabile a ≈ 7°–8°; separazione crescente anche dopo il massimo del flusso (fino a ≈ 5°,
  lettura grafica).
- **Fig. 2 (p. L117), valori stampati nei pannelli:** inizio emersione: tilt medio −0,57°, varianza 1110 (deviazione
  standard ≈ 33° [nostro calcolo]); metà: 5,80°, varianza 455 (≈ 21°); fine: 5,60°, varianza 309 (≈ 18°). Nessuna
  incertezza sulla media; N non stampato (≈ 715).
- Testo (p. L116): all'inizio tilt casuale con media ≈ 0; a metà «clearly follows Joy's law», media ≈ 6°; alla fine la
  dipendenza di Joy è più marcata perché diminuisce la varianza attorno alla retta in sin λ.
- **Fig. 3:** nessuna correlazione significativa fra tilt e flusso totale a fine emersione (flussi ≈ 10²¹–3 × 10²² Mx,
  lettura grafica; nessun coefficiente).
- Conclusione: il tilt diventa statisticamente significativo durante l'emersione, quindi si forma sotto la superficie;
  nessuna dipendenza dal flusso; nessun rilassamento verso E–O (pp. L116–L117).

## 6. Limiti dichiarati dagli autori (con citazione breve e pagina)

Nessun limite esplicito. Gli autori ricordano che la legge di Joy «holds only statistically» e che il tilt delle singole
regioni varia molto (p. L116).

## 7. Per la seconda formula dell'eq. (8)

- **Isola Ṫ a T fissato?** No. Il «tasso» qui è la crescita del flusso del singolo bipolo (giorni), non la variazione
  dell'attività emisferica (mesi–anni). Nessuna analisi per fase del ciclo.
- **Comparabilità con il test HMI:** grandezza vicina (tilt magnetico LOS), ma scala temporale di ore–giorni e campione MDI
  del ciclo 23. Rilevante per l'età della regione: un tilt misurato troppo presto (inizio emersione) è casuale e con
  dispersione ≈ 33°; da metà emersione in poi la media è stabile (≈ 5,6°–5,8°).
- **Limite numerico salita–declino a latitudine fissata:** non ricavabile (nessuna analisi per fase).
- **Uso possibile:** interpretazione e controllo di qualità. Motiva il controllo dell'età (o lo stadio di emersione) nel
  fit: se nelle fasi di Ṫ grande cambiasse la frazione di regioni misurate in emersione, ε cambierebbe senza effetto fisico.

## 8. Che cosa non dicono o lasciano ambiguo

- N per pannello, incertezze sulle medie e test di significatività non sono dati.
- Il «tasso di emersione» è annunciato ma non analizzato.
- La convenzione di segno non è scritta. Le rette di Fig. 2 sono antisimmetriche in sin λ (tilt positivo a Sud, negativo a
  Nord), ma le medie stampate (≈ 5,6°–5,8°) sono positive: non è detto come sia calcolata la «mean tilt» (forse con segno
  corretto per emisfero). Ambiguo.
- Nessuna selezione o analisi per ciclo, fase o emisfero.

## 9. Verifica di ciò che i nostri documenti di oggi dicono di questo lavoro

- `docs/EQ8_LITERATURE_RATE_DEPENDENCE_20261214.md:285–286` — «Su 715 bipoli seguiti nei primi giorni la legge di Joy si
  stabilisce durante la crescita del flusso. È la velocità del singolo bipolo, non il Ṫ emisferico; motiva il controllo
  dell'età nel fit.» **CORRETTA** (§2, p. L116; Fig. 2). Precisazione utile: «a metà emersione (media ≈ 6°, dispersione
  da ≈ 33° a ≈ 21°)»; manca il riferimento completo (ApJ 688, L115; DOI 10.1086/595619).
- `docs/EQ8_BL_LITERATURE_AND_NEXT_TEST.md`: nessuna citazione.
