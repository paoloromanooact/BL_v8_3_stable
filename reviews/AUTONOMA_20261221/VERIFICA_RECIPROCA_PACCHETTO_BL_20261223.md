# Revisione incrociata Claude–Codex del pacchetto BL

23 dicembre 2026. La revisione riguarda il resoconto di 13 pagine, il materiale grafico, i confronti BIC, la posteriore di τ e le probabilità dei modelli dell’equazione (8). L’analisi rilegge fit e simulazioni già salvati. R1 indica la risposta per regione attiva; C2 la risposta per cella rotazione × emisfero. Queste etichette descrivono la risposta HMI anche per i proxy esterni. Il valore di SIGNED è globale e viene associato alle osservazioni di entrambi gli emisferi secondo la rotazione.

## Versioni e materiale

- **RESOCONTO_PROGETTO_BL.pdf** (13 pagine): resoconto base v6 approvato (pagine 1–11, inclusa la tabella 6.3b) e due appendici (pp. 12–13, riviste da Claude e corrette da Codex) sui risultati P1, tilt, SFT, BT, campo polare e modelli concorrenti. Il resoconto contiene la tabella 6.3b con i risultati per 15 definizioni di T. La Tabella D allegata mappa i punti della nota di aprile ai risultati e ai limiti.
- **PROBABILITA_FORMA_DINAMICA_BL.pdf** (una pagina): probabilità dei modelli ricavate dalle evidenze del passo A, con verifiche di Claude recepite. Il CSV in dati/ riporta anche le sensibilità ai prior dei parametri.
- **RESOCONTO_EQ8.pdf**, versione estesa R7 alla data di questo controllo (22 pagine): aggiunge la tabella delle 24 formule, le efficienze e 11 figure delle grandezze della nota. La revisione Codex R7 richiede correzioni di formule, campioni, didascalie e tracciabilità. La lista è in RISPOSTA_CODEX_RESOCONTO_R7.txt nel fascicolo AUTONOMA_20261221. La revisione estesa R7 resta aperta: il verbale di quel giro ha esito MODIFICO. La sorgente HTML è stata aggiornata dopo la generazione del PDF di 22 pagine.
- Alla prima verifica di questo giro, 116 PNG erano leggibili e identici alle rispettive fonti: 101 dell’insieme Eq. 8 originario, quattro di corredo al resoconto integrato e 11 delle grandezze aggiunte in R7. L’identità del file attesta la copia. Al secondo controllo, le 116 PNG sulla Scrivania risultano ancora leggibili. Sette figure dell’appendice delle grandezze (G05–G11) differiscono dalle sorgenti aggiornate da Claude; G12–G14 sono nuove e attendono la consegna della versione estesa. I tre PDF sulla Scrivania coincidono ancora con le rispettive copie di provenienza.

## Formule, figure ed efficienze

Le formule generali (8) mettono a confronto una dipendenza da T e una da (T, τṪ). Nei fit diretti M1 e M2 condividono il numeratore di composizione. M1 ha denominatore 1 + a t² e M2 ha 1 + a[t² + (τr)²], con t e r rispettivamente ampiezza e derivata nella scala del fit. La sorgente primaria somma Φᵢ dᵢ cos λᵢ sin αᵢ Hᵢ. L’efficienza in flusso divide la sorgente per ΣΦᵢ; le varianti in area usano la corrispondente sorgente e il denominatore ΣAᵢ. La resa polare dell’equazione (23) è una risposta distinta e ha una propria finestra temporale. Separare in didascalia i numeri dei cataloghi e i campioni specifici dei fit evita di attribuire a un singolo campione tutti i risultati.

