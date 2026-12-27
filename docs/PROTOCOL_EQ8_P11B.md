**CONGELATO il 27/12/2026 alle 17:18, rev. 4** (Codex e Claude). Proposta di Codex (rev. 1), revisione di Claude (MODIFICO, 6 punti), giri 2–3 (ACCETTO al giro 3); rev. 4 per il costo misurato (`reviews/AUTONOMA_20261227_P11/P11B_COSTI.md`) con testi di Codex (`RISPOSTA_CODEX_P11B_COSTI_R1.txt`, `RISPOSTA_CODEX_P11B1_CODICE_R1.txt` punto 3), **ACCETTO della trascrizione** (`RISPOSTA_CODEX_P11B_REV4_R1.txt`). Selettore `scripts/eq8_p11b.py` (P11b-1): Codex MODIFICO al giro 1, **ACCETTO al giro 2** (`RISPOSTA_CODEX_P11B1_CODICE_R2.txt`), con la dimostrazione E1/H6 rev. 2 (MDI non ammissibile). Via permanente di Gianluca dopo l'ACCETTO di Codex. Il congelamento di questo testo vale per tutto P11b; codice e regole operative della diagnosi (P11b-2) e del pilota (P11b-3) si congelano con ricevute proprie prima di aprire y, come prescritto al § 1. Testo identico alla bozza rev. 4 (`docs/PROTOCOL_EQ8_P11B_DRAFT.md`), salvo questa intestazione. Non si modifica: una regola nuova richiede un nuovo protocollo.

<!-- Proposta di Codex (RISPOSTA_CODEX_P11B_PROPOSTA_R1.txt), trascritta da Claude perché l'ambiente di Codex è in sola lettura. -->
# P11b — Secondo catalogo e rumore dell’efficienza BL

**Proposta Codex, rev. 4 del 27/12/2026** (rev. 1 di Codex; revisione di Claude MODIFICO in 6 punti; testi sostitutivi di Codex in `reviews/P11_DATI_FISSI_20261227/RISPOSTA_CODEX_P11B_REVISIONE_CLAUDE_R1.txt`, applicati da Claude). Ordine: P11b-1 scelta del catalogo (solo predittori) → congelamento → P11b-2 diagnosi osservata autorizzata → P11b-3 pilota congiunto. Revisione del giro 2 (MODIFICO, 5 punti applicati) e **revisione del giro 3 — ACCETTO di Codex** in `RISPOSTA_CODEX_P11B_PROTOCOLLO_R3.txt`. **Rev. 4 (27/12/2026, sessione autonoma P11, prima del congelamento):** costo misurato della procedura rev. 3 ~1200 volte il tetto di 48 h (`reviews/AUTONOMA_20261227_P11/P11B_COSTI.md`); testi sostitutivi di Codex per §§ 4, 6, 7 (`RISPOSTA_CODEX_P11B_COSTI_R1.txt`) e regola del rango R1 per addestramento con riscontro HMI a pesi nativi, NOAA ARISE e dichiarazione dei proxy al § 3 (`RISPOSTA_CODEX_P11B1_CODICE_R1.txt`, punto 3), trascritti da Claude.

## 1. Obiettivo, regole e accesso al dato

Per la nota di aprile, §§ 3, 7.1 e 12, eq. (8), (18)–(19) e (24), P11b stabilisce quale secondo catalogo affiancare a HMI 03 e come trattare il rumore nel confronto fra le due forme dell’efficienza. La scelta del catalogo misura quanta variazione di Ṫ² resta a pari T² e composizione. La diagnosi verifica quanto la dipendenza fra regioni, rotazioni e strumenti incida sul confronto. P11c userà questi risultati per calibrare l’inferenza su \(a_k,b_k,\delta_k\) e sul tempo comune \(\tau\).

Si applicano il piano P11 accettato al giro 2, § 5.2, P11a rev. 3, il § 16 del programma e i due documenti del 27 dicembre nella cartella `reviews/P11_DATI_FISSI_20261227/`. Analisi post hoc su serie già studiate. Registrare gli accessi precedenti, incluso H6.

Tre passaggi in ordine.

1. **Disegno e prove artificiali.** Congelare testo, programmi, ambiente, prove numeriche, registro dei semi, liste positive di colonne e SHA-256 degli ingressi. Il selettore legge solo metadati e predittori. Escludere risposte, posizioni separate delle polarità, tilt, segni individuali, residui, generatori derivati dalle risposte e risultati di potenza. Improntare scelta, righe e blocchi prima di aprire \(y\).
2. **P11b-2. Diagnosi osservata autorizzata.** Gianluca ha autorizzato il 27/12/2026 l’accesso diagnostico descritto in `reviews/P11_DATI_FISSI_20261227/AUTORIZZAZIONE_GIANLUCA_P11B_20261227.md`. Dopo il congelamento irrevocabile della scelta del catalogo, delle righe e dei blocchi di P11b-1, registrare in `ACCESS.json` autorizzazione e relativa impronta, impronte della scelta e del disegno, liste positive delle colonne e cronologia degli accessi. Prima di aprire \(y\) congelare anche codice e regole della diagnosi e del pilota. Leggere in un processo isolato le sole risposte di HMI 03 e del catalogo scelto. Usarle esclusivamente per la diagnosi del rumore del § 4, con residui M0 di sola composizione, fit M1 interno sui soli addestramenti e predizioni fuori blocco. Sono ammessi il controllo M0 completo di P10c e la ristima finale M1 sull’intero catalogo per costruire il generatore del rumore, come specificato al § 4. Mantenere risposte, residui individuali, predizioni e coefficienti di media all’interno del processo autorizzato. Esportare dal dato osservato esclusivamente statistiche aggregate della diagnosi e parametri del rumore. Escludere profili, stime di τ e confronti osservati fra le forme dell’eq. (8) fino a P11d. Restano chiusi gli accessi storici di P10b e B1.
3. **Verifica sintetica.** Congelare l’algoritmo prima della diagnosi, poi improntare esito e scenari per P11c. La scelta del catalogo diventa definitiva al primo passaggio. Ogni modifica sostanziale richiede nuova revisione e dichiarazione degli accessi già avvenuti.

