# Protocollo P11c — analisi congiunta calibrata HMI 03 + MWO ≤ 2009 per l'eq. (8) e τ (bozza rev. 2, 27/12/2026)

**Stato:** bozza di Claude (sessione autonoma P11). Rev. 1 → Codex MODIFICO al giro 1 (`reviews/P11_DATI_FISSI_20261227/RISPOSTA_CODEX_P11C_PROTOCOLLO_R1.txt`,
11 punti): i testi sostitutivi di Codex sono trascritti integralmente (segnalati con «[Codex g1, n]»); il resto è di Claude. Non
congelata. Si congela solo dopo: doppio riscontro e revisione degli esiti di P11b, **decisione D2 di Gianluca**
(`reviews/AUTONOMA_20261227_P11/DECISIONI_PER_GIANLUCA.md`), verifica del costo (§ 9), ACCETTO di Codex su protocollo e codice,
controllo indipendente di Codex rivisto da Claude.
**Fonti vincolanti:** piano P11 (giro 2 di Codex, punto 2), requisito di Gianluca (`REQUISITO_GIANLUCA_20261227.md`), **modifica
dichiarata del § 16** (`DECISIONE_GIANLUCA_P16_20261227.md`, prevale), P11b rev. 4 (§§ 4–6, 8), P11a (`ESITO_P11A.md`).
**Punti della nota:** § 3 eq. (8) nelle due forme — ε_BL = f(T) (eq. 1, 18) contro ε_BL = f(T, τṪ) (eq. 2, 19) — e stima di τ
(eq. 2, 4, 17); § 7.1 test 1, eq. (18)–(19); § 12 eq. (24); § 9.7 robustezza.

## 0. Natura [Codex g1, 1]

L’analisi è post hoc rispetto agli esiti storici di A-T-V e A-L. Gli accessi osservati di P10b su HMI 03 e di B1 restano chiusi. I valori marginali di Λ₂₁ per i due disegni P11 e il guadagno del congiunto restano da misurare. Dichiarare in ogni testo quali esiti erano già noti.

## 1. Dati, modelli, verosimiglianza, rumore

- **Dati:** HMI 03 C2 e MWO ≤ 31/12/2009 C2, celle identificate dal manifest congelato P11b-1, con verifica delle 255 HMI e 519 MWO
  prima del lancio; predittori, supporti e aggregazione A con pesi di flusso del manifest.
- **Modelli (piano P11, giro 2, punto 2):** M0: a_k = b_k = 0 per entrambi; M1: a_k ≥ 0, b_k = 0; M2: b_k = a_k τ² con **un solo τ**;
  composizione e a_k propri di ciascun catalogo (k = H, W); denominatore regionale D_k = 1 + a_k T² + b_k Ṫ², media iniettata prima
  dell'aggregazione (P11b § 2, § 6 rev. 4); c_k = a_k T_*,k²/(1 + a_k T_*,k²) con T_*,k del proprio R1.

Con Ṫ al giorno e τ in anni, usare \(b_k=a_k(365{,}25\,\tau)^2\) nel denominatore. Se si pubblica \(b_k=a_k\tau^2\), usare Ṫ annualizzata e dichiarare entrambe le unità. Verificare la conversione sul riferimento HMI 03 di P11a § 4, dove \(c_H=0{,}10\) e \(\delta_H=0{,}20\) danno circa 2,9494 anni. Sotto M0 τ è indeterminato. Sotto M1 con almeno un \(a_k>0\) vale zero.

- **Verosimiglianza:** gaussiana C2 con covarianza della famiglia di rumore di ciascun catalogo, ristimata per REML con la procedura
  «Addestramento» di P11b § 4 sull'intero C2 (forma chiusa); modulo unico `scripts/eq8_p11_joint.py`.
- **Rumore nelle repliche e sul dato [Codex g1, 2]:**

