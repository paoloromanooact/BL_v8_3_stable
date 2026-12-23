# VERDETTO: MODIFICO

I valori numerici riportati concordano con l'output allegato e sono coerenti fra loro. Le modifiche richieste riguardano definizioni, etichette e interpretazioni, non le cifre.

Ho controllato solo per via aritmetica il testo e l'output incollato nel verbale. Non ho aperto file, CSV né figure.

## 1. Verifiche aritmetiche concordanti

- **Tabella del passo A.** Le 24 cifre corrispondono all'output una volta arrotondate.
- **Somme delle probabilità.** P0+P1+P2 vale 1,0000 in tutte e quattro le configurazioni.
- **Confronto fra M1 e M2.** P2/(P1+P2) riproduce la colonna «M1 o M2»: 0,4848, 0,4784, 0,5045 e 0,5792.
- **BF₂₁.** Con prior equiprobabili, BF₂₁ = P2/P1 vale 0,941, 0,917, 1,018 e 1,376. L'intervallo «da 0,917 a 1,376» è corretto.
- **Prior.** P(τ>1 anno) = ln 5 / ln 50 = 0,4114, cioè 41,14% ✓.
- **Valori di R(3000 d).** 0,857, 0,994, 0,836 e 0,207 ✓.
- **SIGNED C2.** −2·ln(0,206908) = 3,151 ✓. R(300) = 0,5445 corrisponde a ΔBIC = 1,22 < 2. R(800) corrisponde a ΔBIC = 3,15 > 2. Il limite a 300 giorni regge, purché la griglia non abbia nodi fra 300 e 800 giorni.
- **Gli altri tre profili mostrati.** Le escursioni sono 0,31, 0,36 e 0,012 unità BIC, quindi la griglia intera resta entro 2 unità ✓.
- **Br HMI C2.** −2·ln(0,856781) = 0,309. Una variazione SSE dello 0,1922% implica n_CR = 0,309/ln(1,001922) ≈ 161. Il valore è plausibile per HMI ma va confrontato con n_CR effettivo (vedi punto 9).
- **Sensibilità.** Il valore nominale HMI C2 di P(τ>1) è 32,02% e cade in [23,10; 60,69]. Il valore nominale a tre modelli è 32,48% e cade in [23,33; 36,05].
- **Conteggi.** 101+4+11 = 116 PNG. 510/30 = 17 nodi per profilo.

## 2. Incongruenze e correzioni concrete

1. **Collisione di etichette.** «R1» indica sia i giri di revisione (R1–R22, R1–R7) sia un livello di analisi. Anche «R6/R7» indica versioni di due documenti diversi.
   - Correzione: usare prefissi distinti, per esempio «giro V1–V22», «Codex G1–G7», «Resoconto progetto v6» ed «EQ8 v7».
   - Aggiungere una legenda: «R1 = regioni, C2 = celle».

2. **«R1/C2» per proxy non regionali.** La legenda «regioni/celle» si ricava dalla tabella, ma il verbale applica R1/C2 anche a SSN, aree e «SIGNED globale». Per questi proxy «celle» non ha un significato evidente.
   - Correzione: definire esplicitamente i due livelli del confronto BIC per le 15 definizioni.
   - Correggere «SIGNED globale … C2», che appare contraddittorio.

3. **Quale «seconda probabilità».** L'intervallo 23,33–36,05% contiene il valore a tre modelli (32,48%) ma non quello a due modelli (47,84%).
   - Correzione: scrivere «P(M2 | dati) fra M0/M1/M2 varia dal 23,33% al 36,05%».

4. **Il prior esclude il minimo BIC.** Il prior log-uniforme copre 0,1–5 anni, cioè circa 36,5–1826 giorni. La griglia BIC copre invece 0–3000 giorni e ha il minimo in τ = 0. Il passo A quindi non può assegnare massa al limite istantaneo né oltre 5 anni.
   - Correzione: aggiungere «Il supporto del prior esclude τ = 0, che coincide con il minimo BIC nel rifit uniforme, e τ > 5 anni».

