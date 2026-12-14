# Equazione (8): letteratura sulla dipendenza dal tasso di variazione dell'attività

14 dicembre 2026. Ricerca mirata di Claude, su richiesta di Gianluca, con le indicazioni aggiuntive della revisione di Codex.
Non è una bozza di articolo. Non usa risposte osservate del fit R1/C2: i file `results/EQ8_HMI/R1/OBSERVED*` non esistono e
non sono stati creati. Sono stati letti solo il protocollo, la nota di potenza e i metadati delle repliche.

**Domanda della nota.** L'efficienza BL, ε = Σ Φ d cos λ sin α H / Σ Φ, dipende solo da T oppure anche da τṪ, a parità di T?
Forma (1): ε ∝ 1/(1 + aT²). Forma (2): ε ∝ 1/(1 + a(T² + τ²Ṫ²)). T ∝ B_φ (proxy HMI √T_syn), τ in giorni.
[Nota di aprile, eq. 2, 4 e 8](sharp_bl_diagnostics.pdf) · [Protocollo R1/C2](PROTOCOL_EQ8_HMI_R1_C2.md)

**Nostra sensibilità (riferimento per tutto il file).** Nel generatore centrale della variante A (T = √T_syn, w = 7 CR), la
potenza di «dinamica rilevata» è 4,0%, 2,5%, 9,5% e 11,5% per soppressioni δ del 5, 10, 20 e 30%. δ è la riduzione relativa
di ε dal 1° al 3° quartile di |Ṫ| a T mediano. I τ veri corrispondenti sono 491, 715, 1077 e 1419 giorni.
[Esito potenza R1](../reviews/NOTE_CODEX/EQ8_POTENZA_A_R1_ESITO_20261214_PER_CODEX.txt) · [Protocollo, § Studio di potenza](PROTOCOL_EQ8_HMI_R1_C2.md)

**Legenda della lettura.**
- **[testo]**: letto nel PDF, con sezione, equazione o pagina.
- **[scheda]**: numero già verificato in `literature/NOTE_LETTURA_20261209/`; riusato senza rileggere.
- **[abstract]**: letto solo l'abstract (arXiv o editore).
- **[estratto]**: abstract non accessibile; contenuto visto solo nell'estratto di un motore di ricerca. Da verificare.
- **[nostro calcolo]**: deduzione nostra dai numeri pubblicati, non affermata dagli autori.

## (a) Che cosa c'era già e che cosa è nuovo

| Tema | Già nel repository | Nuovo in questo file |
|---|---|---|
| Forma di Bonanno & Arlt | Eq. 18–19 citate; «interpretazione di un termine ricostruito» ([EQ8_BL_LITERATURE](EQ8_BL_LITERATURE_AND_NEXT_TEST.md)) | Letto il testo: **nessun valore di τ** è dato. τ della nota dedotto dai coefficienti stampati: ≈ 4 anni [nostro calcolo] |
| Memoria e ritardo | Jouve et al. 2010, Hubbard & Brandenburg 2009, Kitchatinov & Olemskoy 2011 | Fournier, Arlt & Elstner 2018 [testo]; Rüdiger, Schultz & Bonanno 2026 [testo]; Brandenburg & Chatterjee 2018 [abstract] |
| Lavori che citano Bonanno & Arlt | nessuno | Tre citanti letti o controllati; un quarto (Rüdiger et al. 2026) trovato fuori dall'indice citazionale |
| Tilt e fase del ciclo | Stenflo & Kosovichev 2012, Li & Ulrich 2012, Illarionov 2015, Gao & Xu 2024, Pan 2026, Chen 2025 [schede] | Zhukova et al. 2022 (anti-Hale per fase) [testo]; Zharkova & Zharkov 2008 [estratto]; Mordvinov et al. 2022 [abstract] |
| Waldmeier e tasso di salita | Petrovay 2020 (Waldmeier e precursori) [scheda] | Kumar, Biswas & Karak 2022 [testo]; Biswas 2024 [abstract] |
| Ordini di grandezza | Karak & Miesch 2017, Jiao 2021, Jiang 2020, Jha 2020, Yeates 2024 [schede] | Conversione gradi di tilt → % di ε; inflow (Martin-Belda & Cameron 2017; Talafha, Petrovay & Opitz 2025) [abstract]; Simard et al. 2016 [abstract] |

**Esito in una riga per punto.**
1. Nessun lavoro trovato misura tilt, efficienza o resa polare in funzione di dB/dt **a parità di ampiezza**. Esistono solo
   confronti per fase o fra cicli, che non isolano Ṫ.