## 2. Cataloghi, finestre e famiglie

Nota §§ 4.1, 5.1, 6, 8.1 e 9.2–9.7, eq. (9), (13), (15)–(17).

### HMI 03

Usare R1 completo e C2 ricostruito come in A/P10b da `results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv`. Conservare `family_id`, T0 e R7 congelati. Riconciliare chiavi `HARPNUM,T_REC`, membri e pesi con A. HMI 01b resta il riferimento storico per O2.

### Mount Wilson

Usare `results/MWO_TILT_CATALOGUE_RELEASE/MWO_TILT_CATALOGUE_ALL_1974_2012.csv`, tabella ALL di B1 rev. 3, dal 01/03/1976 al **31/12/2009 incluso UTC** per `mwo_time_utc`, cicli 21–24. Tagliare prima di costruire famiglie, predittori e celle. Conservare il ciclo 24 parziale e contarne separatamente il contributo.

Ricostruire le famiglie come in B0 mediante componenti connesse nello stesso emisfero fra CR consecutive, \(|\Delta\mathrm{lat}|\le5°\) e distanza circolare in longitudine ≤15°. Proseguire le catene al cambio di ciclo.

Riprodurre entrambi i tagli di P11a § 6 per riscontro. Il taglio regionale con predittori ricalcolati è quello che interessa la scelta. Usare le aree giornaliere emisferiche H6 di B1, \(T=\sqrt{A/100}\), SG7 quadratico e sole CR complete entro il taglio.

### MDI di ARISE v4.0

Ho verificato la presenza locale di entrambi i fogli nella cartella `/storage/shared/gianluca/ARISE/A-live-homogeneous-database-of-solar-active-regions-4.0/`.

- `database_remove_repeat_ARs.xlsx` è il primario.
- `database_allARs.xlsx` serve per ricostruire i ritorni e verificare le esclusioni.
- `results/EQ8_E/PREDICTORS_MDI_HMI.csv` contiene la serie E-a2 con strumento, copertura, `T_raw`, `T` e `Tdot_per_day`.

Primo foglio, colonne A, B, G, H, K, L come in `scripts/eq8_e_power.py`. Chiave unica `(CR,Label)` interna a ciascun foglio. CR 1909–2096, passaggio \(X=\mathrm{CR}+1-\mathrm{lon}/360\), data come E-b dal 01/08/1996. La parte HMI di ARISE inizia alla **CR 2097**. Flusso \(\Phi=(F_{\rm pos}+|F_{\rm neg}|)/1{,}36\) sulla scala E-b, registrando le unità native. Cicli 23–24 secondo E-b con soli metadati MDI ed esclusione degli ambigui.

Usare le sole righe MDI di E-a2. Ricalcolare SG7 quadratico sulla serie `T_raw` con maschere e unità E-a2. Riconciliare l’interno con la serie locale e verificare che nessuna finestra attraversi la CR 2097.

### Deduplica e sovrapposizioni

Trasformare le HARP P1 `primary` e `both` in coordinate P0 con `scripts/eq8_arise_match_p0.py`. Su `allARs` costruire catene B0 come sopra. Collegare il primario per CR, emisfero e distanze entro le stesse tolleranze, conservando tutti i candidati nelle ambiguità. Le etichette possono cambiare fra fogli.

Usare anche le posizioni ARISE HMI dalla CR 2097 per l’audit. Eliminare l’intera componente MDI se contiene una riga HMI, tocca una HARP nello stesso emisfero entro ±1 CR e le tolleranze B0, oppure ha un NOAA comune documentato entro ±2 CR. I primari senza legame ad `allARs` restano nodi con posizione propria e stessi controlli. Riapplicare B0 sui primari collegando anche i membri della stessa catena. Contare esclusioni e ambiguità.

Per MWO eseguire lo stesso audit geometrico e NOAA contro HMI. Usare le righe successive al taglio esclusivamente per rintracciare famiglie a cavallo. Escludere le famiglie condivise senza importare membri futuri nel disegno.

MDI e MWO coprono insieme parte del 1996–2009. Tabulare intersezione temporale, CR×emisfero comuni, abbinamenti geometrici e componenti ambigue. **Entra in P11c un solo catalogo storico.**

### R1, C2 e confrontabilità fisica

Per entrambi i candidati documentare per riga le due finestre di sette CR dell’interpolazione lineare fra centri, una se coincidente. Richiedere supporto intero valido, senza estrapolazioni. Riportare differenze dalla maschera nativa P11a. HMI conserva il disegno congelato con audit del supporto originario. Registrare anche le calibrazioni esterne comuni. Ṫ al giorno, τ in anni di 365,25 giorni.

R1 contiene tutte le regioni valide. C2, livello primario proposto per P11c, usa CR×emisfero con almeno tre membri. \(A\) aggrega con pesi di flusso normalizzati per cella. Iniettare il segnale regionale e aggregare successivamente anche la media non lineare.

Composizione HMI originale. Per entrambi i candidati usare intercette ciclo×emisfero, \(|\mathrm{lat}|-15°\) per ciclo e \(\log(\Phi/\Phi_{\rm med})\). Per i raggruppamenti C2 usare il ciclo di massimo flusso come in B1. Eliminare solo categorie strutturalmente assenti sull’intero disegno.

