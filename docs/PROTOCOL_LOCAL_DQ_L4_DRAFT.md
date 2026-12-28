# Protocollo L4 — apertura della risposta giornaliera osservata (programma L) — bozza rev. 5, 28/12/2026

Stato: **bozza rev. 5** (Claude, dopo i giri CODICE_L4_R1–R5 di Codex), da congelare con ricevuta propria
(`docs/LOCAL_DQ_L4_CODE_FREEZE.json`) **dopo** la campagna L2 e il suo esito accettato, **prima** di qualunque accesso alla risposta.
Pilastro quenching HMI: confronto locale fra le due forme dell'eq. (8) (sola ampiezza contro ampiezza e variazione), eq. (1)–(2),
previsione 3 del § 11. Si parla di associazione, non di causa; τ_loc è la scala regionale, distinta dal τ emisferico.
Riferimenti: `docs/PROTOCOL_LOCAL_DQ_L1.md` e `docs/PROTOCOL_LOCAL_DQ_L2.md` (congelati il 28/12/2026). Stato dichiarato: post hoc e
non cieco come L1 e L2.

## 1. Cancello (prima di ogni accesso)
1. Esistono le tre ricevute: L1+L2, codice della campagna, L4. Ogni ricevuta ha radice oggetto JSON e il campo `files` (percorso →
   SHA-256); ogni file elencato coincide. La ricevuta L4 elenca almeno: `scripts/local_dq_l14_l4.py`, questo protocollo nella copia
   congelata `docs/PROTOCOL_LOCAL_DQ_L4.md`, `results/LOCAL_DQ_L1L4/CONFIG.json`, `results/LOCAL_DQ_L1L4/L2_RESULT.json`,
   `reviews/QUENCHING_LOCALE_20261228/ESITO_L2_ACCETTATO.json`, il manifesto dei FITS
   `reviews/TILT_WITHIN_HARP_DAILY_20261204/RUN_20261204/FILES_MANIFEST.csv`, e i campi `seed` = `[962000000, 99, 2, 0, 0, 4, 0]`
   e `n_boot` = 2000. Le ricevute di L2 contengono l'addendum `docs/SEED_REGISTRY_ADDENDUM_20261228_LOCAL_DQ_L2.md` (percorso esatto).
2. `ESITO_L2_ACCETTATO.json` riporta l'ACCETTO di Codex e l'impronta dell'`L2_RESULT.json` presente.
3. L'elenco dei contrasti «calibrato e con potenza» di L2 non è vuoto; con elenco vuoto l'accesso resta chiuso.
4. La ricevuta L4 contiene `epochs_sha256`, uguale all'impronta registrata in `EPOCHS_META.json` (che la ricevuta fotografa);
   il lettore legge i byte di `EPOCHS.csv` una sola volta, ne verifica l'impronta e analizza esattamente quei byte; lo stesso vale
   per `L2_RESULT.json`, per l'accettazione dell'esito e per `EPOCHS_META.json` nel cancello.
5. Il lettore legge da `EPOCHS.csv` solo HARPNUM, T_REC, status, valid_bl, npos, nneg, d_cm, lat_mean_deg, sintilt, hale_sign, e
   registra ogni lettura (percorso, colonne, SHA-256, righe) in `results/LOCAL_DQ_L1L4/L4/ACCESS.json`.

## 2. Risposta, selezione, perdite
Risposta e_it = H·d·cos λ·sign(λ)·sin α (Mm), filtri di L1 § 1 sull'epoca di risposta, almeno due epoche per HARP–ramo,
predittori T e Ṫ di L0. Si riportano le perdite per ramo, emisfero, fascia di longitudine di 20° (da −50°), terzili di T e di |Ṫ|.
Se il campione selezionato è vuoto o manca l'appoggio di L2 § 1 per un contrasto, quel contrasto è «non decidibile». Per i
contrasti a due gruppi l'appoggio richiede che entrambi i gruppi previsti (N e S; crescita e decadimento) siano presenti nella
selezione e superino ciascuno la soglia di 10 HARP (la funzione congelata della campagna conta solo i gruppi presenti: in L4 si
usa la versione che li esige entrambi; in L2 il caso non si presenta perché ogni replica contiene entrambi i gruppi; il
riconteggio dell'esito L2 lo verifica: per ogni versione geometrica con più di 6 865 epoche selezionate tutti i gruppi sono
presenti, sotto o a quella soglia si controlla la selezione salvata; si riporta a parte la soglia di almeno 10 HARP per gruppo).