2. Dopo Bonanno & Arlt 2025, nessun lavoro testa il termine dinamico sui dati e nessuno stima τ in unità fisiche. Un lavoro
   teorico dello stesso gruppo (Rüdiger et al. 2026) introduce Ḃ nell'effetto α, ma con una dipendenza **asimmetrica** fra
   salita e declino, non pari come la forma (2).
3. Gli effetti di quenching in ampiezza pubblicati sono di circa 6–13% nei modelli e nei confronti fra cicli recenti. Fanno
   eccezione Jha et al. 2020 (campo locale, ≈ 50%) e il confronto fra cicli estremi di Jiao et al. 2021 (≈ 37%, nostro
   calcolo). Nessun numero pubblicato riguarda il solo tasso.

## 1. Test osservativi di una dipendenza dal tasso

**Ricerca.** Sono state cercate su arXiv, ADS ed editori le combinazioni di tilt, legge di Joy, efficienza BL, dipolo e
campo polare con rise rate, fase di salita o declino, dB/dt, Waldmeier e precursori polari. Abbiamo cercato anche risultati
nulli. **Nessun lavoro trovato confronta salita e declino a parità di ampiezza.** Nessuno usa Ṫ come covariata del tilt
o della resa per unità di flusso.

Regola applicata a ogni voce (Codex): un confronto per sola fase è informativo, ma da solo **non isola Ṫ**. Nelle fasi
cambiano insieme la latitudine media (legge di Joy e farfalla), l'ampiezza, il miscuglio di cicli vicino al minimo e la
frazione di regioni anomale.

### 1.1 Tilt e legge di Joy per fase del ciclo