5. **Posteriori dominate dal prior.** I quantili del prior sono 5% = 0,122 anni, mediana = 0,707 anni e 95% = 4,11 anni. Gli estremi inferiori a posteriori (0,12–0,13) coincidono con il quantile del prior.
   - Il rapporto fra odds a posteriori e odds a priori per τ > 1 anno vale circa 0,79, 0,67, 0,93 e 1,54.
   - Correzione: riportare questo fattore accanto a P(τ>1) e scrivere che «i dati spostano poco la distribuzione a priori di τ; l'estremo inferiore dell'intervallo è fissato dal prior».
   - Per l'intervallo 23,10–60,69%, indicare anche il P(τ>1) a priori di ciascun prior provato.

6. **Tensione con «M2 non migliora».** In ARISE celle, M2 è il modello più probabile fra i tre (46,64%) e ha BF₂₁ = 1,376. In HMI celle prevale M1, in HMI e ARISE regioni prevale M0.
   - Correzione: aggiungere «Nel passo A nessun modello prevale in modo netto (tutti i BF₂₁ < 3). In ARISE celle M2 ha la probabilità più alta». In questo modo l'esito BIC 30/30 non viene esteso al passo A.

7. **Direzione del punteggio fuori blocco.** «Punteggio inferiore» è ambiguo: per il log-score un valore più basso è peggiore, per il CRPS è migliore.
   - Correzione: specificare la regola di scoring e scrivere «M2 predice peggio di M1».
   - Chiarire cosa significa «configurazioni dipendenti».
   - Commentare il contrasto con BF₂₁ = 1,376 in ARISE celle.

8. **Il minimo a 0 giorni nei profili piatti.** Nei 14 profili con a = 0 tutti i nodi sono in parità. Il «primo nodo minimo = 0» è quindi un effetto della regola di spareggio, non una stima.
   - Correzione: scrivere «argmin non identificato in 14 profili (R1: 13, C2: 1). Negli altri profili il minimo è a 0 giorni».

9. **Lettura di ΔBIC = ln n_CR.** Questo risultato esatto implica Δk = 1 e SSE_M2,min = SSE_M1. Significa che nel rifit uniforme M2 non riduce affatto l'SSE, non solo che paga la penalità.
   - Correzione: dichiarare questa equivalenza.
   - Riportare n_CR per Br HMI C2 (≈ 161 secondo il controllo del punto 1).

10. **Etichetta SSN.** L'output usa «01b_SSN_mensile_segno_dopo_SG», mentre il testo scrive «SSN mensile dopo lisciatura».
    - Correzione: scrivere «SSN mensile con segno, filtro Savitzky–Golay».
    - Verificare che i quattro valori di R siano davvero C2: l'output non riporta il livello.

11. **Plateau di R.** R è costante da 300 o 800 giorni fino a 3000 giorni. Questo indica saturazione del termine dinamico, non un'esclusione da parte dei dati.
    - Correzione: aggiungere una frase per evitare di leggere R(3000) ≈ 0,84–0,99 come supporto per τ lunghi.

12. **Potenza C1.** I valori 56,5% e 43,0% sono sotto l'80%, quindi il mancato rifiuto di M2 non prova la sua assenza.
    - Correzione: indicare il livello α, il criterio di rifiuto e il numero di simulazioni.
    - Aggiungere esplicitamente che la potenza è bassa.

13. **Stato di approvazione.**
    - Specificare se le appendici e la Tabella D del Resoconto progetto (pagine 12–13) rientrano nell'approvazione v6 o no.
    - Specificare se la tabella 6.3b sta nella parte approvata.
    - Per EQ8 v7 scrivere «non approvato; correzioni Codex G7 aperte; questo verbale non le chiude».

14. **Covarianza fissata.** Le evidenze dipendono dalla covarianza scelta, ma non è riportata alcuna sensibilità a questa scelta.
    - Correzione: dichiararlo fra i limiti, oppure rimandare al CSV se la sensibilità è già calcolata.

## 3. Non verificabile in questo giro

Dal materiale ricevuto non posso controllare:

- il conteggio 30/30 di M0;
- i valori di potenza C1;
- la griglia esatta dei nodi;
- i 12 prior dei parametri;
- il numero di prior di τ provati;
- il contenuto della Tabella D, della tabella 6.3b e del CSV;
- l'elenco delle correzioni Codex G7.