Fino alla decisione D2 vale il COMPITO. Ripetere scelta per blocchi e ristima in ogni replica e sul dato con la stessa regola P11b §§ 4–6. Se Gianluca autorizza A, fissare la coppia adottata, ristimare per catalogo in ogni replica, ripetere il controllo di stabilità a parametri di blocco fissi e rifare le uscite principali sulle stesse risposte con la famiglia alternativa ristimata. Dichiarare la calibrazione a famiglie fissate, senza attribuirle il livello della procedura adattiva o una copertura condizionata all’evento di selezione. Se autorizza anche B, congelare chiavi appaiate, scenari nulli e M2, denominatori e intervalli delle differenze di livello e copertura. B sulle sole nulle misura il livello e lascia scoperta la copertura a τ finito. C resta esclusa dalla calibrazione primaria.

Per lo scenario 13 ricostruire i residui R1 M1 nel processo isolato autorizzato, con la procedura congelata e verifica delle impronte. Vietata l’esportazione di risposte, residui individuali e coefficienti osservati. Se occorre rileggere \(y\) per generare i sintetici, registrare prima in `ACCESS.json` il titolo di accesso e le operazioni consentite. In assenza di autorizzazione sufficiente sospendere quel passaggio.

## 2. Statistiche frequentiste (eq. 18–19), inversioni, O2, O3

**Λ₂₁ e Λ₁₀ congiunti [Codex g1, 5].**

Per Λ₂₁ usare M0 e tutte le M1 pertinenti, per Λ₁₀ solo M0. Massimizzare a τ comune prima del confronto, includendo assi, origine e chiusura. Sotto dipendenza massimizzare la log-verosimiglianza congiunta. Usare un reticolo identico per osservato e repliche, arricchito prima della corsa con tutte le verità previste. Vietati nodi aggiunti in funzione della verità della singola replica.

