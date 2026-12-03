# Versioni delle mappe sinottiche (3 dicembre 2026, Claude) — controllo richiesto dall'utente per le previsioni retrospettive

Sola lettura delle intestazioni FITS (DATE = data di produzione, T_STOP = fine della rotazione). Nessun dato modificato.

- Copie locali DRMS `hmi.synoptic_mr_polfil_720s`, CR 2097–2312 (216): ritardo DATE − T_STOP da 5 a 2774 giorni,
  mediana 388. Le mappe sono rigenerate a blocchi circa ogni sei mesi (aprile e ottobre) per circa un anno dopo la
  rotazione; delle CR 2097–2187, 88 copie riportano gennaio 2018 e 2179–2181 marzo 2018. Le ultime quattro copie DRMS
  locali (CR 2309–2312) sono state prodotte con un ritardo di circa 5–6 giorni.
- MDI `mdi.synoptic_mr_polfil_96m`, CR 1909–2104 (193 copie, CR 1938–1940 mancanti): tutte prodotte ad agosto 2018.
- Directory statica JSOC (jsoc1.stanford.edu/data/hmi/synoptic, intestazioni lette con richiesta parziale):
  CR 2100 e 2150 → 2018-01-19; 2200 → 2018-11-05; 2250 → 2022-10-21; 2280 → 2024-04-15 (60 d); 2295 → 2025-04-04 (6 d);
  2302 → 2025-10-12 (6 d). La directory statica conserva versioni più vecchie di DRMS per le CR recenti, ma non la
  prima emissione per tutte: non esiste un archivio completo "come emesso".
- Conseguenza per le previsioni retrospettive (punto 2 di Codex): il riempimento polare delle polfil usa osservazioni
  successive fino a circa un anno. Le origini non possono usare le polfil archiviate senza fuga di informazione.
  Opzioni: mappe Mr non riempite + riempimento polare nostro con soli dati passati, oppure solo latitudini osservate.
  Da verificare: se anche le Mr non riempite sono state rigenerate (ricalibrazione, non riempimento).
- B2 non cambia: CR 2308 era già stata controllata sulla versione statica a 5 giorni (controlli a posteriori).

Revisione Codex (3 dicembre sera): conteggi confermati. DATE indica la produzione di quella copia, T_STOP la fine della
rotazione; l'inventario mostra versioni e date di produzione, mentre la profondità temporale dei dati usati dal
riempimento va documentata dal metodo del prodotto. Disegno concordato per le previsioni retrospettive: Mr + riempimento
polare con soli dati disponibili all'origine (primario), pixel osservati su supporto comune (sensibilità), manifest per
origine (data, versione, SHA, input del riempimento), stesso cutoff e bersaglio per tutti i concorrenti; verificare la
provenienza delle Mr; se la loro disponibilità storica resta indimostrata, chiamarla ricostruzione retrospettiva.
