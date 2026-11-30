# BQ-HMI — confronto bayesiano della dipendenza del tilt dall'attività: BOZZA rev. 5

25 novembre 2026, Codex (rev. 4); **rev. 5 del 30 novembre 2026**, trascritta da Claude con il via dell'utente: punti A e
decisioni B di `docs/BQ_HMI_FREEZE_CHECKLIST_20261130.md` (parere tecnico favorevole di Codex). Cambiano il §6ter
(configurazione operativa, soglie vincolanti, prodotti, numerazione), il nuovo §6quater (disegno finanziato, semi,
evidenze, BIC) e il §7 (estensioni delle catene). **Rev. 5.1, stesso giorno,** con le cinque correzioni della revisione
di Codex a 702be42:
- controllo del weekend dichiarato storico;
- solo i checkpoint 240/320/400 stabiliscono un punteggio;
- tetto in ore sul tempo complessivo;
- zona dei semi ampliata con appaiamento M0/MQ;
- posteriore sull'intero campione nel budget;
- controlli HMI su ID e hash e T/S in L3;
- costi vecchi spostati nella cronologia.

**Aggiornamento del 30 novembre, pomeriggio** (Claude, decisioni di Codex e dell'utente): riscaldamento 300 e fit
sull'intero campione a 300 + 3000 iterazioni (thinning 6) fissati; regole, manifest e riconteggio del confronto solo in
avanti (§6); driver corretto per il tetto in ore (§6ter.11). Resta aperto il numero di particelle.

**Non congelata; nessun fit reale o lettura di risultati bayesiani.**
Il congelamento segue la verifica a 500 particelle sul blocco 8 e i controlli ancora aperti.
Priorita operativa aggiornata dall'utente: BQ-HMI, poi BQ-M; C prosegue come preparazione di BT e i piloti SFT
restano in chiusura. Nests in lista ma sospesi. Nessuna serie polare o analisi SINDy entra in questo lavoro.

## 00. Due tappe (proposta di rev. 6, 30 novembre: Codex e utente; da rivedere prima del congelamento)

**Principio.** Un solo congelamento dell'intero testo, con le regole di **entrambe** le tappe, prima di leggere
qualunque risposta HMI.

**Modifica del 30 novembre, pomeriggio (utente e Codex, prima di leggere la risposta HMI): due fit osservativi subito
dopo la ricevuta; P1, validazione incrociata e studio di identificabilità diventano verifiche successive.**
1. **Confronto L1, M0 contro MQ** (`scripts/bq_bic_l1.py`):
   - verosimiglianza gaussiana con gli effetti casuali integrati e i coefficienti profilati per GLS (prototipo di Codex
     `scripts/bq_l1_profile.py`, verificato contro la covarianza densa);
   - 20 partenze (`default_rng(36_468_000)`) e limiti fissi sui sei parametri di covarianza;
   - ottimo confermato se almeno 2 partenze concluse con successo raggiungono il migliore entro 10⁻³; altrimenti i
     valori si riportano con lo stato «ottimo non confermato»; parametri entro 0,01 da un limite riportati «al bordo»;
   - lettura del §6bis con N_CR, N_regioni e N_record; senza giustificazione formale della penalità il risultato si
     chiama «sensibilità euristica della penalizzazione»;
   - si riportano β̂_ML con il suo errore standard GLS.
2. **Fit bayesiano L2 sull'intero campione** (`scripts/bq_full_posterior.py`):
   - MQ e M0, senza v, quattro catene, riscaldamento 300, 3000 iterazioni, thinning 6, prior di β con deviazione
     standard 10, semi 36_445_000 + c;
   - si riportano β, intervallo credibile al 95 %, P(β < 0), diagnostica e controllo predittivo P2;
   - se la diagnostica fallisce il fit è un fallimento tecnico; se P2 dà almeno un avviso, la stima porta lo stato
     «modello non adeguato»;
   - le sensibilità v HN20 e prior di β (2,5 / 5 / 20 / 40) sono autorizzate nel manifest e si eseguono dopo i due fit
     principali.
3. **P1** non è più un prerequisito: è una verifica successiva con i criteri già fissati sotto. Finché P1 non è
   completo, β porta l'avvertenza «calibrazione sintetica del pacchetto P1 non ancora disponibile».
4. **Lettura di L1 rispetto alle code:** L1 assume errori gaussiani e non ha un controllo predittivo proprio. Se P2
   della L2 dà un avviso sulle code, il confronto L1 si riporta con la formulazione «P2 segnala una discrepanza nelle
   code sotto L2. Interpretare con cautela il confronto gaussiano L1».
5. **Prove sintetiche del confronto L1 sul disegno HMI** (`reviews/BQ_BIC_L1_SYNTH_20261130/`, risposte G0, G1, G2
   della replica 0):

   | Risposta | 2Δℓ | Esito | β̂ |
   |---|---|---|---|
   | G1, β = −5 | 17,1 | MQ con tutte le penalità | −4,7 ± 1,2 |
   | G0, β = 0 | 2,1 | M0 con tutte le penalità | 1,9 ± 1,3 |
   | G2, Joy variabile, β = 0 | 0,4 | M0 con tutte le penalità | −1,2 ± 1,8 |

   Ottimi confermati per entrambi i modelli; κ al bordo in due casi su tre, quindi ottimi non regolari: il nome resta
   «sensibilità euristica».
6. **Particelle della validazione incrociata** (regola indipendente dall'esito): 500 se entrambe le corse di verifica
   sul blocco 8 superano il riconteggio e le soglie sulla griglia, altrimenti 1000.
7. **Ricevute:** la ricevuta di questo congelamento elenca il codice del manifest (CODE.csv) e il manifest
   `reviews/BQ_OBSERVED_MANIFEST_20261130_R3/`. L'unico cambio di codice previsto dopo il congelamento è l'integrazione
   del ramo `bq-forward-option` (995738a, committato prima del congelamento: opzione del confronto solo in avanti nel
   driver e nel riconteggio). Lo registra un aggiornamento della ricevuta, a testo invariato (stesso SHA del
   protocollo), prima delle corse osservate che lo usano. Qualunque altro cambio richiede un protocollo nuovo,
   dichiarato non cieco. Dopo il congelamento la tappa 1 si esegue per prima, perché costa poco; le corse della tappa 2
proseguono nelle notti successive. Nessuna regola della tappa 2 si cambia dopo aver visto β osservato: una modifica
richiede un protocollo nuovo, dichiarato non cieco.

### Tappa 1 — prima stima di β, condizionata al modello senza Joy variabile

**Prodotto:**
- per MQ in L2 senza v, sull'intero campione: β (media e mediana), intervallo credibile al 95 %, P(β < 0) con il suo
  MCSE, diagnostica completa (§6);
- M0 per i confronti di posteriore;
- sensibilità: v HN20 e prior di β con deviazione standard 2,5 / 5 / 10 / 20 / 40;
- controllo predittivo a posteriori (P2 sotto), con il suo stato.

**Lettura:**
- risultati condizionati al modello senza Joy variabile nel tempo;
- nessuna affermazione sul quenching prima della tappa 2;
- accanto a β si riporta, quando disponibile, l'esito descrittivo del caso 3 di P1;
- se il controllo predittivo fallisce secondo la regola P2, il risultato porta lo stato **«modello non adeguato»**.

**Configurazione:** quattro catene, 300 di riscaldamento, 3000 iterazioni dopo il riscaldamento, thinning 6 (§6quater.7);
circa 14 minuti per fit; si può eseguire di giorno.

**Verifiche della tappa 1** (dopo la modifica del 30 novembre P1 è una verifica successiva; P2 e P3 restano prerequisiti
dei fit osservati; elenco nel §7bis.B):

P1. **Pacchetto sintetico mirato** (decisioni di Codex del 30 novembre), 20 repliche per caso, semi fissati ora.
- **Risposte:** per G1 e G2 quelle dei generatori del driver (`SEED_RESP + 1000·indice + replica`, repliche 0–19). Per
  il nullo t₄ (G0t4) un generatore distinto, con risposte 36_467_000 + replica.
- **Catene:** zona 36_462_000 + 1000·caso + 10·replica + catena (caso 0–4), registrata in `docs/SEED_REGISTRY.md`.
- **G0t4:** β = 0, senza v, rumore σᵢ·√(2/4)·t₄, cioè la scala di L2 con ν = 4, così che la varianza sia σᵢ²; per il
  resto come G0. Sostituisce in P1 il nullo gaussiano, che resta nello studio esteso.

Casi:

| Caso | Generatore | Fit | Criterio |
|---|---|---|---|
| 0 | G0t4: β = 0, Joy costante, code t₄ | MQ L2 senza v | al massimo 3 repliche su 20 con P(β < 0) > 0,95 |
| 1 | G1: β = −5, Joy costante | MQ L2 senza v | almeno 17 intervalli al 95 % su 20 contengono −5 |
| 2 | G1, stesse 20 risposte del caso 1 | MQ L2 con v HN20 | almeno 17 intervalli al 95 % su 20 contengono −5; si riportano anche la variazione della stima e dell'ampiezza degli intervalli rispetto al caso 1, perché la copertura può restare buona anche quando v rende β poco informativo |
| 3 | G2: β = 0, Joy autoregressiva nel tempo | MQ L2 senza v | descrittivo, senza soglia di sblocco: quante repliche danno P(β < 0) > 0,95, cioè quanto spesso una variazione di Joy sembra quenching nel modello senza v |
| 4 | G2, stessa risposta del caso 3 per replica | MQ L2 con v HN20 | al massimo 3 repliche su 20 con P(β < 0) > 0,95 |

Validità tecnica e procedura:
- **Validità tecnica:** almeno 18 fit validi su 20 per ogni caso (stessi criteri del training: R̂ ≤ 1,01, ESS bulk e di
  coda ≥ 400 per ogni coordinata di ψ). I fallimenti si riportano a parte e il denominatore resta 20.
- **Natura delle soglie:** operative, per individuare problemi evidenti, non intervalli di calibrazione. Anche con 0
  casi su 20 il limite superiore unilaterale al 95 % della frequenza è circa 14 %.
- **Collaudo dell'esecutore:** prima su un disegno sintetico piccolo, di giorno. Poi le repliche 0–4 di ogni caso
  (20 fit, diverse ore) nella prima finestra BQ disponibile. Contano nelle 20 definitive solo se configurazione, semi e
  criteri sono fissati prima del lancio.
- **Esito negativo** (P1 è una verifica successiva, punto 3 sopra): un criterio fallito si riporta accanto a β con la
  diagnosi (codice o modello), senza ritoccare il modello per far passare il criterio.

P2. **Controllo predittivo a posteriori** (regola operativa accolta da Codex, 30 novembre).
- Tre statistiche, calcolate con la stessa definizione dei residui sui dati e sulle repliche predittive dalle estrazioni
  salvate, sull'intero campione:
  - (a) **varianza dei residui standardizzati**, un'unica statistica globale. I quattro valori per cella ciclo ×
    emisfero si conservano solo per la diagnosi.
  - (b) **persistenza:** autocorrelazione a un passo dei residui medi per CR, solo su CR consecutivi nello stesso
    emisfero (lezione di S39b nel progetto MWO).
  - (c) **code:** frazione di residui oltre tre scale.
- **Avviso** per una statistica se il suo p predittivo è < 0,01 o > 0,99, cioè 1 % per coda e per statistica.
- **Stato «modello non adeguato»** se scatta almeno un avviso.
- Sui casi 0 (G0t4) e 1 (G1) del pacchetto P1 si riportano la frequenza degli avvisi per statistica e la frequenza con
  cui scatta almeno un avviso: quest'ultima è la regola che assegna lo stato. I controlli predittivi sui sintetici
  precedono il fit osservato; sui dati HMI la diagnostica e P2 determinano come si può leggere il risultato.
- Codice da scrivere e provare sui sintetici.

P3. **Codice:**
- opzione della deviazione standard della prior di β in `bq_full_posterior.py`;
- esecutore del pacchetto P1 con riconteggio indipendente (criteri, denominatori, semi);
- controllo predittivo P2;
- manifest osservato rigenerato con le righe della tappa 1 (M0/MQ principale, v HN20, varianti della prior), ricevuta
  di congelamento.

**Costo del pacchetto P1:** 100 fit, 60 senza v (circa 14 ore su un processo) e 40 con v HN20, il cui costo va
misurato.
Fit in parallelo solo dopo una prova di contesa (regola delle corse concorrenti).

### Tappa 2 — confronto scientifico completo (regole congelate con la tappa 1)

- **Validazione incrociata:** le 20 corse del confronto principale (L2 senza v, M0/MQ, dieci blocchi, §6, §6ter,
  §6quater).
- **Sensibilità:**
  - Joy variabile (v HN20) nella validazione incrociata;
  - buffer 22;
  - L3;
  - confronto solo in avanti (§6, manifest `reviews/BQ_FORWARD_MANIFEST_20261130/`).
- **Studio di identificabilità esteso** (§7), con numero di repliche e criteri fissati nel testo congelato.
- **Esecuzione:** finestre notturne. Il risultato della tappa 2 dice se la stima regge fuori campione e se si distingue
  da una variazione della legge di Joy; solo allora si può discutere il quenching.

## 0. Domanda e informazione già nota

Sul campione HMI di T3, quanto i dati distinguono un modello senza termine di attività da uno con pendenza
libera? Le stime P2/P2f e Q1–Q3 sono note: questo progetto è **non cieco**, non una nuova conferma preregistrata
prima dei dati originali. Conserva l'esito T3 precedente «non deciso» e T5 descrittivo.

Un confronto bayesiano non promette un verdetto né rende identificabile un effetto privo di informazione.
Lo scopo è quantificare posteriori, adeguatezza e capacità predittiva sotto ipotesi esplicite.

## 1. Campione, risposta e matrice

- Stessi record primari/both del campione S: valid_bl=1, cicli 24/25, Phi>=1e21 Mx, npos/nneg>=20,
  cycle_state diverso da AMBIGUOUS, attività principale disponibile. Attesi 2485 record, 394 celle CR/emisfero e 42 celle singleton (da ricontare); chiave (HARPNUM,T_REC)
  unica. Un conteggio differente o una chiave cambiata ferma la preparazione, non viene ignorato.
- Risposta esattamente come P2: gamma = sign(lat_mean_deg) * degrees(arcsin(clip(sintilt,-1,1))). Non sostituire
  questa risposta con il semplice tilt assiale: le convenzioni non sono intercambiabili.
- s=sin|lat_mean_deg|, a=A_monthly-1; A da SILSO emisferico mensile normalizzato come P2 sul periodo
  maggio 2010–settembre 2026. Nessuna selezione sulla risposta o sulla grandezza del quenching.
- Quattro colonne s*indicatore(ciclo,emisfero); colonna x3=a*s. CR e famiglie P1e conservate. Dati angolari in gradi.
- Prima della corsa: manifesto delle chiavi e del disegno, input/definizioni/codice con SHA, controllo indipendente
  delle colonne, delle normalizzazioni e del rango. Usare tutti i CR interi fra primo e ultimo, propagando il
  processo temporale anche nei CR senza regioni. Nessuna nuova classificazione di nests.

## 2. Candidati e media proposta

M0: gamma_i = k_(c,h) s_i + u_(CR,h) + b_famiglia + epsilon_i.
MQ: stessa forma, con l'aggiunta beta a_i s_i. beta può avere entrambi i segni.

Le prior degli elementi comuni sono identiche nei due modelli. u descrive la componente condivisa delle regioni
della stessa CR/emisfero, non un errore indipendente per regione. Le famiglie sono quelle P1e già definite,
con il loro carattere candidato; b è un effetto condiviso additivo del tilt. Sensibilità predefinite da fissare
prima della corsa: senza b e campione S8, con gli stessi candidati M0/MQ. Non cercare il sottocampione che dà
la preferenza più netta. Nests esclusi dalla fase attuale; la dipendenza residua non ricostruita è dichiarata.

**Sensibilita temporale obbligatoria e simmetrica:** aggiungere a entrambi i candidati v_(CR,h)*s_i,
con v AR(1) bivariato stazionario distinto da u e a priori indipendente da u, b e beta. Proposta:
sigma_v~half-Normal(20 gradi), z_phi_v,z_kappa_v~N(0,1), trasformazioni tanh come per u.
Non sottrarre a posteriori la proiezione di v sull'attivita: imporrebbe la separazione desiderata.
Queste prior restano da verificare con le prove a priori. Fissare entrambe le scale half-Normal
5 e 20 gradi per sigma_v come sensibilita predefinite, con 20 riferimento della variante v. Sul disegno
esportare separatamente la varianza a priori di beta*a*s e di v*s e le loro proiezioni sul regressore.
Una prior ampia per v puo assorbire il segnale, ma non dimostra in anticipo una preferenza per M0: l'effetto
sulle evidenze e da misurare con sintetici beta!=0,v=0 e beta=0,v!=0 per entrambe le scale.
Non regolare sigma_v sui risultati HMI per ottenere una preferenza. Riportare tutte le varianti. Una variazione lenta del coefficiente di Joy puo
imitare beta: il ranking con/senza v e il recupero sintetico sono parte dei risultati, non una selezione
post hoc della sola variante favorevole. Un allargamento o una forte dipendenza dalle prior e un limite
alla separazione dei contributi, non una prova causale.

## 3. Likelihood ed errori: proposta da rivedere prima del congelamento

L1 principale: likelihood gaussiana **di lavoro**, condizionata a u e b, con
sigma_i = sigma0 exp(q log10(Phi_i/1e21 Mx)). La dispersione individuale comprende evoluzione/morfologia e misura:
non identifica da sola le due componenti. Il flusso è un possibile predittore della dispersione, non un numero
di repliche né un esponente con unità arbitrarie della likelihood.

u_t è un AR(1) bivariato stazionario per CR, con varianza marginale sigma_x², correlazione emisferica kappa e
persistenza phi. Proposta: phi=tanh(z_phi), kappa=tanh(z_kappa), senza il limite REML artificiale di 0,98.
La distribuzione iniziale è stazionaria e la griglia temporale non comprime i CR mancanti. b_f ~N(0,sigma_f²).
Una sola osservazione per famiglia non separa autonomamente sigma_f dalla varianza individuale;
la presenza di famiglie replicate e di eteroschedasticita puo fornire informazione: verificarla sul disegno.
Contare famiglie singleton/replicate, non confondere questi conteggi con le celle CR singleton.
Conteggi preparatori noti senza risposta (9740a7f): 221 CR nel calendario, 2149 famiglie, 1862 singleton e
287 replicate con 623 record. Vincolare input e ricontare prima del fit; non sono 2149 repliche indipendenti.
phi e kappa possono essere negativi; le trasformazioni tanh non impongono persistenza positiva.

L2 predefinita: residui individuali Student-t con nu=4 **fisso**, stessi effetti u/b (e v nella sensibilita)
e stessa deviazione standard sigma_i di L1. La scala della t e sigma_i*sqrt((nu-2)/nu).
Miscela equivalente: lambda_i~Gamma(nu/2, rate=nu/2), epsilon_i|lambda_i~N(0, sigma_i^2*(nu-2)/(nu*lambda_i)).
L1 e L2 si riportano entrambe; non si sceglie la famiglia dopo aver visto beta o il ranking.
La proposta nu-1~Gamma consentirebbe varianza infinita per nu<=2: non e adottata. nu libero o altri valori
richiedono una scelta separata prima dei dati. Integrare le scale nella previsione, mai stimarle usando
le risposte escluse e poi trattarle come note. L'evidenza L2 resta opzionale e subordinata a verifiche.
Il BIC L2 e per ora non stabilito; non riciclare la likelihood gaussiana condizionata alle scale.

**L3 limitata, proposta concreta da verificare:** gamma deriva dal ripiegamento in [-90,90], non
da un troncamento. Definire theta come angolo latente **gia firmato per emisfero**: gamma=F(theta),
F(theta)=180/pi*arcsin(sin(pi*theta/180)). Non moltiplicare di nuovo per sign(lat).
Condizionatamente agli effetti condivisi, theta~N(mu,sigma_i^2), stessa mu di L1. Per -90<gamma<90:

f(gamma|mu,sigma_i) = sum_k [ NormalPDF(gamma+360*k;mu,sigma_i)
                         + NormalPDF(180-gamma+360*k;mu,sigma_i) ].

Unita gradi: Jacobiano assoluto uno su ciascun ramo. Gli estremi hanno misura nulla; dichiarare il
trattamento numerico di valori esattamente +/-90 senza crearvi atomi. Nessuna assunzione sigma<=40:
le prior hanno supporto illimitato. Scegliere immagini con controllo esplicito della coda omessa e somma
log-sum-exp, prova di normalizzazione anche a sigma=150 e 400 gradi. La densita e periodica in mu e
ha ambiguita riflesse: verificare modi/alias, non presumere identificazione del tilt latente.
La formula riproduce il ripiegamento matematico, non dimostra una distribuzione fisica gaussiana del
vero tilt. Beta e un coefficiente **latente** in L3; calcolare E[gamma|x] e la sua proiezione sul disegno
per il confronto con T3. L1/L2 sono likelihood di lavoro sul gamma osservato, con un bersaglio distinto.
Nessuna semplice divisione degli angoli o trasposizione del posteriore fra le tre likelihood.

Il dato gamma esatto ammette i latenti theta=gamma+360*k oppure theta=180-gamma+360*k.
Il passo condizionale di theta e un'estrazione **discreta** di ramo/intero con pesi gaussiani, non un
Gibbs gaussiano continuo. Dati i rami, i coefficienti/effetti possono avere condizionali gaussiane.
Per L2 lambda ha condizionale Gamma solo mantenendo la struttura condizionale richiesta: vedi singleton
nel §7. L3 e una sensibilita predefinita; evidenza e BIC non stabiliti e non richiesti in questa fase.
Prima del congelamento decidere supporto, troncamento adattivo, parametrizzazione e prove dei rami;
nessun fit L3 fino a queste verifiche. Non scegliere L1/L2/L3 dopo averne visto il ranking.

C non è un prerequisito per iniziare la specifica BQ: le coppie ravvicinate non stimano automaticamente sigma_i,
sigma_x o sigma_f. Un futuro uso di C richiede confrontabilità del campione e modello della correlazione fra
errori; non inserire una sigma singola come già calibrata e non assumere la dominanza del rumore intrinseco.

## 4. Prior proposte, proprie e con sensibilità

Proposte numeriche per la revisione, non parametri già congelati:

- k_(c,h) ~ N(0,40²) gradi; nessuna imposizione del segno del coefficiente osservato.
- beta in MQ ~ N(0,10²) gradi per unità di attività. Sensibilita predefinite: deviazioni 2,5; 5; 20; 40 gradi, con 10 principale. Stesse prior comuni in ogni confronto.
- sigma0 ~ half-Normal(30 gradi), sigma_x ~ half-Normal(10 gradi), sigma_f ~ half-Normal(5 gradi).
- q~N(0;(0,5)²) principale, con sensibilita N(0;1²), nella scala log10 del flusso (scelta proposta in 3b7903c e
  confermata da Codex il 27 novembre; prima era il contrario); z_phi,z_kappa~N(0,1). Il costruttore `bq_core.PRIOR` usa
  q_sd=0,5.
- Probabilità a priori M0/MQ pari a 1/2, se vengono calcolate probabilità di modello.

Tutte le densità e costanti di normalizzazione entrano nell'evidenza. Il protocollo definitivo conserva anche
la predizione a priori sul disegno HMI. Eventuali modifiche dopo queste prove ma prima del fit reale sono
registrate come sviluppo, senza cancellare le versioni precedenti. Le prior devono essere definite anche
negli stati in cui una componente di varianza è scarsamente identificata.

La scala di attivita HMI resta P2. Per una futura trasformazione a'=c*a, c noto e non nullo,
beta'=beta/c e p'(beta')=|c| p(c*beta'): preservare la distribuzione dell'effetto e l'evidenza.
Se cambia anche il centro, a'=c*a+d, trasformare congiuntamente k'=k-beta*d/c e beta'=beta/c;
non reimporre prior indipendenti su k' e beta'. La scala comune multi-strumento si fissa in BQ-M,
non si inventa ora una nuova normalizzazione per HMI. Registrare fattori e Jacobiani.

## 5. Bersaglio e confronto con T3 storico

Con la media lineare proposta, beta è la variazione del coefficiente di Joy per unità di attività. Inferenza
bayesiana e WLS con pesi Phi sono stimatori diversi: non si convertono l'intervallo P2f o un p-value in un
Bayes factor. Per verificare il bersaglio, proiettare la media strutturale sulla matrice T3 con i pesi storici:
nel caso lineare correttamente specificato la proiezione restituisce beta. Separare la media strutturale dalla
realizzazione della componente temporale e da eventuali effetti di gruppo.

Se si usa un modello angolare non lineare, ricalcolare e nominare il contrasto/proiezione della media predittiva;
non chiamare automaticamente beta un parametro di posizione con un significato diverso. Una rampa del 20%
del coefficiente di Joy non corrisponde automaticamente a beta=-0,2*gamma0: il bersaglio si proietta sul disegno,
come nelle analisi prospettiche. Questo vale anche per il confronto con la letteratura tra cicli.

## 6. Ranking e uscite

Principale: posteriori e confronto predittivo M0/MQ, con incertezza dei punteggi. Riportare P(beta<0|MQ,dati)
e probabilità oltre un effetto operativo fissato prima (bersaglio proiettato), senza confonderle con P(MQ|dati)
o con la probabilità di un meccanismo fisico corretto. Intervalli credibili e diagnostica completi.

**Confronto principale: previsione di blocchi interni al periodo osservato**, non previsione del ciclo futuro.
Dividere i CR interi da primo a ultimo in 10 intervalli contigui, lunghezze che differiscono al piu di uno
(resto assegnato ai primi intervalli). Tutti i record nel blocco sono verifica. Escludere dalla stima anche
11 CR per lato e **tutti** i membri di ogni famiglia presente nella verifica, ovunque siano nel calendario.
Non assegnare tutti i membri al blocco del primo: altererebbe il bersaglio temporale. Ogni record ha un solo
blocco di verifica. Le osservazioni eliminate per famiglia/buffer non entrano nel punteggio di quel blocco.
Controllare prima dei fit supporto di ciclo/emisfero, rango e intervallo di attivita del training; non spostare
i confini usando gamma. Se manca un coefficiente, segnalarne la previsione dominata dalla prior.

Il buffer 11 corrisponde a |phi|^11<0,05 **solo** per |phi|=0,75; non garantisce indipendenza nella prior corrente.
Ripetere lo stesso schema con buffer 22 come sensibilita, riportando la dipendenza dal buffer e la perdita
di training. La densita del blocco integra gli stati correlati condizionati ai soli dati di training:
puo usare tempi precedenti e successivi, quindi e interpolazione temporale e non un vero forecast.
Nessuna garanzia di isolamento per persistenze vicine a uno. Stesso schema per L1/L2 e M0/MQ.
Conteggi preparatori dei blocchi gia noti (9740a7f), senza risposta: blocco 8 contiene A=4,05, training
massimo 3,35; con buffer 22 nel ciclo 25 restano 45 N/61 S. E estrapolazione in attivita anche nel confronto
interno, non eliminarla o ridisegnare il blocco dopo i punteggi. Blocco 5 ha 22 record. Riportare numerosita,
range A, supporto ciclo/emisfero e perdite per ogni blocco; non trattarli come 10 esperimenti equivalenti.
Punteggio: somma delle log-densita congiunte di ciascun blocco e differenze per blocco; non considerare i
10 punteggi come repliche certamente indipendenti per costruire un intervallo artificiosamente stretto.

**Secondario: previsione solo in avanti.** Primi 60% dei CR in training, poi quattro blocchi contigui del 10%,
con arrotondamenti deterministici da esportare nel manifesto. Rimuovere dal training i familiari di verifica;
aggiornare solo dopo il punteggio del blocco. Mostrare separatamente i blocchi del ciclo 25 per cui i k_(25,h)
non hanno supporto nel training: questo confronto include il trasferimento fra cicli e puo essere dominato
dalla prior. Non usarlo da solo come giudizio sulla pendenza dentro il ciclo. L'attivita e covariata data,
non previsione SILSO. Integrare gli stati futuri, senza condizionarli alle risposte di verifica. **Regola di confronto (rev. 5.1, 30 novembre,
concordata con Codex):** il confronto complessivo solo in avanti si dichiara soltanto con 4 blocchi su 4 validi per
entrambi i modelli (stesse soglie del §6ter: training, ESS dei pesi ≥ 100, MCSE ≤ 0,1 sulla griglia approvata). Se ne
manca anche uno si riportano le differenze e l'incertezza dei blocchi comuni, lo stato parziale e la copertura (blocchi
e record), senza classifica aggregata. **Regole del manifest (fissate il 30 novembre con Codex, prima di generarlo):**
- **Arrotondamento:** si riusa la partizione del confronto principale in dieci intervalli contigui di CR, con il resto
  ai primi intervalli. I primi sei formano il training iniziale (133 CR su 221), gli ultimi quattro (22 CR ciascuno)
  sono i blocchi in avanti b = 0–3 e coincidono con i blocchi 6–9 del confronto principale.
- **Training progressivo:** per il blocco b solo i record con CR precedente al suo inizio; buffer_cr = 0. I record di
  un blocco entrano nel training del successivo dopo il suo punteggio.
- **Famiglie:** per ogni blocco si escludono dal training tutti i record precedenti di una famiglia P1e presente nella
  sua verifica.
- **Semi (variante 3):** SMC 36_446_000 + 3000·b (passo 1000), catene 36_444_000 + 300 + 10·b.
- **Manifest e riconteggio** (`scripts/bq_forward_manifest.py`, `reviews/BQ_FORWARD_MANIFEST_20261130/`, 34/34
  controlli; riconteggio indipendente `scripts/bq_forward_manifest_recount.py` superato, con prove di manomissione).
  Il riconteggio verifica ID e ordine dei record, maschere, ordine temporale, assenza di famiglie comuni fra training e
  verifica, verifica identica ai blocchi 6–9 del principale, semi e hash.

| b | CR | training | verifica | esclusi per famiglia | celle di verifica senza training |
|---|---|---|---|---|---|
| 0 | 2229–2250 | 1262 | 102 | 0 | c25N |
| 1 | 2251–2272 | 1363 | 363 | 1 | — |
| 2 | 2273–2294 | 1724 | 395 | 3 | — |
| 3 | 2295–2316 | 2121 | 363 | 1 | — |

  Il blocco 0 verifica record del ciclo 25 nord senza training nella stessa cella: quel punteggio dipende dalla prior
  dei k_(25,N) e si riporta separatamente, come già previsto sopra. **Da fare prima di eseguirlo:** un'opzione del
  driver che usi queste maschere (`bq_forward.forward_masks`) e il riconteggio delle corse contro questo manifest.

Non sommare log-probabilità marginali di record correlati come se fossero indipendenti. Valutare la densità
predittiva congiunta o una fattorizzazione condizionata corretta; controllare l'errore Monte Carlo. Quattro blocchi
non autorizzano da soli una classifica precisa: dare differenze per blocco e incertezza, anche se non distinguibili.

Secondario, solo se il calcolo è verificato: evidenze e Bayes factor con errore numerico e sensibilità alle prior.
Non usare REML o massimi di likelihood come evidenze. Nel caso gaussiano, con covarianza C_psi e prior gaussiana
propria V_theta, l'integrazione dei coefficienti dà y~N(0,C_psi+X V_theta X^T), poi si integra sui parametri psi.
Questa identità fornisce un riferimento indipendente per i casi sintetici; la massa a beta=0 resta distinta
dalla probabilità del segno nel modello continuo.

Per ogni likelihood/struttura annidata verificata, Savage-Dickey e un secondo calcolo possibile:
BF_0Q = p(beta=0|y,MQ)/p(beta=0|MQ), solo se la prior dei parametri comuni sotto M0 coincide con quella
condizionata a beta=0 sotto MQ. Verificare identita, normalizzazioni e indipendenza proposte; non usare una
stima puntuale di densita senza errore Monte Carlo. In L1 integrare analiticamente i coefficienti per
calcolare l'ordinata condizionale e poi mediarla sul posteriore delle covarianze (Rao-Blackwell).
Un controllo che condivide campioni/covarianze non e una validazione completamente indipendente.
Ripetere i fit per le prior di beta prescritte, oppure usare pesi solo con diagnostica di sovrapposizione
ed ESS adeguati e regole fissate prima. Non riusare il posteriore tau=10 per tutte le tau senza controllo.

## 6ter. Densità predittiva del blocco per L2 e L3 (definizione prima del codice)

Trascritta da Claude il 27 novembre dalla revisione Codex di f17d230 (§2) e dalle verifiche successive
(`reviews/BQ_CV_REFERENCE_20261127/`, `BQ_CV_MASK_RECOUNT_20261127/`, `BQ_L3_TAIL_REFERENCE_20261127/`,
`BQ_PAIRED_MCSE_REFERENCE_20261127/` nel repository MWO). Rev. 5: soglie e configurazione operativa fissate per i
sintetici (voci 5, 7, 9, 11). Aggiornamento del 30 novembre, pomeriggio: riscaldamento fissato a 300 e fit
sull'intero campione a 3000 iterazioni (voce 11 e §6quater.7); il numero di particelle per i fit HMI resta aperto fino
ai riconteggi della verifica a 500 particelle sul blocco 8.

1. **Maschere.** Le stesse del §6 per ogni modello confrontato (L1, L2, L3; M0, MQ; con e senza v), salvate con gli
   ID dei record per blocco e buffer. Verificate da Codex sul disegno T3 (2485 record, 10 blocchi, buffer 11 e 22)
   senza leggere la risposta.
2. **Estrazioni dal solo training.** Per ogni blocco si campiona il posteriore dato soltanto il training (in L2 con
   le precisioni latenti del training, in L3 con i rami del training). Per ogni estrazione s si estraggono
   **congiuntamente**: coefficienti θ; stati u (e v) ai CR della verifica, condizionati al training con il calendario
   completo e i buffer; un effetto b_f per ogni famiglia della verifica, condiviso da tutti i suoi membri nel blocco.
   Le famiglie della verifica sono escluse dal training, quindi b_f ~ N(0, σ_f²) con σ_f dell'estrazione. Nessun
   latente condizionato alle risposte di verifica.
3. **Densità condizionale del record**, con m_i = X_i θ + u + s_i v + b_f e σ_i = σ0 exp(q log10(Φ_i/10²¹ Mx)):
   - L1: N(γ_i; m_i, σ_i²);
   - L2: t4(γ_i; posizione m_i, scala σ_i √(2/4)), con la precisione del residuo di verifica integrata
     analiticamente (σ_i è la SD marginale, non la scala della t);
   - L3: somma su **tutte** le preimmagini di γ_i di N(·; m_i, σ_i²), con il limite della coda del riferimento Codex
     (immagini aggiunte fino a T/S ≤ 10⁻¹²; budget esaurito → errore tecnico). Non si sceglie un ramo usando il
     tilt di verifica.
4. **Stimatore del blocco:** log[(1/S) Σ_s Π_{i∈blocco} p(γ_i | estrazione s)], con log-sum-exp. Non il prodotto
   delle medie, né la media dei logaritmi, né la somma di predittive marginali (nel riferimento Codex queste scelte
   cambiano il log score di 0,19 in L2 e di 0,05 in L3). In L1 il punteggio gaussiano analitico, con stati e
   coefficienti integrati, resta il principale; lo stimatore Monte Carlo L1 serve da controllo dello stimatore
   usato per L2 e L3.
5. **Errore Monte Carlo e degenerazione.** Per blocco si riportano l'ESS dei pesi w_s ∝ Π_i p(γ_i | s), la quota del
   peso massimo, il MCSE del log score con medie a blocchi per catena (riferimento appaiato Codex, confini delle
   catene conservati) e la dispersione fra repliche indipendenti. Soglie vincolanti: ESS dei pesi ≥ 100 e MCSE del
   log score ≤ 0,1 per blocco, valutati solo ai checkpoint della griglia approvata (voce 11); altrimenti stato
   `score_not_established` per quel blocco, non un numero. Se lo
   stimatore diretto degenera su blocchi grandi, si usa una fattorizzazione sequenziale p(y_B | train) =
   Π_j p(y_j | train, y_<j) (per esempio importance resampling/SMC), scelta e verificata su casi piccoli **prima**
   della classifica reale, mai dopo.
6. **Verifiche prima dell'uso:** L1 Monte Carlo contro il riferimento denso analitico; L2 contro la quadratura
   ridotta del riferimento Codex; L3 contro l'enumerazione congiunta su due record correlati; casi sintetici con una
   famiglia condivisa nella verifica e con stati AR(1) fortemente persistenti.
7. **Prodotti e controlli (rev. 5).** Per ogni corsa (blocco, generatore o dati, likelihood, modello, variante):
   - `META.json` (argomenti, semi, SHA dei sorgenti, stato, secondi di fit e di SMC, motivo dell'arresto);
   - `DRAWS.csv` (per estrazione valutata: catena, iterazione, semi SMC, log-densità principale e di controllo, ricampionamenti);
   - `CHECKPOINTS.csv` (punteggio, MCSE, ESS dei pesi a ogni checkpoint);
   - `DECOMPOSITION.csv` (rumore SMC contro variabilità fra le ψ);
   - `TRAINING.npz` (ψ salvate con catena e iterazione, stati ausiliari del training);
   - le maschere con gli ID dei record (manifest con SHA verificati da un checkout nuovo; CSV in LF);
   - in L3, T/S massimo.

   Ogni corsa si riconta con un controllo indipendente (`check_run.py`):
   - corrispondenza col manifest;
   - provenienza (sorgenti invariati);
   - punteggio, ESS dei pesi e MCSE ricalcolati dai contributi salvati, con i confini delle catene;
   - repliche di controllo escluse dal punteggio principale;
   - diagnostica del training.

   Il controllo per likelihood del weekend (`check_pilot_gate.py`) è **storico**: è vincolato al blocco 8, G1 r0,
   senza v, e ai checkpoint 120/160/200, e rifiuterebbe anche le diagnostiche L2 riuscite a 400. Per il disegno
   finanziato serve un controllo nuovo, coerente con il manifest e con la griglia 240/320/400 (§6quater.6).
   - Per i fit HMI il riconteggio verifica anche gli ID effettivi dei record di training e di verifica e gli hash delle
     maschere e degli input (oggi controlla la corrispondenza con il manifest, i conteggi e il seme della risposta).
   - In L3 il driver deve salvare il T/S massimo restituito dall'SMC: oggi non lo salva (§6quater.6).
   - L'esportazione nel formato prototipo `BQ_SYNTHETIC_L1_POINTWISE_V1` resta disponibile per il riconteggio esterno.
8. **Esito delle prime misure (27 novembre, sintetici,** `reviews/BQ_CVPRED_20261127/`**).** Lo stimatore diretto
   (latenti estratti, densità condizionali per record) coincide con il valore analitico L1, con la seconda strada L2 e
   con l'enumerazione L3 su blocchi piccoli, ma degenera al crescere del blocco: ESS dei pesi 277/12/2,6/1,0 per blocchi
   L1 di 7/45/111/197 record, scarto −0,03/−1,4/−2,6/−8,0 con MCSE dichiarato sottostimato. Anche integrare i latenti
   ed estrarre le precisioni L2 del blocco dalla loro prior degenera (ESS 58 già con 7 record). Per blocchi HMI di
   ~250 record serve una fattorizzazione sequenziale record per record (per esempio SMC con latenti gaussiani integrati,
   integrale unidimensionale della precisione L2 per quadratura, somma sulle preimmagini L3 per enumerazione, e
   ringiovanimento), da specificare, verificare contro i riferimenti e misurare nei costi prima del codice operativo.
   Filtri ESS ≥ 100 e MCSE ≤ 0,1 accolti da Codex come provvisori per le prove sintetiche; la loro stabilità va
   verificata con repliche. *(Cronologia: dalla rev. 5 le due soglie sono regole vincolanti, valutate solo sulla
   griglia 240/320/400; voce 11.)*
9. **Blocchi non stabiliti (rev. 5: regola confermata per il principale).** Il confronto fra candidati usa solo i blocchi stabiliti per
   **tutti** i candidati confrontati; un blocco `score_not_established` per un candidato è escluso per tutti, mai
   sostituito o ricalcolato con più estrazioni scelte guardando i punteggi. Si riportano numero, identità e
   numerosità dei blocchi esclusi. Con 8 o 9 blocchi stabiliti il confronto è **parziale**: lo si dichiara tale e si
   riporta la quota di record coperta. Sotto 8 su 10 il confronto predittivo è `comparison_not_established` e non si
   presenta una classifica. **Rev. 5: regola confermata per il confronto principale sui dieci blocchi.** Si usa
   l'intersezione dei blocchi stabiliti per M0 e MQ e si riporta quali blocchi mancano, perché e quanti record
   rappresentano. Il confronto solo in avanti (§6) richiede una regola propria per i suoi quattro blocchi, da fissare
   prima della sua corsa.
10. **Schema sequenziale (via Codex al prototipo, 27 novembre).** A ψ fisso: stato gaussiano esatto dal posteriore del
   training su coefficienti, stati ai CR del blocco e famiglie condivise nel blocco; record in ordine (CR, indice). A
   ogni record si accumula il log della predittiva media con i pesi del prefisso **prima** del ricampionamento, poi
   aggiornamento di Kalman per particella. L1: Kalman esatto (riferimento analitico). L2: precisione su una misura
   discreta di quadratura di Gauss–Laguerre generalizzata della Gamma(ν/2, ν/2), la stessa per l'integrale predittivo e
   per il campionamento condizionale (approssimazione dichiarata e misurata contro una quadratura più fine). L3: somma
   sulle preimmagini con la varianza predittiva integrata e il limite della coda. Ringiovanimento dopo il
   ricampionamento con un Gibbs a dati aumentati (z | ausiliari, ausiliari | z) che preserva la distribuzione
   condizionata al prefisso (Del Moral, Doucet & Jasra 2006). Precisione del punteggio da repliche indipendenti, non
   dalla sola ESS dopo il ricampionamento; costo e stabilità misurati fino a 395 record, il blocco HMI più grande.
   *Aggiornamento 27 novembre:* schema accettato da Codex come base per la validazione sintetica a ψ fisso; in L2 la
   misura discreta è ora una griglia uniforme in log λ (200 punti, pesi del trapezio), perché i 64 nodi di
   Gauss–Laguerre sbagliavano il log-punteggio di 0,26 sul blocco di 395 record (`docs/BQ_SMC_DEVELOPMENT_20261127.md`).
11. **Media sulle estrazioni di ψ in L2/L3 (decisione Codex, 27 novembre; configurazione operativa nella rev. 5).**
   - *Punteggio.* Per ogni estrazione s di ψ (con il suo stato del training: λ del training in L2, tilt latenti del
     training in L3), R_s stime SMC indipendenti della densità del blocco p̂_s,r; la stima per estrazione è la media
     sulla scala della densità, p̂_s = (1/R_s) Σ_r p̂_s,r (log-mean-exp). Il punteggio del blocco è
     log[(1/S) Σ_s p̂_s] (log-mean-exp). Si conservano catena, iterazione, seme della catena e semi SMC di ogni valore.
     Ogni p̂_s,r è non distorta per la densità condizionale a ψ; il suo logaritmo no, quindi non si mediano log.
   - *Errore totale.* MCSE del punteggio con medie a blocchi dentro ciascuna catena, sui contributi di densità
     riscalati (exp(log p̂_s − max)), metodo delta; questo MCSE include già il rumore SMC. Su un sottoinsieme di
     estrazioni fissato prima (per esempio un'estrazione su dieci di ogni catena) l'SMC si ripete con semi indipendenti
     per stimare quanto pesa il rumore interno rispetto alla variabilità fra le ψ, e decidere se spendere il calcolo in
     più estrazioni di ψ o in più particelle/repliche SMC.
   - *Dimensionamento e costo.* Il preventivo somma i costi dei singoli blocchi con i tempi **isolati** della
     configurazione scelta (cronologia delle stime: nota in fondo al §6ter).
   - *Configurazione operativa (rev. 5; valori dei sintetici del 27–30 novembre):*
     - **Estrazioni ψ (L2):** tetto 400, checkpoint 240, 320, 400, arresto al primo checkpoint stabilito (ESS dei pesi
       ≥ 100 e MCSE ≤ 0,1), tutto nella stessa corsa: fit e contributi già calcolati non si rifanno. Le estrazioni si
       valutano per prefissi bilanciati delle catene (ordine round-robin), con gli indici salvati. Base: sul blocco 8 a
       200 estrazioni l'ESS era 64–80 e il primo checkpoint valido per M0 e MQ è stato 320. Distribuire 200 o 240
       estrazioni lungo le catene non bastava a portare entrambi i modelli a ESS ≥ 100.
     - **SMC:** 1000 particelle, una stima per estrazione, griglia in log λ a 200 punti. Repliche di controllo: una
       stima in più per un'estrazione ogni dieci di ciascuna catena (posizioni 0, 10, 20, …). **Le repliche di
       controllo servono solo a stimare il rumore SMC e sono escluse dal punteggio principale.**
     - **Training per blocco:** quattro catene, 300 iterazioni di riscaldamento, 1500 estrazioni dopo il
       riscaldamento per catena, di cui 250 salvate con thinning 6. **I criteri del training (R̂ ≤ 1,01, ESS bulk e di
       coda ≥ 400 per ogni coordinata di ψ) si applicano alle 250 estrazioni salvate per catena.**
     - **Riscaldamento per i fit HMI: 300 (fissato il 30 novembre).** Prova S-ID su G2 con v, 300 contro 1000
       iterazioni a 1500 estrazioni con gli stessi semi delle catene: entrambe 11/11 controlli, log BF e P(β < 0)
       uguali entro l'errore Monte Carlo, nessun guadagno dal riscaldamento più lungo (`reviews/BQ_SID_WARMUP_20261130/`,
       1e5b457).
     - **Particelle per i fit HMI: aperto.** La prova 500 contro 1000 particelle con 8 estrazioni fisse
       (`reviews/BQ_SMC_PARTICLES_500_20261130/`) ha dato varianza relativa SMC ≈ 0,0046 per stima contro ≈ 1,25 fra le
       ψ. La verifica sul blocco 8 (G1, M0 e MQ, 500 particelle, stessi semi e stesso training delle corse a 1000) è
       in corso: si adottano 500 particelle solo se entrambe le corse superano il riconteggio e le soglie sulla
       griglia; altrimenti restano 1000.
   - *Solo i checkpoint della griglia (240, 320, 400) possono stabilire un punteggio.* Se la corsa si ferma prima per
     tempo o per scadenza, il prefisso bilanciato raggiunto resta salvato **solo per diagnosi** e il blocco è
     `score_not_established` per quel candidato, anche se ESS e MCSE di quel prefisso passano le soglie. Il tetto in
     ore del §6quater si applica al **tempo complessivo della corsa (fit + SMC)**. Corretto nel driver (rev. 5.1,
     743b97a): `--budget-hours` limita l'intera corsa e un prefisso fuori griglia resta solo diagnostico; il
     riconteggio lo verifica.
   - *Costi misurati:* circa 70 s per valutazione SMC sul blocco da 395 record, sia in L2 sia in L3; fit circa 6 min;
     L2 a 400 estrazioni sul blocco 8 circa 8,5 h di SMC per modello; blocco 5 (22 record) 29,8 min per le quattro
     corse, tutte stabilite a 240. Fit sull'intero campione a 3000 iterazioni: circa 14 minuti per modello (MQ 14 min
     25 s, M0 13 min 54 s). Il budget in ore si fissa nel §6quater.
   - *Cronologia delle stime di costo (superate):* il 27 novembre circa 150 s per valutazione SMC e un preventivo di
     circa 190 h-core per M0/MQ × {senza v, v HN20} × {L2, L3} a 100 estrazioni (`docs/BQ_SMC_DEVELOPMENT_20261127.md`
     §8).
   - *Regola delle decisioni automatiche:* estensioni, ammissioni e arresti dipendono solo da validità tecnica,
     precisione e tempo, mai da quale modello ha il punteggio migliore.

## 6quater. Disegno finanziato, semi ed evidenze (rev. 5, decisioni del 30 novembre)

1. **Confronto principale.** M0 contro MQ, L2, senza v, buffer 11, β ~ N(0,10²) in MQ, sui dieci blocchi del §6:
   20 corse, finanziate per prime. Il tetto in ore per blocco e modello si calcola con i tempi in isolamento, fit e
   repliche di controllo inclusi. **Il budget complessivo resta aperto** e si fissa dopo i costi effettivi dei blocchi
   5 e 6 e la prova 500/1000 particelle.
2. **Sensibilità, in quest'ordine, ciascuna con un budget proprio:**
   - L2 con v HN20, prima delle altre, perché una variazione temporale di Joy può confondersi con β;
   - buffer 22;
   - confronto solo in avanti;
   - L3 resta una sensibilità predefinita, da finanziare dopo una prova sintetica dedicata.

   Ogni analisi rimasta fuori budget si riporta come «non eseguita». Finché manca la sensibilità a v, la conclusione
   resta circoscritta al confronto senza v. Le altre sensibilità del §2 e del §4 (senza b, S8, prior di β diverse,
   v HN5) seguono la stessa regola.
3. **Semi dei fit HMI:** zona riservata 36_414_000–36_444_999 (`docs/SEED_REGISTRY.md`). La prima proposta
   (36_414_000–36_419_999, 6000 valori) non bastava: al tetto le 20 corse richiedono circa 8800 stime SMC, repliche
   incluse, e gli indici delle estrazioni salvate arrivano a 1000 per blocco. Assegnazione proposta:
   - SMC: 36_414_000 + 3000·b + 1000·r + i, con b blocco 0–9, r = 0 principale, 1 controllo, 2 riserva, e i indice
     dell'estrazione salvata (< 1000);
   - catene del training: 36_444_000 + 100·variante + 10·b + c.

   **Appaiamento intenzionale:** M0 e MQ dello stesso blocco usano gli stessi semi (numeri casuali comuni per il
   confronto appaiato, come nel driver attuale). Le repliche di controllo hanno semi distinti dalle principali.
   - **Fit sull'intero campione (punto 7):** slot dedicato 36_445_000 + 10·variante + c (c = catena 0–3). Usare b = 10
     nella formula delle catene lo farebbe coincidere con il blocco 0 della variante successiva.
   - **Varianti** (indice delle catene, 0–9): 0 principale, 1 v HN20, 2 buffer 22, 3 solo in avanti, 4 L3,
     5 senza b, 6 S8, 7 v HN5, 8–9 riserva. Altre varianti, per esempio prior di β rifittate, ricevono una zona
     dal registro al momento della loro registrazione.
   - **Riuso dei semi SMC fra configurazioni:**
     - le sensibilità sugli stessi dieci blocchi del principale (varianti 1, 2, 4, 5, 6, 7) **riusano di proposito**
       la formula SMC del principale: sono numeri casuali comuni, con risultati riportati separatamente e mai
       combinati con il principale;
     - il confronto solo in avanti (variante 3), che ha blocchi propri, usa una zona SMC propria: 36_446_000 +
       3000·b + 1000·r + i (b = 0–3);
     - le catene restano distinte per variante.
   - **Conteggi e verifica:** confronto principale con M0/MQ appaiati, 4400 semi SMC distinti al tetto, repliche di
     controllo comprese (conteggio di Codex). Ho verificato che le sotto-zone (SMC principale, catene, intero
     campione, solo in avanti) non si sovrappongono fra loro né con il driver. Prima
   del congelamento il manifest dei semi verifica l'assegnazione per fit, catena, estrazione e replica, con i riusi
   dichiarati. Il driver oggi ha le basi dei semi fisse nel codice: vanno rese parametri (§6quater.6). La proposta del
   25/11 (36_500_000 + 1000·catena) è sostituita, perché quella zona è dello studio S-ID.
4. **Evidenze.**
   - Bridge e Savage-Dickey in L1 sono un controllo secondario. Va reso esplicito che sulla verifica sintetica (30
     repliche, `reviews/BQ_BRIDGE_PAIRED_20261127/`) la dispersione osservata della differenza (0,062–0,064) supera
     di circa il 15–20% l'MCSE appaiato previsto (0,054).
   - Le evidenze L2 e L3 sono fuori dai requisiti del confronto principale.
5. **BIC:** non stabilito finché manca la giustificazione della penalità (§6bis).
6. **Modifiche al codice prima del disegno finanziato** (da fare quando nessuna corsa usa il driver, poi selftest e
   prova rapida):
   - checkpoint validi solo dalla griglia approvata;
   - prefisso interrotto solo diagnostico;
   - tetto in ore sul tempo complessivo, fit incluso;
   - salvataggio del T/S massimo in L3;
   - basi dei semi come parametri;
   - controllo per likelihood coerente con manifest e griglia;
   - riconteggio con ID e hash delle maschere e degli input per i fit HMI.

   Il selftest del nuovo driver include due casi di arresto per tempo:
   - a 236 estrazioni il prefisso resta diagnostico anche con ESS dei pesi ≥ 100 e MCSE ≤ 0,1, cioè anche quando supera
     entrambi i controlli;
   - a 240 il punteggio può essere stabilito se il checkpoint è completato entro il tetto e supera tutti i controlli.

   **Stato (30 novembre): implementate.**
   - Driver `scripts/bq_cv_psi_smc.py`: griglia, prefisso diagnostico, tetto su fit + SMC, semi come parametri,
     T/S, hash di ID, maschere e risposta nel META.
   - Nuovi script: riconteggio `scripts/bq_cv_check_run.py` (manifest, ricalcolo di maschere e ID da
     MASKS_BY_HARP, griglia, sole repliche principali, training) e controllo per likelihood `scripts/bq_cv_gate.py`
     (intersezione M0/MQ, stati full / partial / comparison_not_established con motivi e record).
   - Sviluppate in un worktree separato mentre girava il blocco 6 e integrate dopo la fine del suo runner (merge
     743b97a).
   - Selftest `scripts/bq_cv_psi_smc_selftest.py`, con i due casi di arresto sopra, 10/10 nel repository principale.
     Il primo giro nel worktree era 9/10 e ha trovato un errore sul massimo di T/S, corretto.
   - Prova rapida sul disegno HMI con risposta sintetica G0 (blocco 5, L2, M0, 40 estrazioni), ricontata contro il
     manifest in LF: lavoro, conteggi, seme della risposta, hash di maschera, risposta e ID, sorgenti. Superata
     (9390a74, `reviews/BQ_DRIVER_REV51_20261130/`).

   La bozza resta da congelare.
7. **Posteriore sull'intero campione.** P(β < 0 | MQ, dati), gli intervalli credibili e la diagnostica completa del
   §6 richiedono fit sull'intero campione, distinti dai fit di training della validazione incrociata: almeno MQ in L2
   senza v, e M0 per i confronti di posteriore. Sono un prodotto principale, con costo e diagnostica propri (stessi
   criteri del training), da includere nel budget del punto 1.
   **Configurazione fissata il 30 novembre** (prova sintetica sull'intero disegno HMI, risposta G1, L2 senza v): quattro
   catene, 300 iterazioni di riscaldamento, 3000 iterazioni dopo il riscaldamento, thinning 6 (500 estrazioni salvate per
   catena). Con 1500 iterazioni q di MQ aveva R̂ 1,011 (sopra 1,01); con 3000 MQ e M0 superano 6 controlli su 6 (q: R̂
   1,0046 e 0,9997), circa 14 minuti per fit (`reviews/BQ_FULL_POSTERIOR_HMI_SYNTH_3000_20261130`). La configurazione
   della validazione incrociata resta quella del §6ter.

## 6bis. BIC: controllo secondario, con condizioni di applicabilita

Aggiunto su richiesta dell'utente prima di qualsiasi fit BQ. Nel caso regolare classico:

BIC = -2 ell_ML(theta_hat; y) + k log n. BIC piu basso e preferito.
Definizione del contrasto: Delta BIC = BIC_MQ - BIC_M0; negativo favorisce MQ.
Sotto le condizioni dell'approssimazione, log BF_Q0 e circa -Delta BIC/2, non un'identita o una probabilita
che il quenching sia fisicamente vero. Le etichette convenzionali 2/6/10 non sono soglie calibrate per questi
cataloghi e non diventano una regola di verdetto. Le ipotesi del BIC non si riducono a una generica prior larga.

**Likelihood:** stimare per ML la densita dei medesimi record, con tutte le normalizzazioni e la covarianza
specificata, integrando gli effetti casuali u e b secondo la loro distribuzione. I coefficienti fissi si
massimizzano, non si integrano con la loro prior nel calcolo ML. Questa likelihood marginale rispetto agli
effetti casuali non e l'evidenza bayesiana, che integra anche coefficienti e iperparametri con le prior.
Non usare REML per il confronto di effetti fissi diversi, MAP, picchi posteriori, BLUP condizionati agli
stessi dati come se fossero fissi, o la log-likelihood di regioni assunte indipendenti.

**k:** dimensione nominale dei parametri stimati della likelihood marginale, non numero di latenti e non
numero effettivo della complessita predittiva. Per la proposta gaussiana attuale, se tutti sono identificabili:
4 coefficienti ciclo-emisfero + 6 parametri di covarianza/dispersione (sigma0,q,sigma_x,phi,kappa,sigma_f),
quindi k0=10 e kQ=11. Registrare l'elenco effettivo; una likelihood o una struttura diversa cambia il conteggio.
Non aggiungere un parametro per ogni stato CR o famiglia dopo averli gia integrati.
La variante con v aggiunge sigma_v,phi_v,kappa_v: k0=13, kQ=14 se identificati, e cambia anche la
verifica delle condizioni asintotiche. I conteggi 10/11 non valgono per ogni variante.

**n e asintotica:** non scegliere arbitrariamente regioni, CR o blocchi per ottenere la classifica voluta.
La dipendenza non vieta ogni BIC, ma richiede una giustificazione del regime di crescita dell'informazione.
Nei modelli misti i parametri possono richiedere penalita differenti; i blocchi temporali non sono
indipendenti solo perche li si chiama blocchi. Prima del congelamento della regola BIC documentare quale
approssimazione si applica al modello con CR/famiglie e perche; non trasferire automaticamente al nostro
modello incrociato una formula derivata per gruppi indipendenti.

Se tale giustificazione manca, marcare il BIC come **non stabilito per il modello**. Si possono riportare
-2 ell_ML + k log(N_regioni) e l'analogo con N_CR solo come **sensibilita euristica della penalizzazione**,
con quei nomi: non due Bayes factor o due BIC entrambi giustificati. Lasciare invariati likelihood, dati e k;
non aggregare i dati in un solo ramo fingendo di confrontare la stessa likelihood.

**Cancellazione delle condizioni regolari:** varianze al bordo, parametri non identificati, correlazioni
quasi unitarie e ottimi non verificati richiedono uno stato esplicito. Per esempio, sigma_x=0 rende phi/kappa
non identificati; sigma_f e sigma0 possono essere poco separabili con molte famiglie singleton. Il solo
conteggio k=10/11 non sana questi problemi. Verificare ML, curvature/identificabilita e precisione numerica;
non convertire meccanicamente Delta BIC in probabilita di modello quando l'approssimazione non e giustificata.

**Regola di lettura con penalità euristiche (rev. 6 proposta, 30 novembre; utente e Codex: L1 gaussiano è il BIC
principale del confronto M0/MQ sui dati HMI, L2 resta il confronto bayesiano robusto).** Con Δℓ = ℓ_MQ − ℓ_M0 e un
solo parametro di differenza regolarmente identificato, Δ BIC = −2Δℓ + ln n. Si riportano Δ BIC per ciascuna n
considerata (elenco da fissare prima del congelamento: N_CR = 221, ln = 5,40; N_regioni = celle CR × emisfero con
record, 394, ln = 5,98; N_record = 2485, ln = 7,82):
- se 2Δℓ > 7,82 tutte favoriscono MQ; se 2Δℓ < 5,40 tutte favoriscono M0;
- fra i due valori la preferenza dipende dalla penalità (pareggio a un estremo);
- quando vale si scrive «stesso modello favorito con tutte le penalità considerate».

Per chiamarlo BIC formale servono la giustificazione della penalità e ottimi regolari (§ sotto); altrimenti resta
«sensibilità euristica della penalizzazione». Lettura del confronto L1 rispetto alle code: regola del §00, punto 4.

**Prodotto:** tabella con modello, hash del campione, tipo di likelihood, ell_ML, elenco dei parametri/k,
regola di penalizzazione e suo razionale, n/growth regime, BIC se applicabile, stato ML/bordi/identificabilita,
Delta BIC e motivo di eventuale mancato calcolo. Verifica indipendente su casi gaussiani noti prima dei dati.
Non e previsto alcun calcolo reale di BIC finche likelihood e regola non sono congelate.

Riportare separatamente confronto predittivo, evidenze con prior proprie (se calcolabili) e BIC diagnostico.
I primi due restano quelli del §6. Le discordanze possono riflettere obiettivi diversi, prior, asintotica,
specificazione o errori numerici: non dimostrano automaticamente che i dati non distinguano i modelli.
Le conclusioni fisiche restano condizionate anche all'adeguatezza dei candidati.

Riferimenti metodologici primari consultati:
- Schwarz (1978), *Estimating the Dimension of a Model*, Ann. Stat. 6, 461–464:
  https://www.andrew.cmu.edu/user/kk3n/simplicity/schwarzbic.pdf
- Delattre e Poursat, *An iterative algorithm for joint covariate and random effect selection in mixed effects
  models*, §2.2: https://arxiv.org/html/1612.02405 (consultato il 25 novembre 2026).

## 7. Prove, diagnostica e catena

Prima dei dati: casi con beta noto nullo/negativo/positivo, famiglie note, AR(1) forte, salti di livello,
eteroschedasticità e dipendenza non modellata. Controlli di implementazione e calibrazione da simulazione sotto
le prior sono distinti dai controlli di robustezza a generatori diversi. Non estendere a BQ la validazione di M.
Obbligatori: coefficiente k(t) variabile con fase senza beta, con somiglianza crescente ad a(t); nulli con
code t4; beta vero senza v con v attivo, v senza beta, entrambe le scale 5/20;
normalizzazione/alias di L3 e campionamento discreto dei rami; confondimento sigma_f/sigma0; cicli assenti nel training. Con beta e k(t)*s indistinguibili i test
devono rivelare sensibilita/ambiguita, non imporre un recupero impossibile. Riportare frequenze di preferenza
errata sotto ogni generatore con incertezza Monte Carlo; generatori e numerosita da fissare prima dei fit reali.

Campionamento: proposta quattro catene, Rhat<=1,01 ed ESS bulk/tail>=400 per beta e parametri di scala/correlazione,
nessuna divergenza irrisolta se si usa HMC, diagnostica specifica del kernel altrimenti; controllare anche ridotte identificabilità e sensibilità alle inizializzazioni.
Impostazioni, semi effettivi, benchmark e regole di estensione delle catene da congelare con l'implementazione;
nessun limite di durata delle corse imposto da questa bozza. L'adattamento Metropolis e confinato al
warm-up; la fase salvata usa un kernel fissato. Proposte di estensione, numero massimo di estensioni e
stati di arresto tecnico devono essere fissati con il runner prima del congelamento operativo.
Con diagnostica insufficiente: esito tecnico,
non una preferenza per il modello che ha campionato meglio. Densità marginali: controllo indipendente e
precisione richiesta da fissare prima del confronto reale.

Controlli predittivi: residui/medie per CR ed emisfero, code, vincoli angolari, gruppi, relazione con flusso e
attività. Possono risultare inadeguati entrambi i candidati. Input/codice/protocolli con SHA, albero e input
conservati, output prima della lettura, riconteggio e rapporto separato. Nessun fit reale finché le scelte
aperte sono chiuse e codice/likelihood verificati. Nessuna libreria nuova installata per scrivere la bozza.

**Ambiente proposto:** numpy/scipy locali possono bastare, ma un campionatore proprio non e approvato solo
per questo. Woodbury/determinante e precisione AR(1) verificati contro Cholesky densa su sintetici; registrare
Jacobian dei parametri trasformati e differenza fra likelihood marginale ML e densita integrata bayesiana.
In L1 integrare le famiglie singleton esattamente nella diagonale, +sigma_f^2: non occorrono latenti
singleton nel Woodbury. Con u: 442+287=729 dimensioni; con u e v: 884+287=1171, sul disegno noto.
In L2, condizionatamente a lambda, la diagonale singleton e sigma_i^2*(nu-2)/(nu*lambda_i)+sigma_f^2.
NON e una t con SD sqrt(sigma_i^2+sigma_f^2). Integrando b_single, la condizionale di lambda non e piu
la semplice Gamma coniugata: o mantenere b_single per quel Gibbs o aggiornare lambda con kernel corretto.
In L3 si possono sommare le varianze gaussiane singleton nel theta latente, poi applicare il ripiegamento.
Non sommarle a una varianza gaussiana del gamma osservato.
Benchmark aee64df: accordo denso/Woodbury su risposte sintetiche e struttura reale, non verifica del sampler.
La stima circa 2 h e per un numero ipotizzato di valutazioni del caso base: slice, quattro catene, CV,
prior multiple e likelihood diverse possono richiedere molto di piu. Benchmark per valutazione != durata.

Proposta di campionatore: slice per coordinate trasformate, larghezze adattate solo nel warm-up, con stepping-out
/shrinkage verificato e Jacobiani. Numero di passi/espansioni, gestione dei fallimenti e composizione per
coefficienti/effetti da fissare con il codice. **Estensioni (rev. 5):** per ora, se il training non supera la
diagnostica, la corsa termina con uno stato di fallimento tecnico, senza estensioni. Un'eventuale estensione (per
esempio raddoppi fino a 4 volte la base) va implementata e provata sui sintetici prima dell'uso, con limite
prefissato e attivazione basata sulla sola diagnostica, mai su nuove prior o modelli. Base e semi da congelare prima
dei dati. L2/L3 richiedono
i kernel corretti sopra, non un generico "Gibbs gaussiano".
Bridge sampling opzionale: controllo su integrali gaussiani noti, quadratura ridotta e Savage-Dickey con
errori numerici; separare campioni usati per costruire la proposta e per stimare l'integrale. Se i controlli
falliscono, nessuna evidenza pubblicabile e nessun vincitore per difetto tecnico. Nessuna installazione ora.

## 7bis. Sequenza dei controlli del §7 rispetto alle due tappe (proposta di rev. 6, 30 novembre)

Il §7 colloca diversi controlli «prima dei dati». Con le due tappe del §00 la sequenza è la seguente. **Generatori,
repliche, soglie, sensibilità e regole della validazione incrociata di tutte e due le tappe si fissano nel testo
congelato, prima di vedere β;** cambia solo quando si eseguono.

**A. Già superati (sintetici, prima di questa revisione):**
- Woodbury e determinante AR(1) contro Cholesky densa (aee64df);
- predittiva a priori sul disegno (bc366aa);
- condizionale L2 contro il riferimento denso con λ non uniforme (selftest del fit sull'intero campione, 6/6);
- schema SMC contro i riferimenti L1, L2 e L3;
- riscaldamento 300 contro 1000 su G2 con v (1e5b457);
- fit sull'intero campione su G1 con 3000 iterazioni: MQ e M0 6/6.

**B. Tappa 1** (modifica del 30 novembre: P2, P3 e la diagnostica sono prerequisiti dei fit osservati; P1 è una
verifica successiva, riportata accanto ai risultati):
1. **Pacchetto P1 del §00:**
   - G0t4, nullo con code t₄;
   - G1, β = −5, con fit senza v e con v HN20;
   - G2, Joy autoregressiva senza β, con fit senza v e con v HN20.

   Copre «β nullo/negativo», «nulli con code t₄», «β vero senza v con v attivo» e «v senza β, scala 20» del §7.
2. **Controllo predittivo P2** e sua frequenza di falsi allarmi su G0/G1.
3. **Codice P3** e manifest della tappa 1.
4. **Diagnostica di campionamento** (R̂ ≤ 1,01, ESS bulk e di coda ≥ 400, nessuna estensione: fallimento tecnico)
   applicata a ogni fit della tappa 1.
5. **Decisioni di Codex (30 novembre):** G1 con v HN20 e il nullo t₄ entrano in P1 (casi 2 e 0); il generatore G0t4
   è da scrivere e provare.

**C. Dopo il primo fit, nelle finestre notturne (tappa 2), con regole fissate ora:**
- **Studio di identificabilità esteso:** generatori G0–G4 (G4: termine di Joy proporzionale all'attività, il caso
  indistinguibile da β·a·s, dove i test devono rivelare ambiguità e non imporre un recupero) e β positivo. Fit MQ senza
  v, v HN5 e v HN20. **Numerosità e regole (Codex, 30 novembre):**
  - 100 repliche per generatore (G0 gaussiano, G1–G4), fit appaiati senza v e con v HN20; v HN5 sulle prime 30;
  - in L2 la segnalazione di segno è P(β < 0) > 0,95;
  - si riportano frequenza e intervallo esatto di Clopper–Pearson al 95 %, con a parte i fallimenti tecnici e i casi
    incerti per MCSE;
  - riferimenti: 5 % per le false segnalazioni sotto il nullo, 95 % per la copertura. Se l'intervallo attraversa il
    riferimento, l'esito resta incerto;
  - la regola con il fattore di Bayes resta propria del confronto L1;
  - per G4 si riporta come cambia l'attribuzione a β fra le prior, senza chiedere il recupero di zero.
- **Altri generatori del §7:** famiglie note, AR(1) forte, salti di livello, eteroschedasticità, dipendenza non
  modellata, cicli assenti nel training, confondimento σ_f/σ0, scala di v 5.
- **L3:** normalizzazione, alias e campionamento discreto dei rami.
- **Validazione incrociata e sue sensibilità** (§6, §6ter, §6quater): 20 corse del principale, v HN20, buffer 22, L3,
  solo in avanti.
- **Evidenze e densità marginali** (bridge, Savage–Dickey) e i loro controlli: servono solo ai confronti della tappa 2;
  la tappa 1 riporta posteriori, non fattori di Bayes.
- **Controlli predittivi ulteriori del §7:** relazione con flusso e attività, vincoli angolari, gruppi.

**Lettura:** finché C non è completato, β della tappa 1 resta una stima condizionata al modello. Un esito di C che
mostri ambiguità fra β e Joy variabile si riporta accanto a β, senza ritirarlo né correggerlo.

## 8. Estensione BQ-M: requisiti prima del codice multi-strumento

- Inventario delle sovrapposizioni affidato a Claude; questa bozza non lo duplica. I cataloghi non si mediano.
- Una likelihood si fattorizza condizionatamente ai latenti e alle dipendenze dichiarate, non sulle misure
  marginali considerate indipendenti. Stessa regione a ore diverse o con prodotti diversi richiede un modello
  dell'evoluzione e degli operatori di misura, non l'identità imposta di ogni tilt osservato.
- DPD luce bianca è un confronto relativo, non uno standard assoluto magnetico. In generale lo scarto osservato
  è b_MWO(A,t)-b_DPD(A,t)+differenza fisica fra misure: non identifica b_MWO separatamente senza ulteriori ipotesi.
  Lo stesso segnale solare può essere confuso con una deriva di strumento; un ponte non garantisce che si separino.
- Fissare un riferimento risolve una convenzione di scala/offset, non dimostra che esso misuri la verità fisica.
  Parametri solari comuni e loro trasportabilità fra popolazioni sono ipotesi da controllare, non risultati.
- Simulazioni con trasformazioni che lasciano invariata la likelihood devono riconoscere la non identificabilità.
  Se posteriori/ranking sono governati dalle prior di deriva, dichiararlo; consentire «non identificato».
- Dipendenza dentro il ciclo e tra ampiezze di cicli sono due bersagli distinti. I cicli 20 e 24 in MWO sono
  parziali e HMI copre una parte del 25: non contare cinque cicli completi e indipendenti.

BQ-M richiede una specifica e validazione del calcolo proprie dopo BQ-HMI; non riabilita T3 MWO o T5.

## 9. Consegna per la revisione incrociata

Claude rivede: campione/risposta e identificabilità; famiglia della likelihood angolare e significato di beta;
prior proposte e loro predizione; trattamento delle famiglie; schema della verifica temporale ed evidenze;
ambiente/semi/costi; likelihood ML, conteggio dei parametri e applicabilita della penalita BIC (§6bis).
Poi si congela il testo prima del fit. Nests e nuovi dati complementari restano sospesi.
