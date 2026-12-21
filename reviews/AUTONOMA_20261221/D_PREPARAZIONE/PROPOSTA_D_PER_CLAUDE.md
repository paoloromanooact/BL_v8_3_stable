# D — fit globale della dinamo con le due forme dell'equazione (8)

**Proposta Codex, 21/12/2026, durante la pausa Claude. Da sottoporre a revisione reciproca.** Attuazione del programma §§ 22 e 23, a complemento dei test osservativi della nota di aprile (§§ 1–3, eq. 1–2 e 8). Stato: audit di copertura, verifica numerica deterministica e prototipo di generatore sintetico completati. Nessuna stima osservativa di D, nessun protocollo congelato. L'ordine delle corse resta quello del programma: completamento S2 e Kodaikanal, poi D.

## 1. Domanda e modello di partenza

La serie globale accoppiata di attività toroidale e flusso polare permette di discriminare una saturazione dipendente dall'ampiezza da una che dipende anche dalla velocità di variazione, e di vincolare un tempo globale τ? Esito condizionato al modello dinamico, complementare alla misura diretta dell'efficienza BL dei passi B, C1, A, B1, C lungo e S2–S3.

Propongo il prolungamento annidato del modello M-AQ di S25, nella sua forma **con decadimento** (amendamento A1). È già definito nel repo MWO, `docs/SINDY_PROTOCOL_S25.md`. In unità di anni, a = flusso polare (10²² Mx), b = toroidale (√SSN), v = Ωa:

```
 db = v dt
 dv = [-kΩ b + (μ/D − λ) v] dt + Ω σ_a dW
 M1: D = 1 + q b²
 M2: D = 1 + q b² + r v²,  r = q τ²
```

k, Ω, μ, λ > 0, q ≥ 0, r ≥ 0, σ_a ≥ 0. Il modello M2 con r = 0 è esattamente M1. Parametri comuni e stessa legge del rumore. λ rappresenta il decadimento, essenziale nella famiglia M-AQ. Il parametro che moltiplica v² ha unità anni²/(√SSN)², perciò τ = √(r/q) è in anni e può essere ricavato solo quando q e r sono vincolati. Se q tende a zero con r positivo, la stima di τ può risultare illimitata. In b,v la variabile v è la derivata del toroidale latente, senza derivare numericamente SIGNED rumoroso.

**Interpretazione del modello da concordare:** questa è un'estensione fenomenologica del M-AQ di S25, che nella seconda equazione sottopone a quenching il termine di amplificazione proporzionale ad a. L'espansione all'ordine cubico dell'estensione dinamica produce −μq b²v e −μr v³. Quindi una sua preferenza non identificherebbe il coefficiente del termine b v² del modello di Bonanno–Arlt. Il modello literalmente basato su una sorgente α_eff(b, v)b, con decadimenti, generazione toroidale e ritardi di trasporto, è un'altra chiusura: richiederebbe una specifica propria e la verifica dell'instabilità oscillatoria e della saturazione. Propongo di fissare la famiglia primaria S25 prima della prova; la scelta della chiusura fisica rimane da discutere con Claude prima del congelamento. Il τ di D resta un parametro efficace globale, distinto dal τ osservativo di una sorgente per BMR e dal tempo di trasporto.

## 2. Un limite analitico del disegno globale, verificato

Su un'orbita armonica b = A sin(ωt), v = Aω cos(ωt), si ha v² = ω²(A² − b²), quindi

```
 1 + q(b² + τ²v²) = C + q(1 − τ²ω²)b²
 C = 1 + qτ²ω²A²
```

Per τω < 1 lo stesso fattore di amplificazione μ/D si ottiene esattamente con un modello statico μ' = μ/C, q' = q(1 − τ²ω²)/C. Al limite τω = 1 il denominatore è costante lungo l'orbita. Perciò è fondamentale disporre di variazione del tasso a pari ampiezza fra cicli con diverse forme, ampiezze e velocità. La fase media in quadratura (S1) da sola non risolve questa degenerazione. L'identità è verificata nel test deterministico su 1000 punti con scarto massimo 1,11 × 10⁻¹⁶.