| Lavoro | Dati | Risultato | Isola Ṫ? | Comparabilità con R1 |
|---|---|---|---|---|
| Stenflo & Kosovichev 2012, ApJ 745, 129 ([arXiv:1112.5226](https://arxiv.org/abs/1112.5226)) [scheda] | MDI 1996–2011, 160 079 BMR | «no significant variation of the average tilt angles with phase of the solar cycle» (Sez. 3, p. 12), **senza figura né tabella** | No: fase, nessun controllo d'ampiezza | Grandezza simile (tilt magnetico), nessun test del tasso. Nullo non quantificato |
| Li & Ulrich 2012, ApJ 758, 115 ([arXiv:1209.1642](https://arxiv.org/abs/1209.1642)) [testo, §4.4] | MWO 1974–2012 e MDI, tilt magnetici | Entro fasce di latitudine «the sunspot tilt angles are independent of cycle phases»: ≈ 2°, 6° e 12° nelle tre fasce (Fig. 13, conclusione 4). Il calo medio nel ciclo viene dalla migrazione in latitudine | No, ma separa la latitudine | Il controllo in latitudine è quello che serve anche a noi. Nullo descrittivo, senza intervallo |
| Illarionov, Tlatov & Sokoloff 2015, Sol. Phys. 290, 351 ([arXiv:1410.4933](https://arxiv.org/abs/1410.4933)) [scheda] | KPVT, MDI, HMI, bin di 2 anni | Bipoli grandi: andamento con la fase spiegato da migrazione e pendenza di Joy costante. Bipoli piccoli: comportamento quasi opposto | No | Il nostro campione SHARP è dominato da regioni grandi |
| Zharkova & Zharkov 2008, Adv. Space Res. 41, 881 ([DOI](https://doi.org/10.1016/j.asr.2007.02.082)) [estratto] | Ciclo 23, gruppi e regioni attive | Secondo l'estratto, i tilt «normali» medi annui crescono nella salita e calano nel declino | No: anno per anno, segue la migrazione | Non verificato sul testo; un solo ciclo |
| Pan, Liu, Su & Jiang 2026 ([arXiv:2607.08053](https://arxiv.org/abs/2607.08053)) [scheda] | HMI, cicli 24–25 | Conformità annua a Joy ≈ 0,9 nel 2009 e nel 2020, ≈ 0,65–0,7 dopo (Fig. 4, p. 6) | No: conformità di segno, per anno | Stessi dati HMI; misura il segno, non l'ampiezza del tilt |
| Chen et al. 2025 ([arXiv:2502.17990](https://arxiv.org/abs/2502.17990)) [scheda] | HMI LOS, ciclo 24 e salita del 25 | Anti-Joy al Sud nel declino 2017–2019 (§3.6) | No | Qualitativo; nessuna pendenza |
| Gao & Xu 2024 ([arXiv:2410.21715](https://arxiv.org/abs/2410.21715)) [scheda] | KK e MW, luce bianca | Dispersione del tilt nel **declino** legata al ciclo successivo; tilt medio no | No: tratta solo il declino | Domanda diversa (precursore) |

**Lettura.** I tre lavori con controllo esplicito o implicito della latitudine non trovano variazioni con la fase, ma
non danno un limite numerico. Quelli che trovano variazioni non controllano la latitudine né l'ampiezza.

### 1.2 Regioni anomale e fase

| Lavoro | Risultato | Isola Ṫ? | Rilevanza |
|---|---|---|---|
| Zhukova, Khlystova, Abramenko & Sokoloff 2022, MNRAS 512, 1365 ([arXiv:2203.01274](https://arxiv.org/abs/2203.01274)) [testo, §4, Fig. 4–5] | Ciclo sintetico di 14 838 regioni (cicli 16–18, 23, 24), 367 anti-Hale. Percentuale ≈ 2,5% e quasi costante nel ciclo; ≈ 1% nel primo anno; in crescita nel declino tardivo (anni 11–13), con barre d'errore grandi; picco ≈ 5% al minimo quando si sovrappongono i cicli (1–2 anni) | No: è un effetto di fase tardiva, dove T e \|Ṫ\| sono entrambi piccoli | H_i entra in ε. Un raddoppio della frazione anti-Hale da 2,5% a 5% riduce Σ H di circa 5% (1 − 2f; [nostro calcolo], a pesi uguali) |
| Mordvinov et al. 2022, MNRAS ([arXiv:2111.15585](https://arxiv.org/abs/2111.15585), [DOI](https://doi.org/10.1093/mnras/stab3528)) [abstract] | Le regioni non-Joy e anti-Hale producono surge di flusso residuo che disturbano il trasporto, cicli 21–24 | No | Riguarda la resa polare dopo il trasporto (test 5), non ε all'emersione |

### 1.3 Tasso di salita, effetto Waldmeier e campo polare

| Lavoro | Risultato | Isola Ṫ? | Rilevanza |
|---|---|---|---|
| Kumar, Biswas & Karak 2022, MNRAS Lett. 513, L112 ([arXiv:2203.11494](https://arxiv.org/abs/2203.11494)) [testo, §2, §3.3] | Il tasso di crescita del campo polare nei primi 3 anni dopo l'inversione correla con l'ampiezza del ciclo successivo (r = 0,99, p = 0,01, dati emisferici, Fig. 4a). Gli autori avvertono: «the reliability of this relation cannot be proven based on only three data points» | No: è un precursore. Non misura come cambia la sorgente col tasso | Il tasso entra come proprietà del campo polare, non dell'efficienza per unità di flusso |
| Biswas 2024, IAU Symp. 365 ([arXiv:2402.01851](https://arxiv.org/abs/2402.01851)) [abstract] | In SFT la correlazione precedente resta con flusso meridiano variabile e tilt stocastici | No | Modello, stessa domanda di precursore |
| Biswas, Karak & Cameron 2022, PRL 129, 241102 ([arXiv:2210.07061](https://arxiv.org/abs/2210.07061)) [abstract; già in EQ8_BL_LITERATURE] | Cicli con salite diverse hanno declini statisticamente simili; nel modello lo spiega la perdita di flusso toroidale per emersione | No | Un andamento di T può riflettere il serbatoio, non l'efficienza |

Per l'effetto Waldmeier come precursore (r = −0,82 fra tempo di salita e massimo) si rimanda a Petrovay 2020 [scheda
1907.02107, Fig. 5, p. 19].

### 1.4 Conclusione del punto 1

Non abbiamo trovato una misura osservativa che risponda alla domanda della nota: nessun precedente trovato nella ricerca
mirata di un test che usi Ṫ come covariata dell'efficienza a parità di T. Per la stessa ragione non c'è un valore di
letteratura con cui confrontare un eventuale risultato.

## 2. Lavori successivi a Bonanno & Arlt 2025

### 2.1 Che cosa dice Bonanno & Arlt 2025 [testo]

Bonanno, A. & Arlt, R. 2025, Sol. Phys. 300, 116 ([DOI](https://doi.org/10.1007/s11207-025-02531-y)). Dati: numero di
macchie mensile 1749–oggi, filtro Savitzky–Golay di 4 anni, ±√SSN alternato (§3).
- Eq. 6 (§3, p. 5): ẋ₁ = −0,012x₀ + 0,110x₁ − 0,004x₀x₁ − 0,002x₁² − 0,001x₀³ − 0,004x₀²x₁ − **0,016x₀x₁²** + 0,001x₁³,
  con x₀ = B_φ e x₁ = Ḃ_φ. Con filtro gaussiano, eq. 8: −0,001x₀³ e −0,022x₀x₁².
- Eq. 18 (§4, p. 8): α = α₀/(1 + δb² + τ²ḃ²) ≈ 1 − δb² − τ²ḃ². «This form implies that rapid changes in the magnetic
  field suppress the α-effect.» La forma è **pari** in ḃ.
- Eq. 19: ℰ ∝ α(B + τ_c Ḃ + O(τ_c² Ḃ²)), con τ_c tempo di correlazione turbolento. Gli autori citano come alternative la
  diffusività con quenching dinamico (Muñoz-Jaramillo et al. 2011), un α dipendente dal tempo (Kitiashvili & Kosovichev 2009)
  e le coppie magnetiche sulla circolazione meridiana (Passos et al. 2017).
- **Nessun valore numerico di τ o di δ.** L'unità di tempo non è dichiarata (anni secondo la lettura della Fig. 3, come
  annotato nel progetto MWO). Nessun riferimento a tilt, SHARP o test osservativi della sorgente.

**τ implicito nei coefficienti [nostro calcolo].** Nella forma della nota, 1 + a(T² + τ²Ṫ²), τ² è il rapporto fra i
coefficienti di x₀x₁² e di x₀³. Il rapporto non dipende dalla scala di T, perché T e Ṫ scalano insieme.
- Eq. 6: τ = √(0,016/0,001) = **4,0 anni ≈ 1460 giorni**. Con l'arrotondamento a tre decimali: 3,2–5,7 anni (1170–2100 d).
- Eq. 8: τ = 4,7 anni (1710 d), intervallo d'arrotondamento 3,8–6,7 anni.

Riserve:
- x₀³ = −0,001 è al limite della precisione stampata. L'intervallo è quindi largo.
- Nell'eq. 6 compare anche x₀²x₁ (Van der Pol), che la forma (2) non contiene.
- L'eq. 17 di Bonanno & Arlt contiene già un contributo cubico λ b³. Il rapporto dei coefficienti dà un τ della forma della
  nota solo assumendo che i due termini cubici vengano interamente dallo stesso quenching (Codex, 14/12). Il conto è
  corretto (√(0,016/0,001) = 4 unità di tempo, 1461 giorni se l'unità è l'anno; 3,21–5,74 anni per il solo
  arrotondamento), ma l'interpretazione è condizionata.
- La vicinanza ai 1419 giorni del generatore R1 a δ = 30% è un confronto d'ordine di grandezza, condizionato ai proxy,
  alla lisciatura e all'ampiezza fissata nel generatore.
- Il termine lineare in x₀ mescola ω² e l'α lineare, quindi l'ampiezza a non si ricava.
- Il τ dipende dallo stimatore della derivata: SG di 4 anni su √SSN mensile contro w = 7 CR su √T_syn nel nostro R1.
- Nel progetto MWO dell'utente il termine x₀x₁² risulta sempre negativo, ma la sua dominanza non è identificabile con questi
  dati (riepilogo S5–S39b, `MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/docs/RIEPILOGO_BONANNO_ARLT.md`, sola lettura).

### 2.2 Chi lo cita (verifica sui testi)

L'indice di Semantic Scholar elenca tre citanti (consultato il 14/12/2026). Una ricerca web ne ha trovato un quarto.

| Gruppo | Lavoro | Che cosa fa con Bonanno & Arlt | Lettura |
|---|---|---|---|
| (a) solo citazione | Guseva, Skene & Tobias 2026, «Data-driven discovery of dynamo cycle equations» ([arXiv:2603.29079](https://arxiv.org/abs/2603.29079), v2) | Una frase in §7: il loro modello «highlights the importance of cubic nonlinearities, recently discovered in empirical data-driven models of the solar cycle». Lavoro su un modello di dinamo 1D numerico, non sui dati solari | [testo] |
| (a) solo citazione | Illarionov, Kisielius, Stepanov & Kuzanyan 2026, Phys. Rev. E 113, L053202 ([arXiv:2603.10548](https://arxiv.org/abs/2603.10548)) | Citato in §I: «Apparently, the first data-driven attempt was recently carried out in [9]». Il loro α dipende solo da B, α(B) = exp(B²g(B²)). Risultato metodologico: con il solo numero di macchie, forma del quenching e numero di dinamo sono degeneri | [testo, §II–III] |
| (a) presunta | Chang 2025, Adv. Space Res. ([DOI](https://doi.org/10.1016/j.asr.2025.10.109)), «Sunspot numbers and spotless days around solar minimum» | Non verificabile: testo a pagamento, abstract non disponibile nelle banche dati aperte | non letto |
| (b) termine in Ḃ, solo teoria | Rüdiger, Schultz & Bonanno 2026, «Oscillating dynamo models with a time-nonlocal α effect» ([arXiv:2609.18933](https://arxiv.org/abs/2609.18933)) | Presenta Bonanno & Arlt come sostegno empirico al formalismo (§1). Nessun test sui dati | [testo, §1–5] |
| (c) stima di τ confrontabile | — | **Nessun lavoro trovato.** | — |

**Rüdiger, Schultz & Bonanno 2026 in dettaglio [testo].**
- Ricavano in SOCA ℰ ∝ α(B̄ − τ_corr Ḃ) (eq. 1, 18, 37). Il segno di τ_corr Ḃ è opposto a quello dell'eq. 19 di Bonanno &
  Arlt; il lavoro non discute la differenza.
- Le funzioni di quenching Φ e Φ̂ (eq. 27–28) dipendono da B e τ_corr Ḃ. Sono invarianti per (B, Ḃ) → (−B, −Ḃ), **non** per
  Ḃ → −Ḃ (§3). Nel semiciclo positivo «the α effect is quenched for negative Ḃ and antiquenched for positive Ḃ».
  Quindi la soppressione dipende dal segno di BḂ: differisce fra salita e declino. La forma (2) e l'eq. 18 sono invece pari.
- τ_corr è in unità del tempo di diffusione. I valori esplorati vanno da 0,01 a 1 (Fig. 1–8). «τ_corr = 1 is a rather long
  correlation time». La stima fisica è τ_corr = O(ℓ²/L²), «of order unity or smaller» per le celle giganti (§3, eq. 29).
  **Nessuna conversione in giorni.**
- Conseguenze nel modello: salite più brevi dei declini (ε_rise/dec fino a ≈ 0,25), relazione positiva tasso di salita–ampiezza
  (Waldmeier 2), nessuna relazione negativa tempo di salita–ampiezza (Waldmeier 1) (§1, §5).
- Previsione dichiarata (§1): «source proxies based on active-region tilt or dipole moment may correlate not only with
  activity level, but also with its temporal derivative». È una proposta, non un risultato.

### 2.3 Altri modelli con memoria o con dB/dt (2015–2026)

| Lavoro | Meccanismo | Scala temporale | Lettura |
|---|---|---|---|
| Fournier, Arlt & Elstner 2018, A&A 620, A135 ([arXiv:1808.08135](https://arxiv.org/abs/1808.08135)) | Sorgente BL ritardata: S ∝ B_φ(t − τ_i)/(1 + (B_φ/B_quench)²) (eq. 3), con ritardo dipendente dal campo τ_delay = τ₀(B_φ/B_eq)^α, α fra −0,91 e −2 (eq. 6–7). «The non-linearity of the delay acts as a quenching mechanism» | τ₀ in unità del tempo di diffusione; 10⁻³ nel caso SOLAR (Tab. 1) | [testo, §2] |
| Brandenburg & Chatterjee 2018, Astron. Nachr. 339, 118 ([arXiv:1802.04231](https://arxiv.org/abs/1802.04231)) | Non località spazio-temporale della f.e.m. tramite un'equazione di evoluzione per ℰ | non nell'abstract | [abstract] |
| Passos, Miesch, Guerrero & Charbonneau 2017, A&A 607, A120 ([arXiv:1702.02421](https://arxiv.org/abs/1702.02421)) | Coppie magnetiche modificano la circolazione meridiana nella simulazione EULAG: è l'alternativa proposta da Bonanno & Arlt per il termine in ḃ² | — | [abstract] |
| Simard, Charbonneau & Dubé 2016, Adv. Space Res. ([arXiv:1604.01533](https://arxiv.org/abs/1604.01533)) | α estratto dalla simulazione EULAG «drops by a factor of three between the minimum and maximum phases of the magnetic cycle» | quenching per fase; non separa ampiezza e tasso | [abstract] |

I modelli con ritardo del 2006–2014 (Wilmot-Smith et al., Jouve et al. 2010, Hazra et al. 2014) e la memoria della f.e.m.
(Hubbard & Brandenburg 2009) sono già in [EQ8_BL_LITERATURE](EQ8_BL_LITERATURE_AND_NEXT_TEST.md). Lì si nota anche che un
ritardo puro dà al primo ordine un termine **dispari** in Ṫ.

## 3. Ordini di grandezza attesi

### 3.1 Da gradi di tilt a percentuale di efficienza

ε contiene sin α. Per uno spostamento Δα del tilt medio, Δε/ε ≈ Δα · cot α (Δα in radianti). Con una dispersione gaussiana
dei tilt di larghezza fissa, ⟨sin α⟩ = sin μ · exp(−σ²/2): il fattore di dispersione si semplifica nel rapporto, quindi la
stessa formula vale per il tilt medio μ [nostro calcolo, ipotesi gaussiana]. Calcolo esatto, 1 − sin(α − Δα)/sin α:

| Latitudine | Tilt, Joy 23° sin λ (nostro HMI) | −1° | −2° | Tilt, Joy 30° sin λ (generatore) | −1° | −2° |
|---:|---:|---:|---:|---:|---:|---:|
| 10° | 4,0° | 25% | 50% | 5,2° | 19% | 38% |
| 15° | 6,0° | 17% | 34% | 7,8° | 13% | 26% |
| 20° | 7,9° | 13% | 25% | 10,3° | 10% | 19% |
| 25° | 9,7° | 10% | 20% | 12,7° | 8% | 16% |
| 30° | 11,5° | 9% | 17% | 15,0° | 7% | 13% |

Fonti delle pendenze: ≈ 23°/sin λ nel nostro HMI ([rassegna, §3](LITERATURE_FULLTEXT_QUENCHING_20261202.md)); 30° nel
generatore del [protocollo R1](PROTOCOL_EQ8_HMI_R1_C2.md), fra 28,6° e 32,1° della letteratura.

- Una riduzione **additiva** di 1–2° vale dal 7% al 50% secondo la latitudine. Non equivale sempre al 5–10%.
- Una riduzione **moltiplicativa** del tilt (α → 0,88 α) vale ≈ 12% di ε a ogni latitudine, perché sin α ≈ α sotto ~15°.
- Se il flusso pesa soprattutto fra 10° e 25° di latitudine, un calo uniforme di 1° vale circa 10–25% di ε. La
  distribuzione in latitudine del nostro campione non è stata ricontrollata per questo file.

### 3.2 Effetti pubblicati, convertiti in percentuale

| Fonte | Meccanismo e grandezza | Effetto | % su ε o dipolo | Comparabilità con il nostro δ |
|---|---|---|---|---|
| Karak & Miesch 2017, ApJ 847, 69 [scheda 1706.08933, Fig. 10, p. 9] | Tilt quenching moltiplicativo nel modello 3D BL | 0,5–1° a 15°, 1–2° a 20–30°, 2,5–3° a 34° | **≤ 12–13%** sul tilt (≈ lo stesso su ε) | Ampiezza, su tutto l'intervallo di B. Bastano a limitare la crescita della dinamo nel modello |
| Jiao, Jiang & Wang 2021, A&A 653, A27 [scheda 2106.11615, eq. 11] | Coefficiente di Joy contro ampiezza del ciclo, T = −0,00107 S_n + 0,61 | Cicli 24 → 25: 0,487 → 0,440 | −9,6% | Fra cicli, luce bianca. Fra i cicli 24 e 19 (S_n 115,3 come nella scheda e 285,0, SILSO v2): −37% [nostro calcolo] |
| Jiang 2020, ApJ 900, 19 [scheda 2007.07069] | Forma a radice, cicli 24 → 25 | T 1,48 → 1,39 | −6,2% | Fra cicli |
| Yeates et al. 2024 [scheda 2412.02312, Fig. 7b] | Tilt quenching da plage | T_lin = 0,44 − 0,07 ΔΦ_cyc, r = −0,50, p = 0,1 | debole | Gli autori la chiamano «weak evidence» |
| Jha et al. 2020, ApJL 889, L19 [scheda 1912.13223] | γ₀ contro B_max locale | calo ≥ 15° di γ₀ ≈ 30° sopra ~2 kG | ≈ 50% [nostro calcolo] | Campo locale della regione, non T globale né Ṫ |
| Martin-Belda & Cameron 2017, A&A 597, A21 ([arXiv:1609.01199](https://arxiv.org/abs/1609.01199)) [abstract] | Inflow verso le regioni, SFT | dipolo −30%; il rapporto è 9% più alto dopo cicli molto deboli che dopo cicli molto forti | 9% fra estremi | Agisce dopo l'emersione: resa polare (test 5), non ε iniziale |
| Talafha, Petrovay & Opitz 2025, Sol. Phys. ([DOI](https://doi.org/10.1007/s11207-025-02466-4)) [abstract] | Inflow con ampiezza variabile nel ciclo, insieme a LQ e TQ | contributo netto al dipolo più basso | 10–25% | Come sopra; l'inflow segue il flusso presente, non il suo tasso |
| Simard et al. 2016 [abstract] | α turbulento in simulazione EULAG | fattore 3 fra minimo e massimo | ≈ 67% | α di campo medio, non BL; fase, non tasso |
| Bonanno & Arlt 2025 con τ ≈ 4 anni [nostro calcolo, §2.1] | Forma (2) | nel nostro generatore τ = 1419 d dà δ = 30% (con a = 10% di riduzione a T mediano) | ≈ 30% | **Unico numero riferito al tasso**, ma dedotto da coefficienti arrotondati e condizionato all'ampiezza a del generatore |

### 3.3 Confronto con la nostra sensibilità

- Gli effetti di ampiezza più citati (Karak & Miesch, Jiao fra cicli vicini, Jiang) stanno fra 6% e 13%. Il nostro R1 rileva
  il 10% di soppressione dinamica nel 2,5% delle repliche e il 30% nell'11,5%.
- Il δ del nostro test è un contrasto in |Ṫ| a T fissato. Gli effetti di tabella sono contrasti in ampiezza. Non sono la
  stessa grandezza: servono solo come scala di ciò che i modelli considerano un effetto sufficiente.
- Il solo numero legato al tasso viene da Bonanno & Arlt per nostra deduzione. Preso alla lettera, cade vicino al 30% del
  nostro generatore, cioè dove la potenza è 11,5%.
- Scale temporali: Bonanno & Arlt usano 275 anni e un filtro di 4 anni; noi due cicli HMI e una finestra di 7 CR. Rüdiger et
  al. lavorano in unità adimensionali del tempo di diffusione.

## Che cosa implica per la lettura del fit HMI

- Un esito «dinamica non rilevata» è quello atteso per quasi tutti gli scenari di letteratura. Non sarebbe un'evidenza
  contro il termine di Bonanno & Arlt né contro la forma (2).
- Non esiste un τ pubblicato in giorni con cui confrontare un intervallo di τ. L'unico riferimento è il nostro ≈ 4 anni dai
  coefficienti stampati, con intervallo d'arrotondamento 3,2–5,7 anni. È dentro la griglia del protocollo (fino a 3000 d).
  La potenza dice che τ sarebbe identificato in ≤ 2% delle repliche.
- La teoria più vicina alla nota (Rüdiger et al. 2026) prevede una dipendenza **asimmetrica** fra salita e declino. La forma
  (2) è pari. Il protocollo R1 include già la crescita sola (M4) e i coefficienti b₊, b₋. Un'eventuale asimmetria andrebbe
  letta come compatibile con modelli dispari o con ritardo, non come sostegno alla forma (2).
- I confronti per fase della letteratura non controllano la latitudine. Dove la latitudine è controllata (Li & Ulrich 2012;
  Stenflo & Kosovichev 2012) non si vede variazione con la fase, senza un limite numerico. Il nostro test controlla
  latitudine, flusso ed età: nessun precedente trovato nella ricerca mirata.
- Vicino al minimo la frazione anti-Hale può raddoppiare (≈ 2,5% → 5%; Zhukova et al. 2022), con un effetto su Σ H di circa
  5% a pesi uguali. È piccolo rispetto alla nostra soglia, ma va ricordato nelle celle con T basso.
- Una conversione da gradi di tilt a efficienza va sempre fatta per latitudine (tabella 3.1). Un risultato espresso in gradi
  non si confronta con il 10–13% di Karak & Miesch senza questa conversione.

## Non letto o non verificato

- Sivaraman, Gupta & Howard 1999, Sol. Phys. 189, 69 ([DOI](https://doi.org/10.1023/A:1005277515551)): un estratto web
  attribuisce ai tilt residui «a slight systematic variation with phase». Abstract non accessibile: **non usato**.
- Zharkova & Zharkov 2008: solo estratto (vedi §1.1).
- Chang 2025 (ASR): non letto.
- Howard 1991 e Howard, Sivaraman & Gupta 2000 (Sol. Phys. 196, 333): citati da altri per una dipendenza dalla fase; non letti.
- Muñoz-Jaramillo, Nandy & Martens 2011 e Kitiashvili & Kosovichev 2009 (citati da Bonanno & Arlt): non letti.
- Javaraiah 2025 ([arXiv:2503.14236](https://arxiv.org/abs/2503.14236)): letto l'abstract; tratta la pendenza di Joy fra
  cicli e il trasporto di momento angolare, non la fase. Non rilevante per il tasso.

## PDF scaricati

In `literature/pdf/`: 2609.18933, 2603.10548, 2603.29079, 1808.08135, 2203.11494, 2203.01274, 2402.01851, 2503.14236.
Il PDF di Bonanno & Arlt (open access) è stato letto dalla copia locale dell'utente; non è stato copiato.

## Fonti aperte (oltre a quelle già nelle schede)

- [Bonanno & Arlt 2025, Sol. Phys. 300, 116](https://doi.org/10.1007/s11207-025-02531-y)
- [Rüdiger, Schultz & Bonanno 2026, arXiv:2609.18933](https://arxiv.org/abs/2609.18933)
- [Guseva, Skene & Tobias 2026, arXiv:2603.29079](https://arxiv.org/abs/2603.29079)
- [Illarionov et al. 2026, Phys. Rev. E 113, L053202](https://doi.org/10.1103/dpsp-bwkh) · [arXiv:2603.10548](https://arxiv.org/abs/2603.10548)
- [Fournier, Arlt & Elstner 2018, A&A 620, A135](https://arxiv.org/abs/1808.08135)
- [Brandenburg & Chatterjee 2018, Astron. Nachr. 339, 118](https://arxiv.org/abs/1802.04231)
- [Passos et al. 2017, A&A 607, A120](https://arxiv.org/abs/1702.02421)
- [Simard, Charbonneau & Dubé 2016](https://arxiv.org/abs/1604.01533)
- [Zhukova et al. 2022, MNRAS 512, 1365](https://arxiv.org/abs/2203.01274)
- [Mordvinov et al. 2022, MNRAS](https://arxiv.org/abs/2111.15585)
- [Kumar, Biswas & Karak 2022, MNRAS Lett. 513, L112](https://arxiv.org/abs/2203.11494)
- [Biswas 2024, IAU Symp. 365](https://arxiv.org/abs/2402.01851)
- [Biswas, Karak & Cameron 2022, PRL 129, 241102](https://arxiv.org/abs/2210.07061)
- [Martin-Belda & Cameron 2017, A&A 597, A21](https://arxiv.org/abs/1609.01199)
- [Talafha, Petrovay & Opitz 2025, Sol. Phys.](https://doi.org/10.1007/s11207-025-02466-4)
- [Zharkova & Zharkov 2008, Adv. Space Res. 41, 881](https://doi.org/10.1016/j.asr.2007.02.082)
- [Indice citazioni Semantic Scholar per Bonanno & Arlt 2025](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1007/s11207-025-02531-y?fields=citations.title)

**Revisione di Codex (14/12).** Conto di τ confermato, interpretazione condizionata (sopra). Conversione tilt–efficienza
confermata: 1 − sin(α − Δα)/sin α vale circa 17% e 34% per cali di 1° e 2° da un tilt di 6°, circa 7% e 13% da 15°.
Lettura di Rüdiger, Schultz & Bonanno 2026 confermata (risposta asimmetrica, tempo di correlazione in unità del tempo di
diffusione).

## Ricerca aggiuntiva di Codex (14/12), indipendente da Bonanno & Arlt

Fonti indicate e verificate da Codex; qui riportate come sua lettura.
- **Gao 2023, figure 2–3.** È il precedente osservativo più vicino trovato: usa il gradiente del numero annuo di gruppi di
  macchie per definire salita, massimo e declino nei cicli 21–23, poi confronta le distribuzioni del tilt e trova
  comportamenti diversi fra i cicli. Il gradiente serve a definire le fasi. Resta aperto se, alla stessa ampiezza, un tasso
  diverso cambi l'efficienza Babcock–Leighton.
- **Li & Ulrich 2012, § 4.4.** Il tilt medio cala nel corso del ciclo, ma entro fasce di latitudine resta sostanzialmente
  stabile: la migrazione verso l'equatore può dominare un confronto per fase.
- **Kosovichev & Stenflo 2008, § 2.** Su 715 bipoli seguiti nei primi giorni la legge di Joy si stabilisce durante la
  crescita del flusso. È la velocità del singolo bipolo, non il Ṫ emisferico; motiva il controllo dell'età nel fit.
- **Hubbard & Brandenburg 2009; Jouve, Proctor & Lesur 2010.** Memoria del trasporto turbolento e ritardo di risalita nella
  sorgente BL: motivazioni teoriche indipendenti per verificare se la storia del campo conta. Nessuno dei due misura il τ
  della legge di soppressione sui dati solari.

**Novità del test HMI, formulazione precisa.** Esistono confronti del tilt per fase, anche con fasi definite tramite il
tasso (Gao 2023). Nelle due ricerche mirate non è stato trovato un lavoro che stimi l'effetto di Ṫ sull'efficienza per
unità di flusso a T fissato: è questo il confronto specifico del test HMI.