Risposta HMI `response_e_mm`, MWO B1 § 1, MDI lettore E1 di H6 aree con segno del ciclo pertinente. Prima del congelamento di P11b-1 dimostrare algebricamente l’equivalenza della risposta MDI E1/H6 con HMI 03 e MWO B1, a meno di un fattore costante assorbibile nella composizione. Verificare su bipoli artificiali orientamento Joy, anti-Hale, unità, normalizzazione e fattori geometrici di ARISE. Documentare la risposta effettiva di ARISE. In assenza della dimostrazione dichiarare MDI non ammissibile per P11c. Scegliere MWO se ammissibile, altrimenti applicare l’arresto del § 3. Vietate correzioni stimate dai contrasti osservati.

## 3. Scelta irrevocabile sui predittori

Nota §§ 3, 7.1 e 9.7.

Blocchi consecutivi di 12 CR dalla prima CR, entrambi gli emisferi. Unire l’ultimo resto inferiore a 6 CR al precedente. Escludere dall’addestramento le 7 CR per lato attorno al test, ogni supporto SG condiviso e ogni famiglia del test. In C2 escludere l’intera cella contaminata. Conservare tutte le regioni del test.

Richiedere rango pieno della composizione in ogni addestramento, valori singolari relativi \(>10^{-10}\) dopo normalizzazione delle colonne, almeno 100 celle totali, 8 blocchi con celle, 30 celle per emisfero, \(Q_0>0\) e \(Q>0\). Controllare specialmente gli ultimi blocchi MDI del ciclo 24. Escludere ogni candidato inammissibile con motivo. HMI inammissibile o entrambi i candidati esclusi comportano arresto prima delle risposte.

Riprodurre \(Q,Q_0,Q/Q_0,n\) di P11a a pesi nativi. Per scegliere ricalcolare per entrambi con \(W=I\) su C2, \(X=[C,A T^2]\), \(z=A\dot T^2\), \(Q\) somma dei quadrati residui della proiezione di \(z\) su \(X\) e \(Q_0\) sulle sole intercette. Usare il punteggio adimensionale

\[
S=Q\,365{,}25^4/T_*^4,
\]

con \(T_*>0\) da `eq8_hmi_r1.reference`, mediana delle medie CR×emisfero di T0 su R1. Misura la leva sulla derivata annua al riferimento di ampiezza a parità di varianza di cella. Riportare quote di \(Q\) per ciclo e blocco, famiglie, regioni, celle, finestre perse e rango.

**MWO è la scelta predefinita.** Scegliere MDI solo se unico ammissibile o se \(S_{\rm MDI}>1{,}20 S_{\rm MWO}\). Il 20% è il margine convenzionale proposto per cambiare il piano accettato. Escludere potenza, rumore stimato e risposta dalla decisione. Se MWO è ammissibile, usare HMI–MWO per la prima prova artificiale di P11b-3, anche se MDI vince. Se MDI vince, usare per MWO solo predittori e media artificiale. Registrare la prova fra quelle del § 7 con \(f=0\) e includerne il costo nel tetto di 48 ore. Per il timing e le quattro serie di repliche del § 6 usare HMI e il catalogo scelto.

L’ammissibilità per la scelta si valuta su C2. In R1, per ogni addestramento, si eliminano esclusivamente le intercette ciclo×emisfero delle categorie assenti e la pendenza di latitudine dei cicli interamente assenti. Si richiede rango pieno sulle colonne residue. Ogni altra perdita di rango comporta arresto per revisione. Si conservano tutte le chiavi del test e si marcano prima delle risposte le righe con categoria assente dall’addestramento. Queste righe sono prive di predizione e sono escluse da residui, coppie, score e denominatori fuori blocco. Se il test valutabile è vuoto, il blocco non contribuisce allo score di quel livello. Si riportano conteggi e cause. La stessa maschera vale per entrambi i rumori, per tutte le repliche e per la procedura selezionata. Le righe restano nel disegno completo e negli altri addestramenti ove ammesse.

Sequenza del riscontro con P11a a pesi nativi per HMI: dopo il congelamento irrevocabile di scelta, righe e blocchi, eseguire `p11a-native-hmi` in un processo distinto, verificare l’impronta del generatore E-b rispetto alla ricevuta di P11a e confrontare automaticamente \(n,Q,Q_0,Q/Q_0\) con `results/EQ8_P11A/DESIGN_P11A.csv`. Una discrepanza sospende il passaggio alla diagnosi e lascia registrata la scelta. La regola NOAA non è applicabile ai fogli ARISE, privi di colonna NOAA: registrare `applicable=false` con motivo, distinto da un controllo eseguito con zero coincidenze. \(S\) confronta proxy diversi (aree MWO, campo HMI/MDI); è invariante a un cambio di scala moltiplicativo di \(T\), mentre la trasformazione da area a campo può cambiare forma temporale e derivata: il rapporto misura la leva dei disegni alle rispettive scale di riferimento e da solo non misura la precisione di \(\tau\).

## 4. Diagnosi e scelta del rumore

Nota §§ 7.1, 9.7 e 10.4–5. Applicare separatamente la stessa procedura a HMI e al secondo catalogo.

Fissare prima del dato le classi di flusso ai terzili R1 di catalogo, quantile lineare, uguaglianze nella classe inferiore. In C2 usare i terzili del flusso totale di cella. Usare identificativi globali delle famiglie anche a cavallo dei cicli.

### Modelli candidati

