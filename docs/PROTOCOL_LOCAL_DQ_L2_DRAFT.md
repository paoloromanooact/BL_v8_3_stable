<!-- Rev. 1: testo di Codex trascritto alla lettera da `reviews/QUENCHING_LOCALE_20261228/codex/RISPOSTA_L1_R1.txt`. Rev. 2 (28/12/2026):
     revisione di Claude (B1–B6) e risposte di Codex al giro 2 (`codex/RISPOSTA_L1L2_R2.txt`), testi di Codex trascritti alla lettera. -->
# Protocollo L2 — calibrazione del quenching dinamico locale

**Bozza rev. 2 · Codex (rev. 1) con le modifiche concordate al giro 2 · 28/12/2026.** Pilastro quenching HMI. Risponde alle eq. (1)–(2), al confronto locale fra le due forme dell’eq. (8) e alla previsione 3 del § 11. \(\tau_{\rm loc}\) è la scala regionale del modello con \(B_{\max}\) e pendenze medie su circa 48 h. Prima dell’apertura della risposta, congelare L1+L2, configurazioni, codice e semi dopo revisione Claude–Codex. Per L2 sono ammessi i prodotti predittivi di L0, i metadati ammessi da L0 e le mappe sintetiche.

### 1. Disegno e riferimenti

Conservare il disegno giornaliero di L0: HARP, epoche, finestre condivise, rami, emisferi, geometria di osservazione e scale di rumore. Fissare i riferimenti esclusivamente da L0 secondo L1. Per verificare l’appoggio, usare fasce di LON di \(20^\circ\) a partire da \(-50^\circ\). Nella fascia di \(T_{\rm ref}\), richiedere per ciascun gruppo confrontato almeno 10 HARP con una coppia dello stesso ramo che raggiunga i due quartili esterni (\(\le v_{25}\) e \(\ge v_{75}\)) nelle fasce di LON rappresentate da entrambi i gruppi, con \(|\Delta{\rm LON}|\le30^\circ\). Verificare di nuovo dopo i filtri sintetici e, se si apre L4, dopo quelli osservati. Riportare conteggi e perdite. I riferimenti restano fissi anche nel bootstrap.

### 2. Sequenze sintetiche e iniezioni

