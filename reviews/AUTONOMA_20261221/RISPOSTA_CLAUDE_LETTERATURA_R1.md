# Revisione della sezione «Confronto con la letteratura e contributi del progetto BL–HMI»

**VERDETTO: MODIFICO**

La sezione è in gran parte ben circoscritta: le formule di novità sono limitate alla letteratura individuata e i limiti sono dichiarati. Servono però alcune correzioni:

- un errore di condizione nell'identità di identificabilità;
- un'affermazione di non riproduzione troppo forte (Sreedevi);
- unità mancanti;
- una tensione non commentata fra BIC e posteriori;
- due formulazioni che promettono più di quanto i risultati consentono («verifica», «spiega»);
- un nodo concettuale sul legame fra il termine SINDy e la forma chiusa (2).

## A. Che cosa ho potuto verificare dal testo e che cosa no

**Verificato internamente (aritmetica e coerenza):**

1. **Identità sinusoidale.** Con T = A sin(ωt) si ha Ṫ² = A²ω² − ω²T. Quindi T² + τ²Ṫ² = A²(τω)² + [1 − (τω)²]T². L'identità è corretta.
2. **1/ω.** Con periodo di 22 anni, 1/ω = 22/(2π) ≈ 3,501 anni. Corretto.
3. **Conteggio dei confronti.** 15 definizioni × 2 livelli = 30 confronti, coerente con «30/30» e con le «30 griglie».
4. **Pilota Bφ.** I quattro numeri sono mutuamente coerenti con prior uniformi sui modelli:
   - R1: P(M2) = 59,6% e P(M2 | M1∨M2) = 73,8% implicano P(M1) ≈ 21,2%, P(M0) ≈ 19,2% e BF21 ≈ 2,82. Coincide.
   - C2: P(M2) = 49,8% e 64,6% implicano P(M1) ≈ 27,3%, P(M0) ≈ 22,9% e BF21 ≈ 1,83. Coincide.
   - Se i prior non sono uniformi, i BF riportati vanno ricalcolati.
5. **Intervallo del contrasto entro/fra regioni.** [1,30; 6,33] è simmetrico attorno a 3,81 (±2,51–2,52), compatibile con un intervallo normale al 95% con SE ≈ 1,28.
6. **Sreedevi.** La differenza 3,19 − 0,76 = 2,43, con SE combinato √(0,97² + 0,75²) ≈ 1,23, vale circa 2,0σ se le stime sono indipendenti.