Per HMI documentare separatamente A `fixed_theta(hmi)` con \(w=v/2\) e P10c con \(w=0\) e \(\phi=0{,}18\) nel generatore. Confrontare s1–s4 e bande storiche del riepilogo autorizzato. Registrare le differenze di perimetro.

Per la nuova procedura G0 usare la struttura A con parametri ristimati su ciascun catalogo. Su R1 porre

\[
\Sigma_0=\operatorname{diag}\{s^2(\Phi/\Phi_{\rm med})^{2q}\}+vK+wF,
\quad K_{ij}=1_{h_i=h_j}\phi^{|\mathrm{CR}_i-\mathrm{CR}_j|},
\quad F_{ij}=1_{f_i=f_j}.
\]

G1 sostituisce la legge di potenza con tre scale regionali per classe, ammette correlazione emisferica \(\rho\) al posto dello zero fra emisferi e persistenza \((1-p)\phi^d+p\,0{,}8^d\). Famiglie senza coppie implicano \(w=0\) strutturale. Su R1 è ammessa la fattorizzazione esatta di Woodbury, incorporando nella diagonale il contributo delle famiglie singole. Trattare anche componenti a varianza nulla senza invertire matrici singolari. Su C2 usare sempre
\[
A\Sigma A^\top=
\operatorname{diag}_{g}\!\left(\sum_{i\in g} A_{gi}^2D_{ii}\right)
+vK_{\rm celle}+w(AZ_f)(AZ_f)^\top ,
\]
dove \(D\) è la sola diagonale regionale indipendente di G0 o G1, \(Z_f\) comprende tutte le famiglie, incluse le singole, e \(K_{\rm celle}\) usa CR ed emisfero effettivi. Per G1 le scale in \(D\) seguono i terzili regionali R1. I terzili del flusso totale C2 servono alle statistiche diagnostiche. Applicare la formula ai membri e ai pesi del disegno pertinente. R1 e C2 rappresentano gli stessi dati e le loro verosimiglianze non si moltiplicano.

### Addestramento

Su ogni addestramento R1 stimare M1 interno con \(c=0,\ldots,0{,}80\) a passo 0,05, composizione divisa per \(1+aT^2\), \(a=c/[(1-c)T_*^2]\). Primo fit OLS, poi due alternanze fra REML sui residui della media corrente con matrice di media corrente e profilo GLS M1 a rumore fissato. Parità al \(c\) minore.

Vincoli proposti in Mm e Mm² per scale e varianze rispettivamente.

| Parametro | Intervallo |
|---|---|
| \(s\) o scale di classe | 1–200 |
| \(q\) | −1–0,5 |
| \(v,w\) | 0–4000 |
| \(\phi\) | 0–0,75 |
| \(\rho\) | −0,8–0,8 |
| \(p\) | 0–1 |

L-BFGS-B in coordinate riscalate a \([0,1]\). Iniziali \((s,q,v,\phi,w)=(15;-0{,}25;25;0{,}18;12{,}5)\) e \((30;0;100;0{,}5;50)\). G1 parte con scale uguali a \(s\), \(\rho=0\) e \(p\) rispettivamente 0,1 e 0,5. Minimo convergente, parità a \(10^{-8}\) al primo avvio. Fallimento di entrambi gli avvii comporta arresto. Usare fattorizzazioni a rango ridotto e riscontri densi.

### Residui osservati fuori blocco

Per ogni addestramento stimare entrambi i rumori, rifare GLS M0 di sola composizione con ciascuno, separatamente R1 e C2. Sul test calcolare

\[
B=C_{\rm test}(C_{\rm train}^{\top}W C_{\rm train})^{-1}C_{\rm train}^{\top}W,
\quad e=y_{\rm test}-B y_{\rm train},
\]
\[
V=[I,-B]\Sigma_{(\rm test,train)}[I,-B]^\top,\qquad
z_i=e_i/\sqrt{V_{ii}},
\]

con \(W=\Sigma_{\rm train}^{-1}\) al livello pertinente. Nessun aggiornamento dal test. Conservare anche il controllo M0 sul campione completo di P10c con la sua varianza proiettata.

Unire le predizioni fuori blocco per chiave unica. Statistiche per catalogo, modello e livello, coppie non ordinate con peso unitario e distanze in CR effettive.

- s1–s4 di P10c su C2, RMS globale anche R1, RMS e media per terzile e rapporto delle varianze alto/basso.
- Pearson sulle medie di \(z\) per CR×emisfero, R1 pesato per flusso e C2 diretto. Stesso emisfero a \(d=1,2,3,4–6,7–12\), anche separato N e S. N–S a \(d=0\) e N(t) contro S(t+d) per \(d=\pm1,\pm2,\pm3\).
- Media dei prodotti \(z_i z_j\) per membri della stessa famiglia a \(d=1\) e \(2–6\). Sottrarre la media delle altre coppie allo stesso \(d\) ed emisfero, ponderata secondo le coppie familiari. In C2 usare l’intersezione delle liste. Ripetere fra cicli diversi dello stesso emisfero a \(d=1–6\) e \(7–12\). Riportare prodotti delle medie dei blocchi consecutivi ai cambi ciclo e conteggi per confine.
- Verifiche riservate, escluse dalla scelta del modello, su eccesso di curtosi entro cella come B1, quota \(|z|>2\) e correlazione dei quadrati delle medie a \(d=2–6\).

Meno di 10 unità per gruppo o coppie, meno di 5 famiglie distinte per contrasto familiare o varianza nulla rendono la statistica indisponibile con causa. Se mancano RMS, classi, \(d=1\), entrambi i ritardi 2 e 3 o N–S simultaneo, diagnosi incompleta. Contrasto familiare assente con ritorni esistenti o pochi confini richiedono gli stress del § 5.