- **Nullo statistico.** Generare sotto M1 con \(b=0\), sia con \(a=0\) sia con il calo statico del 20%. Variare la dispersione entro HARP, includere correlazione temporale e scenari con livelli regionali prossimi a zero o negativi. Usare questi scenari per verificare il fit e misurare quanta informazione si perde con livelli deboli.
- **Nullo di sola geometria.** Per ogni sequenza L0 costruire su griglia CEA un bipolo di due concentrazioni gaussiane di flusso opposto e due concentrazioni diffuse più deboli. Usare le date, la latitudine e la longitudine della sequenza. Normalizzare il picco centrale liscio al \(T\) di progetto. Far evolvere separazione, tilt e larghezze con l’età nel ramo, e spostare il bordo della bitmap rispetto alle concentrazioni diffuse. Includere flussi bilanciati e sbilanciati, geometria speculare e bordo est/ovest asimmetrico. Le ali devono attraversare 100 G e una parte delle sequenze deve poter perdere il requisito dei 20 pixel. Includere scenari in cui campo e geometria coevolvono per effetto della stessa età di ramo. La legge di tilt e separazione dipende dall’età e dalla geometria assegnata, senza moltiplicatore dinamico. Registrare prima del congelamento ampiezze, distribuzioni, frazioni di scenario e controlli di realismo sui soli predittori L0. Salvare per ogni sequenza sia il dipolo sintetico prima delle soglie sia quello misurato dopo le soglie.
- **Perturbazioni congiunte.** Per ciascuna sequenza sintetica conservare la versione pulita e produrre versioni perturbate delle stesse mappe. Combinare errore di guadagno per mappa ed errore spazialmente correlato sulle concentrazioni e ai bordi della bitmap. Fissare le ampiezze prima del congelamento, verificando a valle le due scale L0 di \({\rm SD}(\delta\ln T)\). Per \(|{\rm LON}|\ge20^\circ\) includere anche uno scenario con scala globale raddoppiata come prova di sensibilità. Perturbare ogni mappa una sola volta per replica. Ricalcolare congiuntamente \(T,T',\dot T,d,\sin\gamma,e,e_{\rm pix}\) e la validità con le routine L0/P1. Tenere fissi i rami da USFLUX di L0. Una mappa che perde la validità BL può ancora concorrere alla derivata, come in L1.
- **Cali noti.** Applicare \(q\) al livello firmato sintetico prima di aggiungere la discrepanza geometrica e l’errore congiunto. Operativamente, alla risposta rimisurata della sequenza nulla aggiungere \(\mu_{ir}G[q_{\rm inj}(T_{\rm pulito},\dot T_{\rm pulito})-q_{\rm nullo}(T_{\rm pulito})]\), dove \(\mu_{ir}\) è il livello assegnato alla sequenza. Conservare predittori e selezione delle mappe perturbate. È un’iniezione sulla risposta, mentre il nullo geometrico passa integralmente dai pixel. Includere \(\Delta=20\%\), N–S a \(20/0\) e \(0/20\) punti, uguaglianza N–S a calo 0 e 20%, e differenza fra rami di 0 e \(\pm10\) punti. Per i nulli geometrici conservare anche le differenze apparenti prodotte dalla sola procedura di misura.

- **Livelli e dispersione** (giro 2, B2): «Usare la distribuzione firmata aggregata delle 1.938 efficienze regionali R1 già viste come
  riferimento per μ_ir, senza abbinare le singole HARP a L0. Dichiarare l'uso di R1 e mantenere chiuse le risposte giornaliere di L.
  Fissare SD del tilt entro HARP a 5°, 10° e 15°, con correlazione temporale prefissata. Usare il maggiore dei P95 dei nulli
  mantenuti.»
- **Leggi di evoluzione** (giro 2, B3): «Includere geometria costante, evoluzione nominale e sensibilità a tempi dimezzati e
  raddoppiati. Nello scenario nominale, durante l'emersione la separazione est–ovest cresce da circa 20 a 45 Mm in due giorni e il
  tilt medio passa da quasi nullo a una relazione di Joy dipendente dalla latitudine. Congelare prima della campagna la legge
  numerica, l'origine dell'età e il proseguimento nel decadimento.» Fonti indicate da Codex: Schunker et al. 2019
  (arXiv:1903.11839), Schunker et al. 2020, § 3 e Fig. 3 (valori medi del campione di riferimento). **Verifica di Claude sul testo (28/12):** Schunker et al. 2020, A&A, «Average
  motion of emerging solar active region polarities: II. Joy's law», § 5 e Fig. 3: separazione est–ovest 20,3 ± 0,6 Mm
  all'emersione e 44,7 ± 1,4 Mm due giorni dopo; § 3 e Fig. 2: tilt all'emersione 1,8° ± 2,2°, legge di Joy evidente circa due
  giorni dopo. Campione: 153 regioni emergenti, flusso massimo mediano 4,6·10²¹ Mx (regioni piccole: per regioni più grandi la
  scala temporale può essere diversa, motivo in più per le sensibilità a tempi dimezzati e raddoppiati).

- **Realismo del generatore: confronto con L0-A1** (Codex, giro 1 di L0-A1, 28/12): «Prima del congelamento, confrontare per ramo le
  distribuzioni osservate e sintetiche di R e della pendenza relativa al massimo direzionale su 48 h. Usare osservabili confrontabili
  con USFLUX e AREA_ACR, lo stesso campionamento orario, le stesse maschere di disponibilità e qualità e le stesse regole L0-A1.
  Riportare copertura e scarti. Dove manca un analogo sintetico confrontabile, dichiarare il confronto indisponibile. Il confronto
  informa la scelta documentata degli scenari geometrici. È descrittivo e non costituisce una soglia di accettazione di L2 né una
  calibrazione di Ṫ o τ_loc.» Osservato: `docs/PROTOCOL_LOCAL_DQ_L0A1.md`, `results/LOCAL_DQ_L0A1/`.

### 2b. Costo (giro 2, B1)
«Prima del congelamento, cronometrare su sintetici l'intera pipeline alla concorrenza prevista, inclusi fit, bootstrap, I/O e ripresa.
Tetto complessivo di 48 ore di parete, pilota incluso. Ammettere 200 geometrie × 5 perturbazioni in calibrazione, registrando la
variabilità del P95 per blocchi di geometria. In verifica usare 1.000 geometrie nuove e indipendenti, una perturbazione ciascuna, per
mantenere interpretabili le soglie 62/1000 e Wilson. Riutilizzare le misure per le iniezioni che cambiano solo la risposta. Ammettere
griglie compatte dopo un confronto con griglie a dimensione reale su casi sintetici prefissati, verificando T, T′, e, e_pix e
validità. Se il preventivo supera il tetto, ridurre gli scenari secondo una priorità fissata prima della campagna e mantenere le
repliche.» Stima di partenza: 2.000 passaggi completi a 20–50 ms/mappa ≈ 170–426 ore-core, prima dei fit.

### 3. Calibrazione e apertura

Usare per ogni scenario 1000 repliche di calibrazione e 1000 repliche indipendenti di verifica. Fissare la soglia primaria al maggiore dei P95 della statistica direzionale fra i nulli di calibrazione, assegnando statistica zero se \(\hat b\le0\). Costruire gli intervalli con bootstrap per HARP, mantenendo intere le sequenze e assegnando un’identità distinta a ogni copia ricampionata. Calibrare gli intervalli al 95% sulle repliche di calibrazione, includendo il controllo della copertura vicino ad \(a=0\). Usare 2000 ricampionamenti per gli intervalli L4. Registrare separatamente errori di fit, stime al bordo e assenza di supporto. Nei calcoli di potenza, tutti questi casi contano come mancati recuperi.

In verifica, richiedere **al massimo 62/1000** falsi favori per ogni nullo, falsi contrasti N–S a parità di calo e false equivalenze alle frontiere \(\pm10\). Applicare la stessa tolleranza alle mancate coperture degli intervalli nominali. Per un recupero richiedere **limite inferiore di Wilson bilaterale al 95% ≥ 80%**. I recuperi sono il favore nella direzione prevista a \(\Delta=20\%\), un intervallo N–S interamente dalla parte corretta a \(\pm20\) punti e un intervallo fra rami interamente dentro \((-10,+10)\) a differenza zero. Verificare separatamente ciascun esito. Se fallisce la calibrazione, esito «non calibrato». Se passa la calibrazione ma manca il recupero, esito «non decidibile per potenza». In entrambi i casi quel verdetto resta chiuso. Un esito favorevole resta condizionato alle geometrie simulate.

### 4. Minimo \(\tau_{\rm loc}\) rilevabile alle giornaliere

Fissare \(a>0\) per un calo statico del 20% tra P25 e P75 di \(T\), usando le epoche di riferimento L0. Con \(x_p=T_p/2000\,{\rm G}\), usare \(a=0{,}20/(0{,}80 x_{75}^2-x_{25}^2)\). Se il denominatore è non positivo, dichiarare quello scenario non realizzabile al contrasto prescritto. Iniettare \(b=a(\tau_{\rm loc}/{\rm giorno})^2\) per \(\tau_{\rm loc}\in\{0{,}25;0{,}5;1;2;4;8;16\}\) giorni. Riportare per ogni punto il calo indotto, la potenza e l’intervallo di Wilson con entrambe le scale L0. Il minimo è il primo punto della griglia con limite inferiore ≥ 80% e calibrazione valida. Se nessuno passa, riportare «soglia non raggiunta fino a 16 giorni negli scenari simulati». A \(a=0\), ripetere agli stessi valori numerici di \(b\) e riportare \(b,\Delta\) e potenza.

Separatamente, misurare con quale frequenza la regione congiunta per \((a,b)\) consente un intervallo finito e calibrato di \(\tau_{\rm loc}\). I risultati quantificano la sensibilità sul disegno giornaliero e sulle pendenze a 48 h. La sensibilità alle variazioni all’interno di quella finestra richiede un protocollo dedicato.

### 5. Prodotti

Salvare in `results/LOCAL_DQ_L1L4/` configurazione, impronte degli ingressi, tabella dei semi, esiti per replica, conteggi di supporto, calibrazione, curve di potenza e decisione per ciascun contrasto. Usare una fascia di semi dedicata, verificata e registrata prima del congelamento. (Giro 2, B4) «Le campagne proseguono giorno e notte fino al completamento, entro il tetto di costo, con una sola corsa pesante alla
volta e ripresa per scenario e replica.»
### 6. Sequenza (giro 2, B6)
«Pilota sintetico di costo → griglia definitiva e ACCETTO → congelamento L1+L2 → implementazione e revisione di
`scripts/local_dq_l14.py` → congelamento di codice, configurazione e semi → campagna L2 → apertura L4 solo per i contrasti che
superano calibrazione e potenza.» Il riconteggio indipendente degli esiti di L2 è di Codex, rivisto da Claude (distinguere il primo
τ_loc rilevabile sulla griglia dalla possibilità di stimarlo con un intervallo calibrato e finito).