**Non verificabile senza la fonte** (da controllare prima dell'integrazione nel PDF):

- **Identificatori e versioni:**
  - tutti i DOI e gli identificativi arXiv;
  - la versione v3 di Guseva del 20 dicembre;
  - lo stato «accettato» di Shimizu & Hotta e di Wang et al. 2026.
- **Contenuto attribuito:**
  - numeri di equazione delle fonti (Bonanno & Arlt eq. 18–19);
  - conteggi e intervalli citati: 17 regioni e soglia del 90% in Gottschling; cicli 21–23 in Gao; «tre cicli» in Kitchatinov & Olemskoy; 1723–2024 in Shimizu & Hotta;
  - il tempo caratteristico «dell'ordine della rotazione» in Olemskoy et al.;
  - le affermazioni di Li & Ulrich sulla stabilità temporale del tilt;
  - il contenuto di Rüdiger et al., Illarionov et al., Hazra et al., Qin et al. e Luo et al.
- **Fonti per data:**
  - i lavori del 2026, in particolare quelli successivi alla metà dell'anno, non posso valutarli nemmeno per plausibilità;
  - per alcuni lavori più vecchi (Dasi-Espuig 2010, Li & Ulrich 2012, Cameron et al. 2018, Jha et al. 2020, Jiang 2020, Yeates 2020, Kitchatinov & Olemskoy 2011) il riferimento mi risulta plausibile, ma raccomando comunque la risoluzione di ogni DOI.
- **Dati di progetto:** 74 schede, 1938 regioni, 255 celle, 48 coppie e i valori numerici del resoconto.

## B. Errori e correzioni puntuali

**1. Identità di identificabilità: la condizione deve essere stretta (sez. 3)**

- Il denominatore dinamico si fattorizza così: 1 + A²τ²ω²/B² + (1 − τ²ω²)T²/B² = (1 + A²τ²ω²/B²)·[1 + T²/B′²], con B′² = (B² + A²τ²ω²)/(1 − τ²ω²).
- La coincidenza con la forma statica richiede quindi τω < 1:
  - per τω = 1 il quenching scompare e corrisponde solo al limite B′ → ∞;
  - per τω > 1 il coefficiente di T² diventa negativo, cioè si ha amplificazione.
- La fattorizzazione vale per un denominatore del tipo 1 + x/B². Va confermato che l'eq. (2) abbia questa forma.
- **Testo proposto:** «Per τω < 1 (τ ≲ 3,5 anni) le due forme coincidono lungo il ciclo sinusoidale ideale, a meno di un fattore di scala e di una ridefinizione del campo di quenching; per τω = 1 la forma dinamica si riduce al limite senza quenching.»
- **Conseguenza da esplicitare.** Il profilo è piatto sull'intervallo 0–3000 giorni (≈ 8,2 anni), cioè ben oltre τ ≈ 3,5 anni. La degenerazione sinusoidale non può spiegare la piattezza per τ > 3,5 anni. Possibili cause aggiuntive sono la finestra HMI di circa 1,5 cicli e la dispersione regionale. «Spiega l'indeterminatezza» va sostituito con «contribuisce a spiegare».
- **Rotture della degenerazione da menzionare.** Il proxy reale non è sinusoidale: l'asimmetria salita–declino rompe la degenerazione. Questo collega il punto a Hazra et al. e a Rüdiger et al.
- **Periodo del proxy.** Va verificato quale periodo si applichi ai proxy non segnati. Per T ∝ |sin| a 22 anni l'identità vale tratto per tratto. Se il proxy è modellato come sinusoide a 11 anni, allora 1/ω ≈ 1,75 anni e la soglia su τ si dimezza.
- **Precedenza.** L'identità è un'osservazione analitica elementare, non un risultato originale. Il precedente di degenerazione più vicino è Illarionov et al. (2026), da citare qui.

**2. Dal termine SINDy alla forma (2): il passaggio non è automatico (sez. 1)**

- Il termine cubico Bφ·Ḃφ² corrisponde all'espansione al primo ordine di αT/(1 + (T² + τ²Ṫ²)/B²). La forma razionale chiusa è una scelta del progetto.
- La corrispondenza vale solo se T è lineare in Bφ. Se il proxy scala come flusso ∝ Bφ² o simili, i termini cambiano grado. Con 15 definizioni di T il punto è rilevante.
- **Testo proposto:** «il lavoro SINDy motiva il termine di ordine più basso; la forma chiusa e la mappatura Bφ → T sono ipotesi del progetto».

**3. BIC e posteriori: la tensione va commentata (sez. 3)**

- Il BIC favorisce M0 in 30/30 confronti, mentre le posteriori assegnano a M1 e M2 masse non trascurabili.
- La spiegazione attesa è che, con profilo di τ piatto, la verosimiglianza marginale non paga quasi penalità di Occam per τ. Il BIC invece la addebita.
- I valori sono inoltre vicini ai prior: 19–36% attorno a 33% nel confronto a tre modelli, 40–56% attorno a 50% in quello a due.
- **Frase da aggiungere:** «Le posteriori restano prossime ai prior e riflettono soprattutto la non identificabilità di τ, non evidenza a favore di M2.»
- **Chiarimenti necessari:**
  - indicare se l'intervallo 19,2–36,0% è preso sulle varianti a prior fisso o anche sui prior;
  - «14 profili di τ completamente piatti» va scritto come «14/30» con il criterio numerico di piattezza;
  - va indicato se il profilo Br mascherato (0,19%) è fra i 14. Con una variazione dello 0,19% non è «completamente» piatto. Riportare «0,19%» invece di «0,1922%».

**4. Pilota Bφ (sez. 3)**

- **Forza dell'evidenza.** BF21 di 2,82 e 1,83 corrisponde a evidenza debole sulla scala di Jeffreys o di Kass & Raftery. Va detto esplicitamente.
- **Etichette.** Le sigle R1, C2 e C1 vanno definite nella sezione.
- **Copertura.** Se l'orientazione fallisce in tutto il ciclo 24 (0/20), il pilota poggia quasi solo sul ciclo 25. Va scritto, perché limita la copertura di fase.

**5. Sreedevi: la conclusione è troppo forte (sez. 5)**

- La differenza è di circa 2σ, assumendo indipendenza. Se i dati sono condivisi, l'indipendenza non vale.
- **Testo proposto:** «La nostra pipeline ottiene 0,76 ± 0,97° per 10²² Mx contro 3,19 ± 0,75° pubblicati (differenza 2,4 ± 1,2°, ≈ 2σ): l'ampiezza pubblicata non è riprodotta con la nostra pipeline, ma la discrepanza è marginale; differenze di catalogo e selezione sono da documentare.»

**6. Unità e definizioni (sez. 5)**

- A «+3,81° [1,30; 6,33]» manca l'unità, presumibilmente gradi per 10²² Mx. Va aggiunta e va indicato il tipo di intervallo (95%?).
- «±40° di longitudine» va specificato come distanza dal meridiano centrale.
- Va dichiarato se la soglia ±40° era prefissata o scelta post hoc. L'attenuazione a ±50° è compatibile con effetti di proiezione e va presentata come sensibilità, non come anomalia.

**7. Overclaim terminologici**

- **Bilancio.** «verifica osservativa della dipendenza dinamica» va sostituito con «test osservativo della dipendenza dinamica, che nel campione resta indeciso».
- **Sez. 2.** «interpretare il confronto come verifica dell'eq. (8)» va sostituito con «come test dell'eq. (8)».
- **Titolo sez. 1.** «la novità osservativa» va sostituito con «il contributo osservativo», per coerenza con i precedenti di Gao, di Kitchatinov & Olemskoy e di ARISE.
- **Uniformità.** Uniformare «pilot» in «pilota».

**8. Bibliografia formale**

- **Stato editoriale.** «Preprint accettato» è contraddittorio. Se il lavoro è accettato, citare rivista e anno di pubblicazione; altrimenti scrivere «preprint».
- **Shimizu & Hotta.** Nel link manca l'anno.
- **Anni di pubblicazione.**
  - Yeates et al. «2024» con arXiv di dicembre 2024: controllare l'anno della versione pubblicata.
  - Gottschling et al. «2022» con arXiv 2111: probabilmente corretto, da confermare.
- **Header.** «(13)–(17), (18)–(24)» può diventare «(13)–(24)».

**9. Altre precisazioni**

- **Br mascherato.** È indipendente dall'efficienza solo approssimativamente: contiene flusso decaduto di regioni precedenti. Basta «quasi indipendente», con rimando al controllo.
- **Rüdiger et al.** Il testo afferma che si testano «termini con segno», ma la sez. 3 non ne riporta l'esito. Aggiungere il risultato o un rimando.
- **Test BT.** Su 1–4,5 giorni il vantaggio della persistenza è atteso. Il risultato non va letto contro l'SFT. Con una fase diversa rispetto a Gottschling è un confronto, non una replica.

## C. Classificazione: originale, estensione, precedente

| Elemento | Classe | Precedente |
|---|---|---|
| Stima dell'effetto del tasso sull'efficienza per unità di flusso a T fissato, con controlli | **Originale**, nei limiti della ricerca dichiarata | Gao 2023 (fasi per tasso, solo tilt) |
| Confronto statica/dinamica dell'α-quenching su dati SHARP-HMI | **Originale come test osservativo**; l'ipotesi è di Bonanno & Arlt | Bonanno & Arlt 2025; Rüdiger et al. 2026 (teoria) |
| Proxy BL regionale normalizzato in flusso e area | **Estensione** | Kitchatinov & Olemskoy 2011; Olemskoy et al. 2013; ARISE (Wang et al. 2024) |
| Identità sinusoidale e degenerazione di τ | **Osservazione analitica**; la quantificazione della potenza C1 è del progetto | Illarionov et al. 2026 (degenerazione dei modelli) |
| Pilota Bφ | **Esplorativo**, non calibrato | Cameron et al. 2018 (proxy) |
| Contrasto tilt–flusso entro/fra regioni | **Originale nel disegno** | Sreedevi et al. 2024; Nogueira et al. 2026 |
| Mancata riproduzione di Sreedevi | **Replica** con esito marginale (~2σ) | Sreedevi et al. 2024 |
| Confronto bipoli/mappe realistiche | **Replica/estensione** | Yeates 2020; Luo et al. 2026 |
| Test BT a breve termine | **Estensione** a una fase diversa | Gottschling et al. 2022 |

Con le correzioni B1–B5 e B7 la sezione è integrabile. B6, B8 e B9 sono redazionali, ma vanno fatte prima della versione PDF.