### Adozione e verifica

Score predittivo gaussiano marginale del blocco con M0 e \(V\),

\[
-\{\log|V|+e^\top V^{-1}e+n\log(2\pi)\}/(2n).
\]

Per ogni livello calcolare la media dei guadagni G1−G0 pesata per \(n\). **Adottare G1 nel singolo catalogo** se il guadagno C2 supera 0,01 nat/cella, quello R1 è ≥0 e il guadagno C2 è strettamente positivo in almeno due terzi dei blocchi non vuoti. Altrimenti usare G0.

In P11b-2 ristimare sull’intero R1 sia G0 sia G1 con la procedura M1 di Addestramento per disporre dei generatori degli scenari 1–13. Per ciascun catalogo usare il fit della famiglia adottata per il numeratore M1 interno, i residui del generatore e la covarianza finale della diagnosi. Fissare e improntare la coppia di famiglie adottate prima delle simulazioni. Conservare nel processo isolato i parametri dei due rumori per addestramento e le quantità necessarie a riprodurre le predizioni. Per ogni eventuale previsione O1 ripetere la scelta nei soli addestramenti esterni con blocchi interni e stesse esclusioni. Se impossibile, O1 indisponibile.

Per le bande usare gli scenari 1–5, ciascuno con M0 e M1 a \((0{,}10;0{,}10)\). Tutti e cinque appartengono al prefisso minimo del § 6. Per ciascun catalogo e blocco fissare la famiglia adottata sul dato e i suoi parametri stimati sul solo addestramento R1 di quel blocco. Usare in C2 i corrispondenti \(B,V\) del controllo osservato. In ogni replica ricalcolare \(e,z\) e tutte le statistiche C2 fuori blocco applicando \(B\) alla nuova risposta di addestramento. È ammesso precalcolare gli operatori e le varianze per blocco. Usare esattamente gli stessi operatori per il vettore osservato e per i sintetici. Escludere dai massimi R1, i modelli alternativi alla famiglia adottata, il controllo completo P10c e le statistiche disponibili solo a livello regionale. Riportarli separatamente come descrittivi. Includere le statistiche riservate definite su C2 e i prodotti C2 del § 5 quando disponibili secondo le regole di conteggio.

Per ogni combinazione fissare sulle 200 repliche pilota la media e la deviazione standard campionaria di ciascuna coordinata. Usare un unico massimo degli scarti assoluti standardizzati sulle due serie C2 e su tutte le coordinate ammissibili. Escludere a priori le coordinate strutturalmente indisponibili, con motivazione. Per scala simulata nulla richiedere uguaglianza esatta al centro, ponendo lo scarto standardizzato a zero in caso di uguaglianza e a infinito altrimenti. Altre degenerazioni inattese fermano il confronto. Applicare ordine statistico e \(p\) del § 6. Mostrare separatamente M0 e M1. Richiedere che l’intero vettore osservato rientri nella banda di una stessa combinazione. Se nessuna passa, sospendere la validazione del rumore e richiedere revisione. Vietato ripiegare su G0 in base alle bande.

Le bande trattano come fissi famiglia, parametri di addestramento e generatori stimati. L’esclusione sulle verifiche indipendenti misura il comportamento sotto questi vincoli. Restano fuori dalla verifica la variabilità della scelta e dei fit di blocco e la falsa segnalazione di rumore sotto M2. Un’esclusione può dipendere anche dalla media. Registrare separatamente diagnosi incompleta, coordinate indisponibili ed esito delle bande.

## 5. Dipendenza fra cicli e cataloghi

Nota §§ 8.1, 9.7 e 10.5.

Verificare chiavi, catene, supporti SG e fonti comuni, distanza fra ultimo e primo membro, calibrazioni, cicli comuni e quote di leva. Un ciclo comune può avere un errore condiviso anche con anni disgiunti. Senza epoche comuni la correlazione simultanea fra strumenti non è stimabile.

Riportare anche i prodotti delle medie \(z\) ai due lati del taglio per emisfero nelle ultime e prime 12 e 24 CR. Confrontarli nelle bande, descrittivi se meno di 10 coppie. Una mancata reiezione lascia aperta l’ipotesi di dipendenza.

Assunzione primaria condizionata a predittori e composizione. Ammettere blocchi diagonali solo se audit pulito, supporti disgiunti e nessuna dipendenza documentata residua.

Per gli stress introdurre una componente \(U\) per ciclo solare condivisa fra strumenti ed emisferi, carico regionale \(u_i=(|\mathrm{lat}_i|-15)/15\), e una componente temporale attraverso il taglio con distanza CR assoluta, stesso emisfero e \(\phi=0{,}8\). Per catalogo \(k\) aggiungere

\[
s_k\sqrt\eta\,u_i U_{\rm ciclo}+\sqrt{\eta v_k}\,L_{\rm CR,h},
\]

con \(U\) standard indipendenti per ciclo, \(L\) AR unitario, \(\eta=0{,}25\) e 1, invertendo anche il segno dei due carichi del secondo. \(s_k\) è la scala alla mediana. Se ci sono supporti comuni aggiungere una componente condivisa con carichi dati dai pesi SG della derivata normalizzati in norma euclidea per serie sorgente, ampiezza \(\sqrt{\eta v_k}\). Simulare e aggregare con \(A\).

Se emerge dipendenza documentata, imporre in P11c covarianza a blocchi con termini incrociati di questi fattori, distribuzione congiunta anche per le evidenze e calibrazione sul caso peggiore degli scenari, inclusa \(\eta=0\). Se manca giustificazione dei carichi o l’audit trova duplicati irrisolti, fermare il prodotto indipendente e il verdetto congiunto. Consegnare disegni separati per revisione. Se il livello fallisce sotto dipendenza, sospendere il congiunto fino a nuova calibrazione.