Il controllo visivo del resoconto di 13 pagine e delle sue figure era già documentato nei giri precedenti. L’ho ricollegato alle copie effettivamente presenti in cartella e ho guardato anche le 11 figure che corredavano il R7. Durante questo controllo la sorgente della versione estesa è stata aggiornata. Per la prossima copia estesa, ho ricontrollato sui CSV la coerenza di χ fra i due emisferi (G07), i conteggi e le serie di T (G10), le 343 celle dei due termini della resa (G12), i due rapporti finali del ciclo 24 (G13) e le 456 celle ARISE da mappa e da bipolo (G14). Il titolo di G14 deve esplicitare la conversione cm → Mm, ×10⁻⁸, come la figura ARISE di origine. I numeri del CSV sono già in Mm.

## Riconteggio scientifico

| Verifica | Esito |
|---|---|
| BIC | 30 profili e 510 nodi, confronto sui medesimi dati entro ciascun T e livello. M0 ha BIC minimo in 30/30. ΔBIC(M2−M1) = ln(n_CR) nei 30 rifit nominali: un parametro in più a parità di SSE minima. I campioni cambiano fra i proxy. Nel confronto Br HMI mascherato, C2 usa 161 rotazioni distinte. |
| Minimo e ampiezza | Il minimo numerico è univoco a 0 giorni in 16 profili. Nei 14 restanti, 13 in R1 e uno in C2, a = 0 rende tutti i nodi a pari merito. Nei CSV il primo nodo è riportato come minimo. Con Br HMI mascherato, C2 cambia SSE dello 0,1922% fra il minimo e il massimo del profilo. |
| Nodi entro due unità BIC | Tutta la griglia 0–3000 giorni eccetto SIGNED C2, dove i nodi entro soglia terminano a 300 giorni. I nodi successivi sono 400 giorni (+2,324) e 600 giorni (+3,151); l’escursione complessiva è 3,151 unità BIC. Sono misure descrittive del profilo. |
| Supporto relativo | R(τ)=exp{−[BIC_M2(τ)−min BIC_M2]/2}. Con k e n_CR fissi è il rapporto di verosimiglianze profilate nella convenzione nominale gaussiana del fit. La penalità si cancella. A 3000 giorni: 0,857 (Br HMI), 0,994 (radice della SSN mensile, segno assegnato dopo Savitzky–Golay), 0,836 (aree), 0,207 (SIGNED globale), tutti C2. Al nodo dei 3000 giorni i quattro fit hanno a = 0: a quel nodo il rapporto misura quanto il fit senza quenching resta vicino al migliore fit della griglia. |
| Potenza C1 | Con iniezione dinamica del 20%, il test rileva l’effetto in 113/200 repliche R1 (56,5%) e 86/200 C2 (43,0%) nel disegno Br HMI mascherato. Soglia di rilevazione dal massimo dei quantili al 95% dei cinque scenari nulli simulati. La potenza di questo disegno è inferiore all’80% in entrambi i livelli. |
| Probabilità di τ | Passo A, condizionatamente a M2: posteriori da integrazione delle griglie con covarianza fissata e prior primario log-uniforme 0,1–5 anni. Prior P(τ>1 anno) = 41,14%. |
| Probabilità della dinamica | Evidenze integrate con prior dei modelli equiprobabili entro l’insieme confrontato. BF₂₁ da 0,917 a 1,376. Nel confronto predittivo fuori blocco, la somma dei log-score di M2 è più bassa di quella di M1 in tutti e quattro i casi. Le due aggregazioni condividono le osservazioni e HMI e ARISE hanno coperture sovrapposte. |

| Dati e proxy | Mediana e intervallo credibile centrale 90% di τ, anni | P(τ>1 anno \| dati, M2) | P(M2 \| dati, M1 o M2) | P(M2 \| dati), fra M0/M1/M2 |
|---|---:|---:|---:|---:|
| Br HMI mascherato, regioni | 0,61 [0,12; 3,27] | 35,44% | 48,48% | 30,69% |
| Br HMI mascherato, celle | 0,57 [0,12; 2,84] | 32,02% | 47,84% | 32,48% |
| Br MDI+HMI, ARISE, regioni | 0,69 [0,12; 3,49] | 39,49% | 50,45% | 25,73% |
| Br MDI+HMI, ARISE, celle | 1,06 [0,13; 3,93] | 51,80% | 57,92% | 46,64% |