Le prove sintetiche con le mediane M-AQ di S25 hanno cicli stabili e periodi fra 21,56 e 21,62 anni, ma l'ampiezza cambia da 17,58 (τ = 0) a 5,79 (τ = 5). Per evitare che un confronto a parametri noti usi questa differenza banale, ho costruito anche dieci scenari accoppiati con ampiezza deterministica comune 12 √SSN, riscalando q grazie all'invarianza b,v → c(b,v), q,r → (q,r)/c². Il test indipendente della nuova integrazione recupera l'ampiezza 12 in ciascuno, con periodi 21,52–21,79 anni. Due ancoraggi: mediane S25 (μ ≃ 0,321, λ ≃ 0,255) e variante sintetica di maggiore amplificazione (μ = 0,45, λ = 0,20). Definiamo per i test una soppressione di riferimento a b*=10, v*=3 unità √SSN/anno,

```
 δ* = r v*² / (1 + q b*² + r v*²).
```

| Ancoraggio sintetico | τ = 0 | τ = 1 | τ = 2 | τ = 3 | τ = 5 anni |
|---|---:|---:|---:|---:|---:|
| Mediane S25, ampiezza pareggiata | 0% | 3,4% | 8,8% | 12,7% | 16,8% |
| Amplificazione maggiore, ampiezza pareggiata | 0% | 6,6% | 18,8% | 29,4% | 42,3% |

Sono scenari sintetici di preparazione, con ancoraggio esplicitamente post hoc a un modello precedentemente stimato. Non rappresentano misure di quenching o di τ sul Sole. δ* serve a confrontare la potenza a parità di scala, non coincide con la δ della regressione regionale.

## 3. Disegno osservativo: audit dei file già disponibili

Finestra primaria CR 275–2312 (1874,358–2026,473, tempo in anni giuliani come SINDy; prime CR della serie comune dal maggio 1874). Finestra SINDy più estesa dal 1818 utilizzabile come sensibilità toroidale separata, non dopo aver scelto l'esito. File MWO in sola lettura; SIGNED resta congelato e serve esclusivamente come osservazione dell'equazione dinamica.

| Osservabile | Input | Conteggio verificato |
|---|---|---:|
| b, tot. | `results/MWO/DATA/SIGNED_CR_FINAL_AND_AUDIT_ALTERNATIVE.csv`, colonna `SIGNED_CR_FINAL` | 2038 CR |
| a, annuale facole | `results/calibration/F2_FACULAE_ANNUAL.csv`, soltanto date prima della CR 1516 | 58 anni, 1907–1966 (1913 e 1963 assenti) |
| a, magnetogrammi sopra 60° | `results/calibration/POLOIDAL_SERIES_FOR_SINDY_BY_CR.csv`, CR 1516–2312, `latitude_deg=60` | 787 CR: 761 composite, 26 WSO_fill_local |
| a totale | unione delle due fonti a date proprie | 845 misure |
| a, interpolati G2/G3 | 10 CR, esclusi dalla likelihood come osservazioni | 10 mascherate |
| Sensibilità annuale | prima misura di ogni anno civile per ciascun proxy, indipendentemente | 153 b, 118 a |

**Correzione di metadati rispetto alla descrizione storica S36:** i file locali hanno 58 misure annuali facolari valide, fino al 1966, perché la CR 1516 è centrata il 12/01/1967; le date esatte prevalgono sulla descrizione «59 valori 1907–1965». Non cambiare i protocolli storici. Non costruire facole interpolando per CR. Il composito e le facole condividono la scala HMI e parte della calibrazione: l'estensione annuale non costituisce un nuovo strumento indipendente durante l'overlap. Prima del fit verificarne di nuovo le impronte e i flag.

GN ha copertura di 2038 CR nella finestra primaria, area di 1909 CR; eventuale confronto su un campione comune fissato prima del fit. Si valuta prima la robustezza a dipendenza temporale e scala polare; non serve iniziare con quattro proxy e decine di fit. Il segno di T è già assegnato nel prodotto, quindi una sensibilità a omissione di finestre vicino ai minimi è appropriata. Nessuna ricalibrazione dei proxy sulla dinamica.

## 4. Legge delle osservazioni e dipendenza temporale

Le difficoltà S39/S39b (inadeguatezza della likelihood, persistenza non descritta) si affrontano prima di usare una differenza di likelihood come evidenza. Proposta:

```
 b_obs(t) = b(t) + u_b(t) + e_b(t)
 a_obs(t) = c_j v(t)/Ω + u_a(t) + e_a(t)
```