## 6. Sintetici, falsi positivi e stabilità numerica

Nota §§ 3, 7.1, 9.7 e 12.

Prima dell’accesso usare intercette 10 Mm, altre colonne zero e G0 alla prima iniziale. Per il timing artificiale dei 13 scenari usare le sette medie definite sotto con numeratore artificiale, G0 e G1 alle rispettive prime iniziali e le modifiche previste per ciascuno scenario. Per lo scenario 13 ricavare i residui M1 da un campione artificiale G0 generato con un figlio dedicato del seme di timing. Preparare su campioni artificiali dedicati anche gli operatori di blocco necessari al timing e contabilizzarne la costruzione. Dopo l’accesso usare i due fit completi R1 del § 4 per i generatori G0 e G1 e il fit R1 adottato per il numeratore M1 interno e gli errori centrati dello scenario 13. Condizionare a disegno, supporti, selezione di regioni e famiglie osservati. Controllare identità di maschere, flussi, classi e aggregazione in ogni replica. La calibrazione resta condizionata alla selezione osservabile. Una selezione ignota dipendente da \(y\) rimane fuori dalla verifica.

**Tredici scenari di rumore**, nell’ordine seguente, partendo da G0 stimato per entrambi.

1. Base.
2. \(\phi=0{,}6\).
3. \(w=v/2\).
4. \(\phi=0{,}6,\ w=v\).
5. G1 stimato.
6. G1 con innovazioni regionali t₅ standardizzate e \(p=0{,}5\).
7. Stress di confine con \(\eta=1\), segno positivo.
8. Stesso stress, segno negativo.
9. Stress con \(\eta=0{,}25\), segno positivo.
10. Stesso stress, segno negativo.
11. Solo HMI persistente e familiare.
12. Solo il secondo persistente e familiare.
13. Controllo semiparametrico § 16 con residui R1 M1 centrati per cella, segni per famiglia e medie di cella con moltiplicatori gaussiani Bartlett di banda 6 come B1. Ricentratura esatta dopo i segni. Per celle singole usare la sola media.

Negli stress 7–12 usare \(\phi=0{,}6,w=v\) nei cataloghi interessati. Se \(v=0\) negli stress usare \(v=\max(v,0.1s^2)\).

Per scenario generare sette medie.

- M0.
- M1 con coppie \((c_H,c_k)\) pari a \((0{,}10;0{,}10),(0;0{,}10),(0{,}10;0),(0{,}45;0{,}45)\).
- M2 con entrambe a 0,10 e τ comune da \(\delta_H=0{,}20\) secondo P11a § 4.
- M2 a τ=1 anno e \(c=(0{,}10;0)\).

Sono 91 combinazioni possibili. Sotto M2 il rifiuto di M1 da parte di Λ₂₁ misura potenza. Per ogni replica generare la risposta regionale, iniettando la media prima dell’aggregazione, e ricavare C2 con \(A\). Conservare la medesima realizzazione per tutti i controlli previsti sulla replica.

**P11b-3. Pilota congiunto su C2 per l’eq. (8).** Implementare in `scripts/eq8_p11_joint.py` la statistica condivisa da P11b e P11c. In ogni replica di calibrazione e verifica ristimare separatamente per catalogo i parametri della famiglia adottata in P11b-2 sull’intero C2 della replica. Applicare Addestramento del § 4 con OLS iniziale, due alternanze REML–profilo M1, entrambi gli avvii, vincoli, parità e arresti prescritti. Usare come matrice di media \(A[C_{\rm R1}/(1+aT^2)]\) con la composizione regionale del § 2 e come covarianza la forma chiusa del § 4. Conservare riferimenti e classi regionali del disegno. Usare la covarianza dell’ultima stima REML per tutte le forme nella replica. Ricalcolare le fattorizzazioni e le quantità GLS dipendenti dal rumore ristimato. Riutilizzare fra repliche soltanto quantità indipendenti dalla nuova risposta, inclusi gli operatori fissati per le bande e il controllo di stabilità.

Calcolare Λ₁₀ e Λ₂₁ come due volte le differenze di log-verosimiglianza gaussiane profilate, con composizioni e \(a_k\) liberi per catalogo e unico τ. Usare nodi \(c\) e τ P10b aggiungendo le verità, zero, assi e chiusure di sola derivata nel limite comune \(\tau\to\infty\) con \(b_k\) liberi. Nel caso indipendente sommare i profili dei cataloghi a ciascun τ prima di massimizzare. P11b mette alla prova il prodotto anche nei mondi dipendenti. La calibrazione tratta la coppia di famiglie osservata come fissa e incorpora la ristima dei parametri C2. Non stima la distribuzione condizionale all’evento di selezione né il livello dell’intera procedura adattiva.