La probabilità condizionata di un tempo maggiore di un anno è diversa dalla probabilità, entro il confronto, di attribuire i dati a M2. Per HMI C2, la prima varia dal 23,10% al 60,69% al variare dei prior di τ già provati. La probabilità a tre modelli, P(M2 | dati) fra M0/M1/M2, varia dal 23,33% al 36,05% sulle 12 combinazioni di prior dei parametri, mantenendo uguali i prior dei modelli. I risultati bayesiani riguardano i due proxy magnetici del passo A; le 15 definizioni appartengono al confronto nominale BIC.

La frase iniziale del resoconto sulla provenienza da prodotti congelati riguarda i prodotti di base. Il confronto uniforme BIC e le trasformazioni descrittive qui riportate sono post hoc. La frase «M2 non migliora l’adattamento» vale per il rifit uniforme delle 15 definizioni e va collegata a quel campione e a quella SSE. Il modello storico con Br integrale, su un campione diverso, aveva altri minimi numerici. Il confronto del passo A usa una verosimiglianza distinta con struttura temporale e, in HMI, famiglie di regioni. Il BIC uniforme e le evidenze del passo A rispondono quindi a confronti operativamente diversi.

Il prior primario entro M2 copre 0,1–5 anni. Il caso statico τ = 0, primo minimo del BIC uniforme, è rappresentato da M1. Il supporto primario di M2 va da 0,1 a 5 anni. La mediana a priori è 0,707 anni e l’intervallo centrale al 90% è [0,122; 4,11] anni. L’estremo inferiore della posteriore resta vicino al corrispondente quantile a priori. Nell’ordine delle quattro righe, il rapporto fra odds posteriori e a priori per τ > 1 è 0,79, 0,67, 0,93 e 1,54. I prior alternativi 0,1–2, 0,5–10 e 0,05–10 anni assegnano rispettivamente il 23,14%, 76,86% e 43,46% prima di osservare i dati.

In ARISE C2, M2 ha la maggiore probabilità a tre modelli nel fit primario. In HMI C2 prevale M1, in HMI R1 e ARISE R1 prevale M0. Le evidenze fra M1 e M2 sono vicine. Il fattore a suo favore contro M1 è 1,38 e il log-score fuori blocco è inferiore di 0,16 nat. I fattori di Bayes BF₂₁ con rumore stimato via REML, un controllo di sensibilità già eseguito nel passo A, sono 0,601, 0,761, 0,891 e 1,165 nello stesso ordine della tabella. Le due letture circoscrivono il sostegno alla dinamica al modello, ai prior, alla verosimiglianza e al disegno considerati.

## Esito dello scambio

Claude ha confermato il riconteggio aritmetico del verbale e ha chiesto precisazioni sui livelli, sui prior, sui nodi della griglia, sulla potenza e sui punteggi predittivi. Codex ha verificato anche le precisazioni che richiedevano l’accesso ai file, ha controllato i nodi intermedi di SIGNED C2 e ha incorporato i chiarimenti sopra. I risultati numerici già consegnati restano confermati. Il parere testuale di Claude di questo giro è allegato con esito MODIFICO e le correzioni sono state integrate nel presente verbale. L’ispezione diretta delle figure e dei PDF si fonda sui controlli dei file di Codex e sui precedenti scambi sulle figure e sui documenti. La nuova versione estesa richiede ancora il controllo della copia PDF rigenerata e del relativo corredo.

## Fonti locali

Fascicolo del progetto BL: PROTOCOL_EQ8_HMI_R1_C2_AMENDMENT_B.md, PROTOCOL_EQ8_A_BAYES.md, risultati EQ8_HMI/R1/OBSERVED, EQ8_HMI/R1/PROTOCOL_C1, EQ8_BIC ed EQ8_A_BAYES. Copie di CSV e figure nella cartella del resoconto. Riconteggio e risposta di Claude allegati a questo verbale.