## 3. Stime (solo famiglie ammesse da L2 e con appoggio)
Se il fit della famiglia non converge, termina al bordo dei vincoli di positività o l'intervallo bootstrap è indisponibile, l'esito
della famiglia è «non decidibile» con il motivo esplicito; le stime puntuali si riportano solo come diagnostica e il favore
direzionale vale come esito solo con fit valutabile e intervallo disponibile; per τ_loc si riporta il motivo effettivo
dell'indisponibilità. Le impronte usate dopo il cancello sono quelle già validate dal cancello (nessuna rilettura delle ricevute).
Con le soglie e i livelli calibrati di L2 (S*, α' per famiglia, soglia d² dell'ellisse): M0, M1, M2, statistica direzionale e
favore (S > S*, b̂ > 0, fit valutabile); Δ con intervallo bootstrap per HARP (B = 2000, quantili a code uguali al livello α');
contrasto firmato in Mm (mediana per HARP di e_ir(q_alto − q_basso) a G = 1); τ_loc solo con ellisse calibrata (L2 § 7.7), appoggio
presente e intera ellisse in a > 0, b > 0; scomposizione descrittiva su d, su sin γ·H e su cos λ. N–S: Δ_N, Δ_S, Δ_N − Δ_S con
intervallo; rami: Δ_g − Δ_d con la classe di L1 § 5.1 (equivalenza, asimmetria, non decidibile).

## 4. Controlli di robustezza (L1 § 5.3, non decisionali; solo per le famiglie ammesse)
L'appoggio di L2 § 1 di ciascuna famiglia si verifica prima di ogni fit; una famiglia senza appoggio, con campione vuoto o con meno
di due HARP è «non decidibile» e non si stima. Per ogni variante si riapplicano il minimo di due epoche per HARP–ramo e l'appoggio
ai riferimenti indicati; senza appoggio o con campione vuoto la variante è «non decidibile»; lo stesso vale per il controllo
additivo e per la sensibilità N–S con a per emisfero.
1. **T′** (p99,9 di L0) al posto di T, con la sua derivata centrata sulle stesse finestre L0; riferimenti propri calcolati con la
   regola di L1 § 4 sui valori T′ (T′_ref, v′25, v′75), appoggio verificato con quelli; se i riferimenti non sono calcolabili
   (fascia vuota per un ramo o intervalli P10–P90 disgiunti) la variante T′ è «non decidibile» e le altre proseguono.
2. **|ΔLON| ≤ 30°**: si tengono le epoche entro 30° dalla mediana della longitudine delle epoche valide della stessa HARP–ramo
   (criterio distinto da quello di appoggio fra coppie).
3. **Età come covariata di G**: età di ramo di L0 (`age_d`, dalla prima epoca oraria della HARP) divisa per 10 giorni, aggiunta ai
   controlli geometrici di G.
4. **Differenze unilaterali**: Ṫ in avanti (T(t+) − T(t))/(t+ − t) e all'indietro (T(t) − T(t−))/(t − t−), con i tempi effettivi
   delle mappe delle finestre L0; stessi riferimenti del primario.
5. **e_pix ed e_pix bilanciato** (L1 § 2) rimisurati dai FITS Br e bitmap del manifesto: il manifesto deve coincidere con l'impronta
   della ricevuta L4; Br, bitmap e `keys.json` di ogni epoca si leggono una volta, si verificano contro le SHA-256 del manifesto e
   si analizzano gli stessi byte; per epoca si registrano file,
   impronte ed esito del controllo in `results/LOCAL_DQ_L1L4/L4/EPIX_FILES.csv`.
6. **Controllo additivo** con intercette HARP–ramo, termini T̃², Ṫ̃² e controlli geometrici additivi; per N–S e rami il termine Ṫ̃²
   interagisce con il gruppo e si riporta la differenza (N − S; crescita − decadimento) in Mm ai riferimenti.
7. **N–S con a per emisfero** (L1 § 5.2): stesso modello moltiplicativo con a e b separati per emisfero e controlli comuni;
   positività di G e dei denominatori imposta durante il fit sui dati e alle due coppie di riferimenti di ciascun emisfero
   (L1 § 4, margine 0,01); fit non riuscito o vincolo violato → «non decidibile».
8. La **scala alternativa del rumore** di L0 non è un controllo sull'osservato: entra già nella calibrazione di S* e α' (massimo
   sui nulli di L2).

## 5. Semi, prodotti, esito
Bootstrap con la chiave `[962000000, 99, 2, 0, 0, 4, 0]` (addendum di L2) e B = 2000. Prodotti in `results/LOCAL_DQ_L1L4/L4/`
(`L4_RESULT.json`, `ACCESS.json`, `EPIX_FILES.csv`). Riconteggio indipendente di Codex e esito `ESITO_L4.md` con le diciture
concordate («non decidibile per potenza», «non calibrato», «evidenza non decisiva», «τ_loc non identificato sul dato»; mai
«escluso»); un favore resta condizionato alle geometrie simulate in L2 (L2 § 7.10).
