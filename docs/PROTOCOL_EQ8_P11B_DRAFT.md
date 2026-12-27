<!-- Proposta di Codex (RISPOSTA_CODEX_P11B_PROPOSTA_R1.txt), trascritta da Claude perché l'ambiente di Codex è in sola lettura. -->
# P11b — Secondo catalogo e rumore dell’efficienza BL

**Proposta Codex, rev. 3 del 27/12/2026** (rev. 1 di Codex; revisione di Claude MODIFICO in 6 punti; testi sostitutivi di Codex in `reviews/P11_DATI_FISSI_20261227/RISPOSTA_CODEX_P11B_REVISIONE_CLAUDE_R1.txt`, applicati da Claude). Ordine: P11b-1 scelta del catalogo (solo predittori) → congelamento → P11b-2 diagnosi osservata autorizzata → P11b-3 pilota congiunto. Revisione del giro 2 (MODIFICO, 5 punti applicati) e **revisione del giro 3 — ACCETTO di Codex** in `RISPOSTA_CODEX_P11B_PROTOCOLLO_R3.txt`.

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

G1 sostituisce la legge di potenza con tre scale regionali per classe, ammette correlazione emisferica \(\rho\) al posto dello zero fra emisferi e persistenza \((1-p)\phi^d+p\,0{,}8^d\). Famiglie senza coppie implicano \(w=0\) strutturale. C2 usa sempre \(A\Sigma A^\top\). R1 e C2 rappresentano gli stessi dati e le loro verosimiglianze non si moltiplicano.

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

Ristimare il prescelto sull’intero catalogo per costruire il generatore M1 e la covarianza finale. Per ogni eventuale previsione O1 ripetere la scelta nei soli addestramenti esterni con blocchi interni e stesse esclusioni. Se impossibile, O1 indisponibile.

Per ciascuno scenario trattenuto e ciascuna media applicare le numerosità, l’ordine statistico e il calcolo di \(p\) del § 6 al massimo degli scarti assoluti standardizzati su cataloghi, livelli e statistiche, includendo G0, G1 e procedura selezionata. Coordinate strutturalmente degeneri escluse a priori. Scala simulata nulla richiede uguaglianza esatta. Altre degenerazioni inattese fermano il confronto.

Mostrare separatamente M0, M1 e M2. Verificare la procedura selezionata con un massimo proprio sulle due serie e livelli, comprese le statistiche riservate. Un vettore osservato deve rientrare **per intero** nelle bande di uno stesso scenario. Se nessuno scenario centrale M0/M1 passa, sospendere la validazione del rumore anche se passa solo M2. Segnalare possibile segnale nella media. Nessun ritorno opportunistico a G0. Le bande sono condizionate a parametri stimati. Verificare la frequenza di esclusione su repliche indipendenti.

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

Prima dell’accesso usare intercette 10 Mm, altre colonne zero e G0 alla prima iniziale. Per il timing artificiale dei 13 scenari usare le sette medie definite sotto con numeratore artificiale, G0 e G1 alle rispettive prime iniziali e le modifiche previste per ciascuno scenario. Per lo scenario 13 ricavare i residui M1 da un campione artificiale G0 generato con un figlio dedicato del seme di timing. Dopo accesso usare numeratore M1 interno per catalogo ed errori centrati ricavati dal REML M1 post-congelamento. Condizionare a disegno, supporti, selezione di regioni e famiglie osservati. Controllare identità di maschere, flussi, classi e aggregazione in ogni replica. La calibrazione resta condizionata alla selezione osservabile. Una selezione ignota dipendente da \(y\) rimane fuori dalla verifica.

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

Sono 91 combinazioni. **Sotto M2 il rifiuto di M1 da parte di Λ₂₁ misura potenza.** Misurare separatamente la falsa segnalazione di rumore sotto M2 corretto tramite bande generate sotto la medesima media, la frequenza di adozione G1 e le mancate diagnosi.

Per ogni replica ricreare \(y\) R1 e C2 derivata, ripetere blocchi, stima, scelta, ristima, GLS e controlli. Riutilizzare soltanto matrici indipendenti da \(y\).

**P11b-3. Pilota congiunto su C2 per l’eq. (8).** Implementare in `scripts/eq8_p11_joint.py` la statistica condivisa da P11b e P11c. Calcolare Λ₁₀ e Λ₂₁ come due volte le differenze di log-verosimiglianza gaussiane profilate, con rumore selezionato comune alle forme nella replica, composizioni e \(a_k\) liberi per catalogo e unico τ. Usare nodi \(c\) e τ P10b aggiungendo le verità, zero, assi e chiusure di sola derivata nel limite comune \(\tau\to\infty\) con \(b_k\) liberi. Nel caso indipendente sommare i profili dei cataloghi a ciascun τ prima di massimizzare. P11b mette alla prova il prodotto anche nei mondi dipendenti. P11c usa lo stesso modulo e ricalibra integralmente la procedura definitiva.