u_b e u_a sono discrepanze correlate a breve termine, per esempio OU stazionari indipendenti fra loro, con correlazioni temporali ℓ_b, ℓ_a distinte da τ. Includere il caso di varianza correlata zero come sensibilità. La persistenza può essere legata a variabilità solare, osservazione o costruzione del proxy. Non attribuirla a priori all'errore strumentale. Lo stesso modello di discrepanza vale per M1 e M2; verificare mediante simulazioni se assorbe la leva dinamica. Nel prototipo la varianza toroidale marginale di riferimento è 1,503² (S36), divisibile in una componente indipendente e una OU; per a la discrepanza OU si somma alla componente indipendente esterna. Il valore della frazione, le scale OU e l'eventuale stima della varianza totale vanno concordati e fissati nella procedura prima delle corse scientifiche.

Per a si adotta la decomposizione esterna della calibrazione:

- Facole: σ_ind = √[(k_F F_se)² + s_res²], con k_F = 0,151722144, s_res = 0,317505275; fattore condiviso sd σ_k/k_F = 0,047333443. Il quadrato della componente comune ricostruisce, insieme alla componente indipendente, l'incertezza annuale pubblicata (verifica nel file audit).
- Magnetogrammi: componente indipendente 0,1495 (S36), mantenendo l'incertezza del riempimento WSO con max(0,1495, fill_abs_uncertainty). Fattori per blocco MWO, MDI e WSO come S27, HMI c=1. Distribuzione esterna fissata (ipotesi lognormale con media 1 e sd relativa `total_rel/1.96` nel prototipo, sensibilità `total_rel`, facole con la propria σ_k/k_F). Non ottimizzare né aggiornare i coefficienti di calibrazione usando SIGNED o i risultati del fit. Integrare l'incertezza esterna con la stessa regola per entrambi i modelli, senza pubblicare scale stimate dal fit. La scelta lognormale, l'ipotesi di indipendenza dei blocchi e la sensibilità vanno riviste con Claude.
- Dati annuali: stessa struttura di incertezza comune ai blocchi, perché il diradamento non elimina la calibrazione condivisa.

Il prototipo `d_synthetic.py` implementa la griglia degli eventi (2096 istanti, 2038 b e 845 a), l'integrazione Heun del processo latente a tempo esatto di ciascun evento, le scale esterne condivise e il simulatore di discrepanza correlata. Il selftest sintetico della forma dinamica con effetto di riferimento 18,8% è riuscito. In particolare, la distribuzione osservativa annidata, i blocchi e le maschere sono identici fra i modelli. La likelihood candidata dovrà riprodurre le stesse scelte nel filtro; nessuna likelihood osservativa è stata calcolata qui.

## 5. Strategia statistica proposta per il protocollo definitivo