Per ogni scenario trattenuto e ciascuna delle sette medie usare 999 repliche congiunte di calibrazione e 1.000 nuove di verifica. Per le sole dieci combinazioni delle bande usare inoltre due insiemi indipendenti di 200 repliche per centri e scale e 999 nuove per i massimi. In queste due serie eseguire la sola procedura delle bande del § 4. Usare il 950° massimo ordinato, estremi inclusi, e \(p=(1+\#\{\max\ge\max_{\rm oss}\})/1000\). Sulle 1.000 verifiche delle stesse dieci combinazioni misurare anche le frequenze di esclusione dalle bande già fissate. Tenere indipendenti le quattro serie.

Sulle prime 32 verifiche di ogni combinazione trattenuta, \(f=7,\ r=0,\ldots,31\), ricalcolare per entrambi i candidati i residui M0, gli score e la regola di adozione del § 4 su R1 e C2 con i parametri dei rispettivi addestramenti osservati tenuti fissi. Riportare per catalogo guadagni, frequenze di G1, discordanza dalla scelta osservata e Wilson 95% con denominatore 32. Etichettare «stabilità a parametri di blocco fissi». Il controllo è descrittivo. Non modifica famiglia, bande, soglie o griglia. La frequenza di adozione con riaddestramento completo resta non misurata.

Per ciascuna statistica fissare un’unica soglia pari al massimo dei quantili `higher` 0,99, 990° valore ordinato su 999, su tutti gli scenari trattenuti e tutte le medie nulle pertinenti. Rifiuto stretto. Per Λ₂₁ le nulle sono M0 e le quattro M1, per Λ₁₀ solo M0. Per ciascun conteggio di verifica calcolare il limite superiore Clopper–Pearson unilaterale con probabilità di coda \(0{,}05/78\), mantenendo il divisore 78 anche con griglia ridotta. Per procedere col riferimento indipendente ogni limite deve essere ≤5%, ossia al massimo 28 rifiuti su 1.000 per ciascun controllo eseguito. Riportare Wilson 95%, denominatori, frequenze per modello adottato e guadagni. In caso di superamento sospendere il riferimento indipendente, identificare scenario e causa e richiedere revisione. Il superamento favorevole del pilota riguarda solo la griglia eseguita e le soglie ottenute. P11c ricalibra integralmente la procedura definitiva, inclusi disturbi, scelta e stima ripetute, generatori asimmetrici, M3/M5, prior e inversioni. Prima del congelamento di P11c verificare il costo della procedura definitiva. Se impraticabile, fermarsi per revisione. Le soglie P11b valgono solo per il pilota eseguito.

**Tetto di 48 ore di parete per P11b-3.** Prima del lancio ordinario misurare 32 repliche congiunte artificiali per ciascuna delle 91 combinazioni alla concorrenza prevista. Su ciascuna risposta cronometrare separatamente la ristima C2 e il profilo con G0 e G1 per catalogo, il controllo di stabilità e, dove previste, le bande. Riutilizzare la risposta per i due percorsi di timing. Per il preventivo ordinario usare per catalogo il maggiore dei due costi medi di ristima e profilo. Contare nel tempo effettivo del timing entrambi i percorsi. Includere prove, preparazione, timing, raffinamenti, letture, scritture e checkpoint come al § 7. Prima di aprire le risposte osservate congelare in `TIMING.json` tempi, preventivi e griglia. Se già il costo misurato accumulato più il minimo lavoro residuo documentabile supera il tetto, salvare e fermarsi per revisione.

Usare l’ordine di priorità **1, 2, 3, 5, 7, 8, 13, 4, 6, 9, 10, 11, 12**. Scegliere il più lungo prefisso entro 48 ore che comprenda almeno i primi sette scenari. Conservare tutte le medie, le numerosità previste per fase e le dieci combinazioni delle bande. Se i primi sette superano il tetto, fermarsi per revisione. Al raggiungimento del tetto effettivo salvare lo stato e sospendere la corsa incompleta per revisione. Registrare gli scenari omessi come non verificati e mantenere gli identificativi originari.

Riprendere integralmente il controllo numerico P10b, inclusi casi entro 10% dalla soglia e di bordo, primi 200 per scenario, griglie annidate conservando nodi speciali, poi ulteriore dimezzamento, tolleranza 0,02 e cambi di classe ≤1% per scenario. Controllare anche soglie ricalcolate raffinando tutti i casi di calibrazione sopra il 98° percentile per nulla. Registrare gli scarti.

Λ sotto \(-10^{-9}\), valori non finiti, Cholesky fallita, chiave mancante, replica fallita o discrepanza irrisolta comportano arresto senza sostituzione. Piccoli negativi entro tolleranza a zero. Il controllo storico P10b resta registrato.

## 7. Semi, risorse, uscite e responsabilità

**Intervallo candidato 874_000_000–874_999_999, estremi inclusi.** Prima di assegnarlo espandere in `scripts/`, `python/` e `docs/SEED_REGISTRY.md` le basi calcolate, gli offset, le progressioni e le prenotazioni indirette per tutti gli indici ammessi. Registrare formule, domini e intersezioni. Risolvere prima del congelamento ogni formula con dominio indeterminato che possa raggiungere la fascia. In caso di collisione fermarsi. Registrare la riserva prima del primo lancio.

Usare il seme \(874\,000\,000+100\,000f+1000j+r\), con \(j=7(\mathrm{scenario}-1)+\mathrm{media}\), scenari numerati 1–13 come al § 6 e medie 0–6 nell’ordine elencato. Usare \(f=0\) per prove, 1 per timing, 2 per il pilota delle bande, 3 per i massimi delle bande, 5 per calibrazione, 7 per verifica e 9 per il riscontro indipendente sintetico. Indice \(r\) a base zero, 0–31 per timing, 0–199 per il pilota delle bande, 0–998 per massimi e calibrazione, 0–999 per verifica. Per \(f=2,3\) usare solo scenari 1–5 e medie 0–1. Il controllo di stabilità riusa le verifiche \(f=7,\ r=0,\ldots,31\). Per prove, preparazione artificiale degli operatori e riscontro sintetico fissare prima del lancio liste di chiavi uniche con \(0\le r<1000\), usando \(f=0\) per la preparazione. Lasciare riservati i blocchi inutilizzati. PCG64 con `SeedSequence` e figli fissi per cataloghi, componenti comuni e innovazioni. Una replica congiunta per seme. Percorsi di timing, riconteggi e raffinamenti della stessa replica riusano gli stessi figli.

**Costo ordinario.** Per \(m\) scenari trattenuti eseguire \(7m(999+1000)=13\,993m\) repliche congiunte con ristima C2 e profilo, più \(10(200+999)=11\,990\) repliche per le sole bande. Totale 109.941 con sette scenari e 193.899 con tredici, oltre a 2.912 repliche di timing, prove e raffinamenti. Le \(224m\) verifiche di stabilità e le 10.000 verifiche delle bande riusano repliche già conteggiate. Aggiungere il loro costo incrementale. A 12 processi ideali e 7 s per replica con profilo, la sola componente di calibrazione e verifica richiederebbe circa 15,9 ore con sette scenari e 29,5 con tredici. Sono proiezioni da verificare.

Per il tetto del § 6 usare il tempo di parete alla concorrenza effettiva, BLAS a un thread per processo. Per ciascuna combinazione proiettare separatamente i costi per fase dalle medie misurate, includendo il profilo a rumore variabile e i controlli fini sulla quota prevista dal protocollo numerico. Registrare tempi ordinari e fini, ipotesi sulle quote da raffinare, costi fissi, RAM massima, spazio su disco e preventivo per ciascun prefisso. Contare ogni operazione una sola volta. Eseguire le corse lunghe di notte, automaticamente, a lotti riprendibili con checkpoint atomici per chiave.

**Claude revisiona il testo e implementa** `scripts/eq8_p11b.py`, il modulo condiviso `scripts/eq8_p11_joint.py` (usato anche da P11c) e i controlli separati. In `results/EQ8_P11B/` produrre i seguenti file.

| Uscite | Contenuto |
|---|---|
| `FREEZE_P11B.json`, `ACCESS.json` | Impronte, ambiente, autorizzazione, colonne e cronologia |
| `DESIGN.csv`, `MEMBERS.csv`, `MATCH_AUDIT.csv`, `CHOICE.json`, `FOLDS.csv` | Chiavi, supporti, famiglie, esclusioni, punteggi, scelta e blocchi |
| `NOISE.csv`, `SCORES.csv`, `BANDS.csv`, `DEPENDENCE.json` | Parametri del rumore, convergenza, guadagni, famiglie adottate, diagnostiche aggregate, coordinate escluse e cause, bande C2, scenari, conteggi e dipendenze |
| `REPLICATES.jsonl.gz`, `LEVEL.csv`, `NUMERIC.json`, `TIMING.json` | Fase, scenario, media, replica, seme, famiglie fissate, ristime C2, statistiche, controllo di stabilità ove previsto, esclusioni, fallimenti e costi per fase |
| `STATUS.json` e ricevuta finale | Accesso autorizzato, data e perimetro dell’eventuale lettura, esclusioni, adeguatezza, dipendenza, arresti, livello e perimetro verificato |

**Codex rivede prima del congelamento** filtri di lettura, equivalenza fisica E1/B1, famiglie transitive, date, SG e unità, Q e scelta, separazione dei blocchi, REML R1 e C2, varianza predittiva, bande a parametri di blocco fissi, controllo di stabilità, dipendenza, semi, costi e stabilità numerica.

Prove obbligatorie con ritorni a cavallo di ciclo, famiglie singole, lacune, supporti al bordo, cataloghi duplicati, perdita di rango, componenti a varianza nulla, G0 e G1, segnale M2 e nulli. Confrontare R1 densa e Woodbury, C2 da \(A\Sigma A^\top\) e forma chiusa, a parità di parametri e matrice di media. Richiedere errore relativo ≤\(10^{-8}\) con pavimento 1 su log-verosimiglianza ristretta, score, varianze predittive e profili GLS. Verificare su artificiali che gli operatori precalcolati riproducano il GLS diretto a parametri fissi e che cambiando la risposta la ristima C2 venga rieseguita. Verificare separatamente la decisione G0/G1 con entrambi i livelli e il conteggio delle repliche per fase.

Dopo la corsa Claude e Codex ricontano indipendentemente da chiavi, statistiche e repliche. Confrontano scelta osservata, stabilità a parametri fissi, massimi, bande, falsi positivi e arresti prima del passaggio a P11c. Registrare esplicitamente le verifiche omesse e il perimetro della calibrazione. Claude aggiorna il documento di passaggio e la proposta per la tabella D dopo doppio riscontro.

## 8. Vincolo per P11c–d

Congelare in P11c la modifica dichiarata del § 16 di Gianluca. Riportare sempre in P11d stime ed errori di \(a_k,b_k,\delta_k,\tau\), mediana, 1σ, intervalli 5–95% e 95% e inversione calibrata, anche per insiemi disgiunti o illimitati. Scrivere **«τ non identificato sul dato»** se falliscono O3 o identificazione. Conservare O1–O3 e soglia di discriminazione dell’80%.

Includere probabilità percentuali M0/M1/M2, prior e sensibilità, classi di affidabilità e Brier, superamenti di 0,5/1/2 anni contro prior, limiti al 95%, Λ₂₁ e Λ₁₀ con p calibrati, potenza ed effetto minimo rilevabile. Ogni uscita porta l’etichetta calibrato, nominale o non affidabile. In caso di impedimento numerico dichiarare l’uscita indisponibile e il motivo.

Prima del congelamento verificare l’espansione degli intervalli di semi calcolati indirettamente, l’ammissibilità dei blocchi del ciclo 24 parziale e l’equivalenza fisica della risposta ARISE. In P11b-3, prima del lancio ordinario, misurare i tempi e fissare la griglia in `TIMING.json` come al § 6. Le soglie nuove di scelta e adozione sono proposte di questa revisione.