Per ogni scenario trattenuto e ciascuna delle sette medie usare quattro insiemi indipendenti di repliche congiunte. Per le bande del § 4 usare 200 repliche pilota per centri e scale e 999 nuove per i massimi. Usare il 950° massimo ordinato, estremi inclusi, e \(p=(1+\#\{\max\ge\max_{\rm oss}\})/1000\). Per il livello usare 999 repliche di calibrazione e 1.000 nuove di verifica. Sulle stesse 1.000 verifiche misurare anche le frequenze di esclusione dalle bande fissate in precedenza. Mantenere separate calibrazione e verifica.

Per ciascuna statistica fissare un’unica soglia pari al massimo dei quantili `higher` 0,99, 990° valore ordinato su 999, su tutti gli scenari trattenuti e tutte le medie nulle pertinenti. Rifiuto stretto. Per Λ₂₁ le nulle sono M0 e le quattro M1, per Λ₁₀ solo M0. Per ciascun conteggio di verifica calcolare il limite superiore Clopper–Pearson unilaterale con probabilità di coda \(0{,}05/78\), mantenendo il divisore 78 anche con griglia ridotta. Per procedere col riferimento indipendente ogni limite deve essere ≤5%, ossia al massimo 28 rifiuti su 1.000 per ciascun controllo eseguito. Riportare Wilson 95%, denominatori, frequenze per modello adottato e guadagni. In caso di superamento sospendere il riferimento indipendente, identificare scenario e causa e richiedere revisione. Il superamento favorevole del pilota riguarda solo la griglia eseguita e le soglie ottenute. P11c rifà tutte le calibrazioni con procedura definitiva, disturbi, scelta e stima ripetute, generatori asimmetrici, M3/M5, prior e inversioni.

**Tetto di 48 ore di macchina per P11b-3.** Prima del lancio ordinario misurare 32 repliche congiunte complete per ciascuno dei 13 scenari di rumore e ciascuna delle sette medie, su dati artificiali, con la concorrenza prevista per la corsa. Includere nel preventivo timing, raffinamenti numerici, letture, scritture e checkpoint secondo il § 7. Congelare in `TIMING.json` tempi, preventivi e griglia prima di esaminare gli esiti del pilota. Usare l’ordine di priorità **1, 2, 3, 5, 7, 8, 13, 4, 6, 9, 10, 11, 12**. Se il preventivo completo supera 48 ore, scegliere il più lungo prefisso che rientra nel tetto e comprende almeno i primi sette scenari. Conservare tutte le medie e tutte le repliche per combinazione. Se i primi sette superano il tetto, fermarsi per revisione. Al raggiungimento del tetto effettivo salvare lo stato e sospendere la corsa incompleta per revisione. Registrare gli scenari omessi come non verificati e mantenere gli identificativi originari.

Riprendere integralmente il controllo numerico P10b, inclusi casi entro 10% dalla soglia e di bordo, primi 200 per scenario, griglie annidate conservando nodi speciali, poi ulteriore dimezzamento, tolleranza 0,02 e cambi di classe ≤1% per scenario. Controllare anche soglie ricalcolate raffinando tutti i casi di calibrazione sopra il 98° percentile per nulla. Registrare gli scarti.

Λ sotto \(-10^{-9}\), valori non finiti, Cholesky fallita, chiave mancante, replica fallita o discrepanza irrisolta comportano arresto senza sostituzione. Piccoli negativi entro tolleranza a zero. Il controllo storico P10b resta registrato.

## 7. Semi, risorse, uscite e responsabilità

**Intervallo candidato 874_000_000–874_999_999, estremi inclusi.** Prima di assegnarlo espandere in `scripts/`, `python/` e `docs/SEED_REGISTRY.md` le basi calcolate, gli offset, le progressioni e le prenotazioni indirette per tutti gli indici ammessi. Registrare formule, domini e intersezioni. Risolvere prima del congelamento ogni formula con dominio indeterminato che possa raggiungere la fascia. In caso di collisione fermarsi. Registrare la riserva prima del primo lancio.

Usare il seme \(874\,000\,000+100\,000f+1000j+r\), con \(j=7(\mathrm{scenario}-1)+\mathrm{media}\), scenari numerati 1–13 come al § 6 e medie 0–6 nell’ordine elencato. Usare \(f=0\) per prove, 1 per timing, 2 per il pilota delle bande, 3 per i massimi delle bande, 5 per calibrazione, 7 per verifica e 9 per il riscontro indipendente sintetico. Indice \(r\) a base zero, rispettivamente 0–31 per timing, 0–199 per il pilota delle bande, 0–998 per massimi e calibrazione, 0–999 per verifica. Per prove e riscontro sintetico fissare prima del lancio liste di chiavi uniche con \(0\le r<1000\). Lasciare riservati i blocchi inutilizzati. PCG64 con `SeedSequence` e figli fissi per cataloghi, componenti comuni e innovazioni. Una replica congiunta per seme. Riconteggi e raffinamenti della stessa replica riusano gli stessi figli.

**Costo ordinario.** Per \(m\) scenari di rumore eseguire \(7m(200+999+999+1000)=22\,386m\) repliche congiunte. Sono 291.018 repliche con 13 scenari e 156.702 con sette, oltre a 2.912 repliche di timing, prove e raffinamenti. A 12 processi efficienti e 1–10 s per replica, la sola corsa ordinaria richiede circa 6,7–67,4 ore con 13 scenari e 3,6–36,3 ore con sette. Per il tetto del § 6 usare il tempo di parete misurato alla concorrenza effettiva, BLAS a un thread per processo. Per ciascuna combinazione proiettare il costo ordinario dal tempo medio misurato e aggiungere il costo dei controlli fini sulla quota prevista dal protocollo numerico. Registrare separatamente tempi ordinari e fini, ipotesi sulle quote da raffinare, costi fissi, RAM massima, spazio su disco e preventivo per ciascun prefisso. Contare una sola volta le operazioni già incluse nei tempi misurati. Eseguire le corse lunghe di notte, automaticamente, a lotti riprendibili con checkpoint atomici per chiave.

**Claude revisiona il testo e implementa** `scripts/eq8_p11b.py`, il modulo condiviso `scripts/eq8_p11_joint.py` (usato anche da P11c) e i controlli separati. In `results/EQ8_P11B/` produrre i seguenti file.

| Uscite | Contenuto |
|---|---|
| `FREEZE_P11B.json`, `ACCESS.json` | Impronte, ambiente, autorizzazione, colonne e cronologia |
| `DESIGN.csv`, `MEMBERS.csv`, `MATCH_AUDIT.csv`, `CHOICE.json`, `FOLDS.csv` | Chiavi, supporti, famiglie, esclusioni, punteggi, scelta e blocchi |
| `NOISE.csv`, `SCORES.csv`, `BANDS.csv`, `DEPENDENCE.json` | Covarianze, convergenza, guadagni, diagnostiche osservate, estremi, scenari, conteggi e dipendenze |
| `REPLICATES.jsonl.gz`, `LEVEL.csv`, `NUMERIC.json`, `TIMING.json` | Fase, scenario, media, replica, seme, selezioni, statistiche, fallimenti e costi |
| `STATUS.json` e ricevuta finale | Accesso autorizzato, data e perimetro dell’eventuale lettura, esclusioni, adeguatezza, dipendenza, arresti, livello e perimetro verificato |

**Codex rivede prima del congelamento** filtri di lettura, equivalenza fisica E1/B1, famiglie transitive, date, SG e unità, Q e scelta, separazione dei blocchi, REML e varianza predittiva, bande e selezione replicata, dipendenza, semi, costi e stabilità.

Prove obbligatorie con ritorni a cavallo di ciclo, lacune, supporti al bordo, cataloghi duplicati, perdita di rango, covarianza densa contro fattorizzata con errore relativo ≤\(10^{-8}\) su score e varianze con pavimento 1, segnale M2 e nulli. Dopo la corsa Claude e Codex ricontano indipendentemente da chiavi, statistiche e repliche. Confrontano scelte, massimi, bande, falsi positivi e arresti prima del passaggio a P11c. Claude aggiorna il documento di passaggio e la proposta per la tabella D dopo doppio riscontro.

## 8. Vincolo per P11c–d

Congelare in P11c la modifica dichiarata del § 16 di Gianluca. Riportare sempre in P11d stime ed errori di \(a_k,b_k,\delta_k,\tau\), mediana, 1σ, intervalli 5–95% e 95% e inversione calibrata, anche per insiemi disgiunti o illimitati. Scrivere **«τ non identificato sul dato»** se falliscono O3 o identificazione. Conservare O1–O3 e soglia di discriminazione dell’80%.

Includere probabilità percentuali M0/M1/M2, prior e sensibilità, classi di affidabilità e Brier, superamenti di 0,5/1/2 anni contro prior, limiti al 95%, Λ₂₁ e Λ₁₀ con p calibrati, potenza ed effetto minimo rilevabile. Ogni uscita porta l’etichetta calibrato, nominale o non affidabile. In caso di impedimento numerico dichiarare l’uscita indisponibile e il motivo.

Prima del congelamento verificare l’espansione degli intervalli di semi calcolati indirettamente, l’ammissibilità dei blocchi del ciclo 24 parziale e l’equivalenza fisica della risposta ARISE. In P11b-3, prima del lancio ordinario, misurare i tempi e fissare la griglia in `TIMING.json` come al § 6. Le soglie nuove di scelta e adozione sono proposte di questa revisione.