1. **D0, implementazione e test numerico.** Riutilizzare l'architettura a eventi del filtro S36, aggiungendo le discrepanze correlate e la marginalizzazione delle scale con distribuzioni esterne congelate. Verifiche: M1 = M2 con r=0, riproducibilità, passo dimezzato, simulatore/filtro coerenti, casi gaussiani di riferimento con likelihood verificabile. Come percorso efficiente, filtro a particelle con aggiornamento condizionale analitico per le componenti gaussiane quando possibile. Un'approssimazione della likelihood deve essere verificata su dati sintetici con più particelle e semi indipendenti. Registrare tempi e costo prima di fissare le taglie definitive; evitare i problemi S35/S38 di ottimi sotto-massimizzati.
2. **D1, capacità di discriminare le due forme su dati sintetici con parametri ignoti.** Usare gli scenari ad ampiezza/periodo simili del § 2 e la vera griglia osservativa del § 3, perturbando l'ampiezza/forma dei cicli attraverso il rumore dinamico. Calibrare e verificare su insiemi indipendenti sia i nulli statici (r=0) sia le alternative con effetti diversi, con errori condivisi e correlati come nella procedura finale. Adattare entrambi i modelli a ogni replica mediante ottimizzazione multi-start; il confronto fra parametri noti è solo uno screening del costo/potenza, non vale come identificabilità del fit. Iniziare con pochi record per scenario e con un test di convergenza; fissare in protocollo numero definitivo o regola di arresto valida (senza usare l'esito solare).
3. **Statistica primaria:** Λ = 2(ℓ₂,max−ℓ₁,max), su identiche osservazioni/nuisance. La distribuzione di Λ si calibra con simulazioni statiche e rifit, perché r=0 è al bordo. L'ottimo statico rimane sempre candidato per M2; include r=0 esattamente. Proposta di soglia nominale 5% con verifica indipendente (limite superiore Wilson ≤10% sui nulli) e potenza adeguata se limite inferiore Wilson ≥80% agli effetti prefissati; dichiarare i casi non risolti. La differenza fra log-likelihood deve essere risolta rispetto a errore Monte Carlo, bias del filtro e instabilità da punti iniziali. BIC/AIC e numero di parametri si riportano come descrittivi con ipotesi e non sostituiscono il test calibrato.
4. **Identificabilità di τ:** profilo bidimensionale in q,r con riottimizzazione di ogni altro parametro, oppure profilo su τ imponendo r=qτ². Valutare esplicitamente r=0, q vicino a zero, margini del dominio e ampliamento prefissato della griglia τ; evitare il rapporto √(r/q) quando q non è separato da zero. Soglia di profilo da calibratura/rifit indipendente; pubblicare un intervallo fisico solo con copertura dimostrata (obiettivo 95%, criterio di verifica da fissare) e insieme finito interno alla griglia. Proporre la stessa soglia di precisione usata in O3 (rapporto estremo superiore/inferiore ≤3) come requisito per chiamarlo identificato. Se il profilo tocca lo zero, un bordo o q=0, riportare l'insieme dei valori e la soppressione δ*, con lettura «τ non identificabile».
5. **D2, confronto osservativo.** Dopo le verifiche di correttezza, congelare configurazione dei due modelli e fare il fit una volta, con i controlli dell'ottimo. Anche un fit descrittivo privo della potenza richiesta può essere utile per la verifica di adeguatezza, purché non produca un verdetto di discriminazione o un intervallo fisico di τ. Se il metodo di stima non è affidabile, nessuna lettura della likelihood osservativa. Dati già visti nelle fasi precedenti: analisi post hoc.
6. **Adeguatezza obbligatoria** prima di una preferenza: distribuzione di lunghezze e ampiezze dei semi-cicli, tempi di salita e Waldmeier, accoppiamento fra a e b, dispersione e autocorrelazioni delle innovazioni (1, 2, 6 e 13 CR), distribuzioni predittive di entrambi i proxy. Applicare la stessa procedura alle repliche simulate e rifittate, con soglie congiunte fissate prima del fit, evitando la sola verifica plug-in di S39. La sensibilità annuale conserva la sua verifica di adeguatezza e l'errore sistematico condiviso. Ogni differenza di likelihood di modelli inadeguati è soltanto descrittiva.
7. **Verifica temporale:** se entrambi sono adeguati, confrontare la previsione dei proxy sui cicli successivi a punti di taglio fissati prima dell'analisi, rifacendo le stime con i soli dati precedenti al taglio e con la stessa definizione di calibrazione congelata. Punteggio log-predittivo per a e b, scomposizione per ciclo, calibrazione e incertezza a blocchi di ciclo. Si tratta di verifica retrospettiva, poiché la scala polare è stata ricostruita usando dati fino al 2026. Non trasformare il risultato in una previsione del ciclo 26.

**Esiti da distinguere:** (i) evidenza calibrata di dipendenza dal tasso in una famiglia adeguata; (ii) confronto non decisivo con potenza misurata; (iii) identificabilità di τ separatamente; (iv) inadeguatezza del modello o del metodo. Un esito del fit globale resta condizionato alla chiusura prescelta. Non converte l'esito indeciso delle misure BL dirette in una conferma osservativa del meccanismo.

## 6. Passaggio a Claude

File preparatori in questa cartella:

- `audit_d.py` e `AUDIT_D.json`: otto impronte input, audit delle coperture, decomposizione dell'errore facolare, identità armonica e integrazioni deterministiche, scenari con ampiezza 12.
- `d_synthetic.py` e `SELFTEST_D.json`: struttura degli eventi e simulatore sintetico, prova a τ = 2 anni, senza fit osservativo.
- Bozza presente: scelte del modello, legge osservativa, stadi e criteri proposti per la revisione.

Richiesta a Claude: rivedere la scelta della chiusura S25 estesa, il trattamento delle scale/OU, e la strategia di ottimizzazione. Concordare bounds, numeri di repliche, semi e calendario dopo le prove sintetiche di costo. Congelare i protocolli scientifici solo dopo doppia revisione e completamento S2/Kodaikanal; simulazioni lunghe nella finestra 18–09. I dati del repository MWO restano in sola lettura. Il codice di preparazione non modifica le serie preesistenti. Nessuna operazione Git da parte di Codex.