Con 999 calibrazioni usare il 950° ordine, indice 949 a base zero, e rifiuto stretto. Evitare `higher(0,95)` che restituisce il 951°. Per ciascuna nulla riportare \((1+\#\{\Lambda_{\rm cal}\ge\Lambda_{\rm oss}\})/1000\), intervallo binomiale Monte Carlo e massimo dei p, con estremi simultanei per il massimo. Congelare prima delle corse l’ordine critico definitivo. Per dimostrare livello ≤5% con limite superiore simultaneo propongo il 990° su 999 come margine prudenziale del pilota, dichiarando separatamente il p e la regola di decisione. Nessuna riscelta dopo la verifica.

Registrare nel manifest le famiglie di confronti e i divisori Bonferroni. Per il livello contare tutte le verifiche scenario × nulla × statistica × disegno che sostengono la dichiarazione. Usare Clopper–Pearson superiore simultaneo ≤5% su verifiche nuove. Per la potenza usare il limite inferiore simultaneo sulle curve dichiarative. Riportare per Λ₂₁ le curve M2 e per Λ₁₀ le curve M1 a c crescente, con MDE80 primo e stabile, ricadute e nodi mancanti secondo P11a § 5. Discriminazione solo con livello verificato e limite inferiore simultaneo ≥80% nello scenario dichiarato. Per una decisione unica basata su più test calibrare anche la regola complessiva. Registrare separatamente la falsa attribuzione sotto M3/M5 e la selezione BF.

Regola adottata in questa rev. 2 (proposta di Codex): **soglia decisionale = massimo, sulle nulle pertinenti, del 990° valore ordinato
su 999 repliche di calibrazione**, rifiuto stretto; p calibrato per nulla al 950°/1000 come sopra, riportato separatamente.

**Inversioni (Neyman) per τ e per gli effetti [Codex g1, 6].**

Per \(q\in\{\tau,a_H,a_W,b_H,b_W,\delta_H,\delta_W\}\) usare \(R_q(q_0)=2[\sup_\Theta\ell-\sup_{\Theta:q=q_0}\ell]\). Profilare in entrambi i massimi tutti i disturbi ammessi, con identica procedura di rumore. Invertire al 90% per τ e al 95% marginale per ciascun effetto. Conservare componenti disgiunte, assi, estremi aperti e code illimitate. Distinguere il limite unilaterale O2.

Per ogni \(q_0\) congelare prima di leggere il dato una griglia di verità compatibili dei disturbi. Per τ includere origine, entrambi gli assi, coppie interne simmetriche e asimmetriche, ampiezze deboli e forti, generatori e dipendenze pertinenti. A ∞ parametrizzare in \(b_H,b_W\) con \(a_H=a_W=0\). Calibrare al massimo dei quantili per configurazione oppure invertire il massimo dei p Monte Carlo. Usare la stessa regola su ogni verifica indipendente. Dichiarare la copertura sul reticolo verificato. Il profilo vincolato del dato può servire da controllo aggiuntivo dopo l’apertura.

Includere fra i nodi tutte le verità di verifica e conservare ulteriori verità intermedie per controllare una regola di interpolazione congelata e riprodotta nelle repliche. Senza tale regola riportare soltanto l’insieme dei nodi accettati. Verificare copertura per verità e disturbi, con numerosità e intervalli simultanei. Il limite inferiore 0,85 documenta una tolleranza di cinque punti sul 90% nominale. Per dichiarare copertura almeno 90% richiedere limite inferiore simultaneo ≥0,90 e dimensionare di conseguenza calibrazione e verifica.

Testare separatamente l’origine comune nel profilo congiunto con la stessa costruzione calibrata. Se ammessa, τ è indeterminato e si conserva l’intero dominio compatibile. Se l’insieme arriva al bordo numerico riportare l’eventuale limite dal lato risolto, il livello e il bordo raggiunto. Un solo catalogo con \(a_k=0\) permette l’identificazione tramite l’altro.

Attuazione (Claude): un **reticolo comune di verità** serve tutte le inversioni, perché ogni replica generata a θ₀ = (c_H, c_W, τ)
calibra R_q in q₀ = q(θ₀) per ogni q: c_H, c_W ∈ {0; 0,05; 0,10; 0,25; 0,45}, τ ∈ {0 (M1); 0,25; 0,5; 1; 2; 2,9494; 5; 10 anni} e la
chiusura a ∞ (a = 0, b_H, b_W ai valori di δ_H = δ_W ∈ {0,1; 0,2}), più l'origine: 5 × 5 × 8 + 4 + 1 = 205 verità, 500 repliche di
calibrazione ciascuna; per τ, c_H, c_W l'insieme è esatto sui nodi; per δ_k e b_k (funzioni derivate) il vincolo q = q₀ si attua sui
nodi di analisi del profilo con |q − q₀| entro la semiampiezza del passo del reticolo di analisi (dichiarato) e si riporta l'insieme
dei nodi accettati. Verifica indipendente della copertura: 8 verità (di cui 3 fuori nodo) × 1000 repliche nuove.

**O2 e guadagno appaiato [Codex g1, 7].**

Per ciascun \(d\) della griglia usare \(R_{\rm up}(d)=2[\sup_\Theta\ell-\sup_{\Theta:\delta_H\ge d}\ell]\), profilando anche \(a_W\) e τ comune. Calibrare e verificare per \(d\) sul confine e su verità interne \(\delta_H>d\), includendo ampiezze H/W diseguali, asse W nullo e chiusure compatibili. Usare il caso peggiore verificato. Riportare il più piccolo d per cui quel nodo e tutti i superiori sono rifiutati. Se manca la cascata riportare «nessun margine dichiarabile». Esplicitare il reticolo sul quale vale il limite al 95%.

Per O2 misurare sotto M1 primaria \(c_H=c_W=0,10\) la frequenza della cascata che esclude \(\delta_H\ge0,20\). Richiedere livello verificato e limite inferiore simultaneo ≥80% per superare O2. Sulle stesse risposte HMI eseguire l’inversione HMI 03 sola con proprie soglie calibrate e verificate. Riportare per entrambi i disegni frequenza di successo, tabella appaiata dei quattro esiti, differenza in punti percentuali con intervallo appaiato e distribuzione dei limiti, compresi i casi senza limite. Ripetere per le sensibilità di \(c_W\). Tenere separati i riferimenti storici A-T-V 01b e 09.

Griglia: d ∈ {0,10; 0,15; 0,20; 0,25; 0,30; 0,40; 0,50}; verità di confine e interne dal reticolo comune più le coppie a δ_H = d
esatto (c_H = 0,10; c_W ∈ {0; 0,05; 0,10; 0,25}); 500 repliche di calibrazione per verità di confine non già nel reticolo.

**O3 e copertura [Codex g1, 8].**

Selezione con \(\log_{10}BF_{21}>1\) primario. Identificazione per i quattro prior A-T a \(c_{\max}=0,5\) con ampiezza 5–95% in log₁₀ τ ≤ metà della corrispondente ampiezza del proprio prior per ciascuno, mediane entro 0,15 dex dalla primaria e profilo congiunto \(\Delta\log L\le3\) lontano da origine comune, limiti degeneri e bordi numerici. Verificare inoltre l’insieme di Neyman sul dato. Conservare le altre 14 combinazioni come sensibilità.

Per scenario M2 a τ comune calcolare la frequenza di selezione e identificazione congiunte su tutte le repliche, contando le non selezionate come insuccessi. Per O3 richiedere limite inferiore Wilson 95% ≥80%. Riportare copertura 5–95% di τ su tutte, sulle selezionate e sulle selezionate identificate, sempre con denominatore. Nell’ultimo gruppo primario richiedere almeno 50 casi e Wilson bilaterale con estremo inferiore ≥0,80 e superiore ≥0,90. Indicare scenari validati e falliti, verità fuori supporto e frequenze di falsa identificazione. Con τ discordanti riportare separatamente le due verità e la diagnostica di incompatibilità. Manca un τ comune vero per calcolare la copertura ordinaria.

## 3. Uscite bayesiane (requisito di Gianluca, punti 1–3)

- **Prior:** P(M0) = P(M1) = P(M2) = 1/3; c_k indipendenti uniformi su (0, c_max), c_max ∈ {0,3; 0,5 (primario); 0,8}; τ | M2
  log-uniforme su 0,1–5 anni (primario), 0,1–2, 0,5–10, 0,05–10, 1–5, 1–10.

**Evidenze [Codex g1, 3].**

Incrociare tutti i 3 massimi di \(c_k\) con i 6 supporti di τ. Per ciascuna delle 18 combinazioni usare un unico τ in M2 e prior propri normalizzati, identici fra modelli per i parametri condivisi. Congelare anche la misura di integrazione dei coefficienti di composizione. Se si usa la composizione profilata con rumore REML inserito, denominare i risultati «pesi normalizzati da verosimiglianza profilata» e dichiarare l’approssimazione nelle percentuali e nei BF. Per le evidenze marginali integrare la composizione con prior propri comuni, esplicitando il trattamento del rumore stimato.

Usare \(Z_j=\int L_{HW}(D\mid\theta_j,\widehat\Sigma)\,\pi_j(d\theta_j)\). Il prodotto degli integrali per catalogo a τ fissato è ammesso solo con covarianza diagonale a blocchi e prior fattorizzabili. Con dipendenza usare la stessa densità congiunta, determinante e termini incrociati inclusi, per profili, evidenze, posteriori e simulazioni. Congelare prima delle corse come trattare η e segno nell’inferenza. Se trattati per sensibilità, riportare separatamente tutte le uscite per ciascuna ipotesi e verificare la procedura adottata sotto ogni generatore. Il caso peggiore delle soglie frequentiste non definisce una probabilità posteriore.

Applicare integralmente gli arresti P11b § 5 per duplicati, carichi ingiustificati e fallimento del livello sotto dipendenza.

- **Uscite per replica e osservate:** P(M0|D), P(M1|D), P(M2|D) e P(M0|D) + P(M1|D) in % per le 18 combinazioni; log₁₀ BF₂₁, BF₁₀;
  per τ | M2: mediana, quantili 5–95 %, intervallo centrale 95 %, P(τ > 0,5), P(τ > 1), P(τ > 2 anni) accanto ai valori del prior;
  per a_k (c_k), b_k e δ_k sotto M1 e M2: mediana, deviazione standard posteriore (1σ), intervalli 5–95 % e 95 %. Ogni probabilità è
  «condizionata ai prior e al modello di rumore».

## 4. Scenari sintetici [Codex g1, 4]

Congelare un manifest con una riga per combinazione effettivamente eseguita, indicando generatore H/W, media, \(c_H,c_W,\tau_H,\tau_W,\delta_H,\delta_W\), unità, errore del proxy, dipendenza, ruolo, numerosità e chiavi delle repliche. Distinguere le curve a δ_H fissato da quelle a τ comune fissato. Convertire con P11a § 4 e registrare i nodi irrealizzabili. Sull’asse \(c_H=0\) a τ finito vale \(\delta_H=0\).

Riprendere i 13 generatori P11b § 6, compresi G1, 11 e 12 asimmetrici, 13 semiparametrico e gli stress di entrambi i segni a η=0,25 e 1 anche quando si adotta il prodotto indipendente. Dichiarare per ogni generatore quali nulle, alternative e inversioni copre. Includere M0, M1 simmetriche, assi e coppie positive diseguali, M2 comune, M2 discordante (1,3) e (3,1) anni, chiusura di sola derivata con \(b_H,b_W\) espliciti. Incrociare il riferimento \(\delta_H=0,20\) con \(c_W=0,0,05,0,10,0,25\) a \(c_H=0,10\).

Specificità separata per M3 con ritardo 3 CR e M5 con memoria esponenziale κ=5 CR secondo P10b, più concorrenti con termine dinamico attivo. Fissare denominatori, normalizzazione, condizioni iniziali, supporti, ampiezze e regola di falsa attribuzione. Per l’errore del proxy congelare sorgente, ampiezza, correlazione, trasformazione e ricalcolo congiunto di T e Ṫ, distinguendo predittore generatore e predittore usato dal fit. Verificare separatamente errore H, W ed entrambi sotto M1 e M2. Documentare la disponibilità della serie MWO e la compatibilità con i supporti P11b-1 prima di dichiarare applicabile E2.

**Matrice proposta (Claude, da congelare nel manifest):**
- **Nulle (999 calibrazione + 1000 verifica ciascuna), 17 per Λ₂₁:** sotto il generatore 1, M0 e M1 (c_H; c_W) = (0,05; 0,05),
  (0,10; 0,10), (0,25; 0,25), (0,45; 0,45), (0; 0,10), (0,10; 0); sotto i generatori 2, 3, 7, 8, 13: M0 e M1 (0,10; 0,10). Le 6 M0
  sono le nulle di Λ₁₀. Generatori 5 (G1), 6, 9–12: M0 e M1 (0,10; 0,10) con 1000 sole verifiche (livello sotto errata specificazione).
- **Alternative (1000 ciascuna, generatore 1 salvo indicazione):** curva a δ_H ∈ {0,05; 0,10; 0,20; 0,30; 0,50} con c = (0,10; 0,10);
  curva a τ comune ∈ {0,25; 0,5; 1; 2; 3; 5} anni con c = (0,10; 0,10); δ_H = 0,20 incrociato con c_W ∈ {0; 0,05; 0,25};
  asimmetriche (0,25; 0,05); τ discordanti (1; 3) e (3; 1) anni; chiusura di sola derivata (b_H, b_W a δ = 0,2); M3 (ritardo 3 CR) e M5
  (memoria esponenziale κ = 5 CR) come P10b, da soli e con termine dinamico attivo a δ_H = 0,20; errore del proxy H, W ed entrambi sotto
  M1 (0,10; 0,10) e M2 δ_H = 0,20 (E2 di P10a per HMI; per MWO da documentare la disponibilità, altrimenti «non applicabile»);
  M2 δ_H = 0,20 sotto i generatori 2, 5, 7, 8, 13.
- **Inversioni:** reticolo comune del § 2 (205 × 500) e verifiche (8 × 1000); O2 (verità di confine aggiuntive, ≤ 12 × 500).
- **Affidabilità:** 18 miscele × 1000 dal generatore 1 + 18 × 3 × 200 dai generatori 2, 7, 13 (indice di modello estratto
  indipendentemente, parametri dal prior).

## 5. Affidabilità ed etichette [Codex g1, 9]

Per ciascuna delle 18 combinazioni generare dalla miscela corrispondente e ripetere con i generatori alternativi congelati. Un eventuale riuso richiede estrazioni effettivamente condivisibili e tracciate. Valutare separatamente M0, M1, M2 e M0+M1, classi \([0,0,1),\ldots,[0,9,1]\), conteggi, previsione media, frequenza vera, scarto vero meno previsto, Wilson 95%, Brier con errore Monte Carlo e quota in classi con meno di 30 casi. Tenere distinti i generatori. Con campionamento stratificato usare pesi della miscela e ricampionamento per strato. Per usare direttamente il modello binomiale nelle classi estrarre indipendentemente anche l’indice di modello.

Per le etichette propongo tolleranza assoluta di 10 punti percentuali, da approvare prima della corsa. Costruire intervalli simultanei per lo scarto sulla famiglia prefissata di prior × generatori × eventi × classi, includendo la variabilità della previsione media. «Non affidabile» se almeno una verifica adeguatamente popolata mostra uno scarto incompatibile con zero. «Calibrato» se in tutte le verifiche richieste n≥30, l’intervallo contiene zero ed è contenuto nella tolleranza. «Nominale» negli altri casi, indicando scarsità o precisione insufficiente. Riportare anche Wilson puntuale. Verificare prima del congelamento che la numerosità consenta di raggiungere la precisione richiesta.

Per ciascuna altra uscita registrare bersaglio, verifica, tolleranza, denominatore, famiglia, esito ed etichetta. Per stime puntuali e 1σ riportare sui sintetici errore, dispersione empirica e confronto con la dispersione posteriore. Per gli intervalli verificare la copertura al livello pertinente. Le probabilità di superamento richiedono verifica per il relativo evento. Dove manca una verifica specifica usare «nominale». Una verifica fallita dà «non affidabile». Un impedimento numerico dà «indisponibile» con motivo.

Tolleranza adottata in questa rev. 2 (proposta di Codex): **10 punti percentuali** assoluti.

## 6. Accesso osservato (P11d) e modifica del § 16

- **Modifica dichiarata del § 16 (decisione di Gianluca del 27/12/2026, prevale):** per P11c–P11d si riportano **sempre**, sul dato
  osservato, stime ed errori di a_k, b_k, δ_k e τ (mediana, 1σ, intervalli 5–95 % e 95 %, intervallo calibrato per inversione), con
  etichetta di affidabilità e la frase **«τ non identificato sul dato»** quando O3 o l'identificazione falliscono (origine ammessa,
  insiemi illimitati o bordi). Le etichette e i criteri O1–O3 restano calcolati e riportati; la modifica riguarda l'accesso alle stime,
  non la loro lettura.

**Condizioni di accesso e uscite [Codex g1, 10].**

Congelare dopo doppio riscontro e revisione P11b, decisione D2, verifica del costo, ACCETTO sul protocollo e sul codice, controllo indipendente di Codex rivisto da Claude. In P11d completare calibrazione, verifica sintetica indipendente, riconteggi concordi e ACCETTO di Codex sul verbale prima della lettura osservata. Registrare in `ACCESS.json` impronte, colonne, processo, operazioni autorizzate e ricevute. Per ciascuna uscita congelare condizioni numeriche, dipendenze, verifica richiesta e conseguenza dell’insuccesso. Gli arresti del congiunto per dipendenza restano vincolanti.

All’accesso autorizzato riportare sempre, anche se O2 o O3 falliscono, \(a_k,b_k,\delta_k,\tau\) con mediana, deviazione standard posteriore, intervalli centrali 5–95% e 95%, insiemi d’inversione e limiti ai bordi con livello. Sotto M1 \(b_k=\delta_k=0\). Per τ indicare esplicitamente il condizionamento a M2. Riportare O1 «non valutato in P11c», O2 e O3 con criteri ed esiti. Scrivere **«τ non identificato sul dato»** se fallisce O3 oppure l’identificazione sul dato. Conservare tutte le uscite numericamente valide anche quando la verifica statistica fallisce, con l’etichetta e il motivo. Per ogni uscita indisponibile registrare la causa. Riconteggio indipendente anche dopo l’accesso.

- **Uscite obbligatorie (P11b § 8, requisito):** P(M0), P(M1), P(M2), P(M0) + P(M1) in % con le 18 combinazioni di prior,
  affidabilità per classi e Brier; τ | M2: mediana, 5–95 %, 95 %, P(τ > 0,5/1/2) contro il prior, insieme di Neyman al 90 % con
  copertura; a_k, b_k, δ_k con errori e insiemi al 95 %; limite superiore calibrato al 95 % su δ_HMI; Λ₂₁ e Λ₁₀ con p calibrati,
  errore MC, falsi positivi, potenza e MDE; ogni numero con etichetta; letture neutre (mai «escluso», mai «assenza dell'effetto»).

## 7–9. Semi, controlli numerici, costo [Codex g1, 11]

Assegnare una chiave univoca a fase, scenario, verità, configurazione dei disturbi, miscela, replica e componente casuale. Espandere e verificare tutte le chiavi e gli intervalli di semi, inclusi quelli derivati, contro il registro locale prima del congelamento. Riservare flussi distinti per timing, calibrazione, verifica, inversioni degli effetti, O2, miscele, bootstrap e riscontro indipendente. Tracciare gli appaiamenti e i riusi esatti. Nessun riuso fra calibrazione e verifica della stessa procedura.

Fissare controlli su massimi liberi e vincolati, integrazione alle estremità dei prior, quantili, code, nodi fuori griglia, assi, origine e chiusure. Verificare la convergenza su casi indipendenti e dipendenti, comprese le 18 combinazioni, e sulle uscite osservate prima di pubblicarle. Arrestare il perimetro interessato per errore numerico, chiave mancante, duplicata o replica fallita, senza sostituzione. Registrare causa e ricevuta.

Ricavare il costo dalle chiavi uniche e dai tempi misurati per tipo di fit, includendo HMI sola, D2, dipendenza, inversioni, verifiche e controllo indipendente. Congelare `TIMING.json` prima delle simulazioni definitive. Se la previsione supera 72 ore fermarsi per revisione. Sospendere anche al raggiungimento effettivo del tetto con corsa incompleta, salvando checkpoint atomici e ricevuta.

**Semi (Claude):** fascia candidata **875_000_000–875_999_999**, da espandere e registrare come per P11b. Seme = 875_000_000 +
100_000 f + 1000 j + r con r < 1000 e j < 100 (elenco congelato nel manifest); f = 0 prove e timing, 1 calibrazione nulle, 2 verifica
nulle, 3 alternative, 4 reticolo delle inversioni (j = verità; se servono più di 100 verità si usano f = 4 e 5), 6 verifiche di
copertura e O2, 7 miscele dal generatore 1 (j = combinazione di prior), 8 miscele dai generatori alternativi (j = 18·g + combinazione),
9 riscontro indipendente. Le 500 repliche del reticolo usano r = 0–499; nessun riuso fra calibrazione e verifica.

**Costo (Claude, da misurare):** nulle 17 × 1999 + 7 × 1000 ≈ 41 000; alternative ≈ 30 000; reticolo 102 500 + verifiche 8000 + O2
≤ 6000; miscele 18 000 + 10 800: **≈ 216 000 repliche**; con HMI sola sulle stesse risposte (solo profilo) e famiglia alternativa
(D2 forma A) il costo per replica cresce del ~30 %: ~9 s → **~45 h su 12 processi** (proiezione ideale, sotto il tetto di 72 h).
