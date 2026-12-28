# Decisioni per Gianluca — sessione autonoma P11 (27/12/2026)

Ogni voce: data, passo, domanda, opzioni, raccomandazione, stato. La sessione prosegue con i passi che non ne dipendono.

## D1 — P11b-3 (pilota), procedura del rumore ridotta per fattibilità (27/12 ~17:45) — INFORMATIVA, nessuna attesa

- **Fatto.** La procedura della rev. 3 di P11b § 6 (in ogni replica: blocchi, stima di G0 e G1 su R1, scelta, ristima) costa
  ~4,5 h per replica MWO: il pilota sarebbe ~1200 volte sopra il tetto di 48 h (`P11B_COSTI.md`).
- **Fatto nella revisione reciproca (protocollo non ancora congelato):** rev. 4 di P11b, testi di Codex (ACCETTO al giro 1 della
  trascrizione): diagnosi osservata P11b-2 invariata; nel pilota ristima REML del rumore per replica sull'intero C2 (covarianza esatta
  in forma chiusa) con la famiglia scelta sul dato; bande con i parametri dei blocchi osservati fissi; scelta per blocchi replicata
  solo come controllo descrittivo su 32 repliche. Codex: rientra nella revisione reciproca; **serve una decisione di Gianluca solo se
  si estende la riduzione alla procedura definitiva di P11c–d**.
- **Conseguenza dichiarata:** la calibrazione tratta come fissa la famiglia di rumore scelta sul dato e non misura il livello
  dell'intera procedura adattiva (dichiarato nel protocollo).
- **Possibile domanda futura (P11c):** se anche P11c («scelta e ristima del rumore in ogni replica», COMPITO) risulta impraticabile,
  la sessione scriverà qui le opzioni prima di congelare P11c.

## D2 — P11c, rumore nelle repliche della procedura definitiva (27/12 ~18:00) — DOMANDA APERTA (serve prima di congelare P11c)

- **Domanda.** Il COMPITO chiede per P11c «la scelta e ristima del rumore in ogni replica». La ristima per replica è fattibile
  (C2 a forma chiusa, ~7 s per replica); la **scelta per blocchi** G0/G1 in ogni replica no (~4 min per replica anche in C2 →
  migliaia di ore per ~10⁵ repliche; su R1 ~4,5 h per replica). Codex (`RISPOSTA_CODEX_P11B_COSTI_R1.txt`, punto 3): estendere a
  P11c–d la riduzione di P11b rev. 4 richiede una decisione di Gianluca.
- **Opzioni.**
  - **A (raccomandata):** in P11c ristima REML del rumore in ogni replica con la famiglia (G0 o G1) scelta sul dato in P11b-2,
    più il controllo descrittivo di stabilità della scelta a parametri di blocco fissi; dichiarare che la calibrazione è condizionata
    alla famiglia scelta e non misura il livello dell'intera procedura adattiva; sensibilità con l'altra famiglia sulle stesse repliche
    per le uscite principali (costo ×2 sul solo profilo).
  - **B:** scelta per blocchi in ogni replica su un sottocampione (per esempio 200 repliche per scenario nullo centrale) per stimare
    quanto la scelta adattiva sposta livello e copertura; il resto come A. Costo aggiuntivo stimato ~10–15 h.
  - **C:** rumore fisso alla stima osservata (plug-in, come P10b/A): costo minimo, ma niente incertezza di stima del rumore
    (Codex lo respinge come calibrazione primaria).
- **Raccomandazione di Claude:** A (eventualmente A + B se il tempo macchina lo consente). La sessione prepara P11c in forma A con la
  variante B come opzione e attende la risposta prima del congelamento.

### D2 — DECISIONE DI GIANLUCA (28/12/2026 10:15): **opzione A**
Ristima REML del rumore in ogni replica di P11c con la famiglia (G0 o G1) scelta sul dato in P11b-2, controllo descrittivo di
stabilità della scelta a parametri di blocco fissi, sensibilità con l'altra famiglia sulle uscite principali; calibrazione
dichiarata condizionata alla famiglia scelta (non misura il livello dell'intera procedura adattiva). Opzioni B e C non adottate.
