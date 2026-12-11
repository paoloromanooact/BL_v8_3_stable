# Rassegna della letteratura sul tilt quenching dei gruppi di macchie e delle regioni attive (lettura dei testi completi)

Data: 2 dicembre 2026. Questa rassegna si basa sui testi completi (PDF arXiv o PDF dell'editore) scaricati ed estratti in locale con `pdftotext`. In un solo caso (Dasi-Espuig et al. 2010) il testo completo è stato letto tramite la versione HTML di ar5iv. Le pagine A&A (aanda.org) e DOAJ hanno restituito HTTP 403. Ogni voce indica in quale parte del testo si trovano i numeri. Ciò che **non** è stato verificato nel testo completo è segnato con **[NON VERIFICATO]**.

## Convenzioni e conversione delle unità

- Le pendenze di Joy compaiono in due forme:
  - lineare, α = m|λ| (in gradi per grado);
  - sinusoidale, γ = γ0 sin λ (in gradi per unità di sin λ).
- Nella fascia delle macchie si ha sin λ ≈ λ·π/180. Quindi γ0 [°/unità sin λ] ≈ 57,3 · m [°/°].
- La nostra pendenza HMI/SHARP, circa 23° per unità di sin λ, corrisponde a m ≈ 0,40 °/°.
- Nella letteratura la parola "quenching" ha due sensi diversi. Nell'introduzione di Qin et al. (2025) si chiamano TQ1 e TQ2:
  - **TQ1 (tra cicli).** La media del tilt di un ciclo, o il suo coefficiente normalizzato per la latitudine, è anticorrelata con l'ampiezza del ciclo. Si confronta un numero per ciclo con un numero per ciclo.
  - **TQ2 ("locale").** Il tilt dipende dalle proprietà magnetiche della singola regione (Bmax o flusso). Per esempio cresce e poi cala sopra circa 2 kG.
  - Il nostro risultato (a) non è né TQ1 né TQ2 in senso stretto. È una dipendenza **entro il ciclo** dall'attività emisferica, regione per regione. Il risultato (b) è un test di tipo TQ2 sul flusso, a parità di attività.

---

## 1. Tilt quenching e intensità del ciclo (TQ1)

### 1.1 Dasi-Espuig, Solanki, Krivova, Cameron & Peñuela 2010, A&A 518, A7 (arXiv:1005.1774)

- **Dati.**
  - Tilt in luce bianca di Mount Wilson (MW, 1917–1985) e Kodaikanal (KK, 1906–1987), cicli 15–21. A MW mancano i primi anni del ciclo 15.
  - L'intensità del ciclo è l'area totale delle macchie del ciclo (Balmaceda et al. 2009).
  - Sono esclusi i gruppi con separazione delle polarità >16° e i tilt nulli. Circa il 22% (MW) e il 30% (KK) dei tilt sono "zero", cioè gruppi unipolari.
- **Metodo.**
  - Media del tilt sul ciclo, pesata per area: ⟨α_w⟩ = ΣA_jα_j/ΣA_j.
  - Normalizzazione per la latitudine media: ⟨α⟩/⟨λ⟩.
  - Correlazione con l'intensità dello stesso ciclo e del ciclo successivo.
- **Risultati** (Sez. 2.3, Tab. 1, Tab. 2, Fig. 4–5, abstract):
  - Legge di Joy forzata per l'origine: α = (0,26 ± 0,05)λ (MW) e α = (0,28 ± 0,06)λ (KK).
  - Tilt medio sui cicli pesato per area (Tab. 1): il ciclo 19 ha il valore più basso. MW: 3,84 ± 0,33°, contro 5,08–5,83° degli altri cicli.
  - ⟨α⟩/⟨λ⟩ contro l'intensità dello stesso ciclo: **rc = −0,95 (MW, 99,9%) e −0,93 (KK)** (abstract, Tab. 2).
  - Prodotto (intensità × tilt normalizzato) contro l'intensità del ciclo successivo: rc = 0,65 (MW, 89%) e 0,70 (KK, 92%) (Fig. 5).
- **Limiti dichiarati.**
  - Solo 7 cicli.
  - In ogni ciclo la dispersione per fasce di 5° è troppo grande per una pendenza di Joy affidabile: r² fino a 0,17 (MW) e 0,026 (KK).
  - Le barre d'errore sono limiti inferiori.
- **Natura del test.** È un test **tra cicli** (TQ1), con un punto per ciclo.

### 1.2 Corrigendum: Dasi-Espuig et al. 2013, A&A 556, C3

- La pagina A&A ha restituito 403, quindi il testo del corrigendum **non è stato letto direttamente [NON VERIFICATO]**.
- Dal riassunto di Jiao et al. 2021 (Sez. 1 e Tab. 1), letto per intero: per «Dasi-Espuig 2010 (as well as their corrigendum)» Jiao riportano **r = −0,79 (p = 0,10)** per MW e **r = −0,93 (p = 0,02)** per KK, senza dire esplicitamente che siano i valori dopo la correzione.
- Senza normalizzazione per la latitudine: r = −0,59 (p = 0,3) per MW e −0,77 (p = 0,04) per KK.
- Da un estratto di ricerca, non verificato: l'errore riguardava la Fig. 4a, che univa tilt KK a latitudini MW.

### 1.3 Ivanov 2012, Geomagn. Aeron. 52, 999 — **[NON VERIFICATO: nessun testo completo accessibile]**

Dal riassunto di Jiao et al. 2021 (Sez. 1, Tab. 1):

- KK: r = −0,91 (p = 0,02). MW: r = −0,65 (p = 0,09).
- Per MW la correlazione dipende dal ciclo 19: scende a r = −0,23 senza di esso.
- Il catalogo di Pulkovo (cicli 18–21) dà una debole correlazione **positiva**, r = 0,25.
- Con il metodo dei bin, per KK si passa da r = −0,91 a −0,62.

### 1.4 McClintock & Norton 2013, Sol. Phys. 287, 215 (arXiv:1305.3205)

- **Dati.** Tilt in luce bianca di MW, 1917–1985, cicli 15/16–21, divisi per emisfero.
- **Risultati** (abstract, Eq. 5–6, Fig. 3):
  - Legge di Joy per emisfero, con intercetta: γ_N = 0,26θ + 0,58 e γ_S = 0,13θ + 1,38. Raccomandano una pendenza tra 0,13 e 0,26, senza forzare lo zero all'equatore.
  - Tilt medio (cicli 16–21): N 4,7° ± 0,26 e S 3,6° ± 0,27. La differenza, 1,1°, è significativa a 3σ.
  - Tilt normalizzato pesato per area contro l'area delle macchie (cicli 15–21): **r_N = −0,29, r_S = −0,83 (p = 2,1%), r_tot = −0,75 (p = 5,0%)**. L'emisfero nord **non** mostra dipendenza.
  - I tilt bassi del ciclo 19 sono dovuti all'emisfero sud.
  - "Il rumore di un processo stocastico domina e non permette di determinare la pendenza di Joy su scala di 11 anni."
  - Deviazione standard del tilt: 29–31° in tutti i cicli.
- **Rilevanza per noi.** Analisi per emisfero e per ciclo. Il quenching tra cicli compare a sud e sul Sole intero, non a nord.

### 1.5 Cameron, Jiang, Schmitt & Schüssler 2010, ApJ 719, 264 (arXiv:1006.3061)

Nota: è ApJ 719, 264 e non ApJL 719 L1.

- **Tipo di lavoro.** Modello di trasporto del flusso superficiale (SFT), 1913–1986. Le sorgenti vengono da Greenwich/USAF/NOAA. I tilt per ciclo vengono da MW+KK.
- **Metodo.**
  - Legge di Joy α = T_n √|λ| per ciclo, con T_n = ΣA_iα_i/ΣA_i√|λ_i| (Eq. 9).
  - Fattore costante g = 0,7 sui tilt, per rappresentare gli inflow.
- **Risultati** (Sez. 2 e 4):
  - Il ciclo 19 è sistematicamente basso a tutte le latitudini (Fig. 2–3).
  - Con i tilt variabili da ciclo a ciclo e η_r = 0, il modello inverte i campi polari a ogni ciclo e riproduce il flusso aperto.
  - Senza variazione dei tilt, il debole ciclo 20 non avrebbe compensato il campo polare lasciato dal ciclo 19.
- È un lavoro di modellistica e non contiene una nuova misura dei tilt.

### 1.6 Jiang 2020, ApJ 900, 19 (arXiv:2007.07069)

- **Dati.** Tilt MW+KK, cicli 15–21. S_n è il massimo del SSN v2 lisciato su 13 mesi.
- **Risultati** (Sez. 2, Eq. 1–4, Fig. 1):
  - Latitudine media contro l'intensità: λ_n = 12,03 + 0,015 S_n (p = 0,0054).
  - **T_n = 1,72 − 0,0021 S_n** (forma con radice quadrata, α = T_n√|λ|). Correlazione −0,7, p = 0,063. L'autore la definisce "debole anticorrelazione", con grande incertezza su ogni T_n.
  - I T_n differiscono fino al 40%, ma il tilt medio del ciclo varia solo di 1° (5,33° contro 4,30°), perché T_n e λ cambiano in direzioni opposte.
  - Nelle simulazioni SFT il quenching in latitudine ha un effetto paragonabile a quello del quenching del tilt.
  - Scenari di Fig. 2: ±20% su T_n e ±10% sulla latitudine per il ciclo 17; −30%/+20% per il ciclo 14; +40%/−20% per il ciclo 19.
- **Limite.** I dati di tilt coprono solo i cicli 15–21.

### 1.7 Jiao, Jiang & Wang 2021, A&A 653, A27 (arXiv:2106.11615) — lavoro chiave per TQ1

- **Dati.**
  - DPD (Debrecen), gennaio 1974–gennaio 2018, cicli 21–24, entro ±60° CMD.
  - Due campioni: DPD_all (tutte le osservazioni giornaliere) e DPD_max (una per gruppo, alla massima area).
  - In più MW e KK (cicli 15–21), tutti in luce bianca.
  - Filtro sulla separazione delle polarità, Δs > 2,5°.
- **Metodi.**
  - Tre stimatori del coefficiente di tilt: normalizzazione (Eq. 6–7), fit su bin di 5° e **fit lineare non binnato** pesato con σ_α = −6,3 log10(Area) + 35 (Eq. 2).
  - Forme lineare (Eq. 4) e con radice quadrata (Eq. 5), passanti per l'origine.
  - Esperimenti Monte Carlo (Sez. 3.3).
  - Criterio di significatività c = [max(T) − min(T)]/max(σ_T) ≥ 3 (Eq. 3).
- **Risultati principali.**
  - Tab. 3. Tilt medio di DPD_all: 5,77° (Δs ≥ 0) e 6,55° (Δs ≥ 2,5°). σ_α scende da 27,0° a 22,6°.
  - Tab. 5–6, solo DPD, cicli 21–24. Correlazione tra coefficiente e S_n da −0,62 (p = 0,22) a −0,98 (p = 0,05), a seconda del metodo. Esempi di T_lin^all (Δs ≥ 2,5°, non binnato): 0,37 ± 0,007 (ciclo 21) e 0,47 ± 0,014 (ciclo 24).
  - Monte Carlo (Fig. 6). La dispersione dei tilt abbassa la correlazione attesa: CC = −1/√(1 + kσ_α²) (Eq. 10). Il metodo non binnato con forma lineare è il più robusto.
  - **Emisferi separati** (Sez. 3.4.1, Tab. 7). Otto punti (2 emisferi × 4 cicli), con l'area emisferica come intensità: **r = −0,84 (p = 0,02)** (Conclusione 6). Con Δs ≥ 2,5° e fit binnato: r = −0,76, livello di confidenza 97%.
  - **MW + DPD combinati, cicli 15–24** (Sez. 3.4.2, Fig. 7, Eq. 11): **T_lin = −0,00107·S_n + 0,61, r = −0,85, p = 0,01**. Senza i cicli 15 e 19: r = −0,87, p = 0,01.
  - Il filtro Δs aumenta i tilt di circa il 18% rispetto a Dasi-Espuig 2010 e Jiang 2020.
  - Nei cicli forti la legge di Joy satura alle alte latitudini (radice quadrata). Nei cicli deboli è lineare (Sez. 3.1, χ² delle Tab. 5–6).
- **Ordine di grandezza in unità nostre.** dT/dS_n = −0,00107 °/° per unità di SSN, cioè circa **−6,1° per unità di sin λ ogni 100 di SSN**. Dal ciclo 21 (S_n ≈ 233) al ciclo 24 (S_n ≈ 116) la variazione prevista è circa +0,125 °/°, cioè circa +7° per unità di sin λ (da 0,36 a 0,49, +35%).
- **Limiti.**
  - Pochi cicli: con 4 cicli DPD, p = 0,06.
  - Solo luce bianca.
  - Il test è tra cicli.

### 1.8 Işık, Işık & Kabasakal 2018, IAU Symp. 340, 133 (arXiv:1804.10479)

- **Dati.** Disegni di macchie di Kandilli, cicli 19–24 (1954,6–2017,8), confrontati con DPD.
- **Risultati** (Sez. 3, Fig. 3):
  - Joy forzata per l'origine: 0,398 ± 0,006. Per |λ| < 30°: 0,405 ± 0,007. Con intercetta: α = (0,328 ± 0,015)λ + (1,34 ± 0,27).
  - ⟨α⟩/⟨λ⟩ contro l'intensità: **r = −0,57, p = 0,23 (S > 3°)** e r = −0,75, p = 0,08 (S > 2,5°).
- **Conclusione.** "Our results do not indicate a clear anti-correlation." Il risultato dipende dal criterio di selezione.

### 1.9 Wang, Colaninno, Baranyi & Li 2015, ApJ 798(1), art. 50 ([DOI](https://doi.org/10.1088/0004-637X/798/1/50), arXiv:1412.2329)

- **Dati.**
  - Magnetogrammi MW (Li & Ulrich), cicli 21–23.
  - MW in luce bianca, cicli 16–21 (non 16–23: le misure di Howard si fermano al 1985).
  - DPD (umbra U, e umbra+penombra+pori UPP), cicli 21–23.
- **Risultati** (Sez. 3–4, Fig. 3 e 6, Tab. 1–2):
  - Pendenza basata sulle mediane, magnetogrammi MW: da 0,47 ± 0,05 (ciclo 22) a 0,57 ± 0,03 (ciclo 21).
  - DPD/U: da 0,34 ± 0,02 a 0,46 ± 0,06. DPD/UPP: da 0,36 ± 0,03 a 0,44 ± 0,04.
  - Medie su più cicli: MW/MAG 0,46 ± 0,03 (mediane 0,52 ± 0,03); DPD/U 0,28 ± 0,03 (0,40 ± 0,04); MW/WL 0,20 ± 0,01 (0,27 ± 0,01).
  - I tilt in luce bianca sono sistematicamente minori. Le cause sono i "gruppi" unipolari e il plage, che ha tilt maggiore.
  - "Neither the magnetic nor the white-light tilt angles show any clear evidence for systematic variations among these three cycles."
  - Dopo la normalizzazione per la latitudine il ciclo 19 resta anomalo. Pulkovo dà ≈0,40, il doppio di MW/WL, ma con lacune.
- **Conclusione.** "It remains unclear whether any systematic relationship exists between tilt angle and cycle amplitude during cycles 16–23."

### 1.10 Tlatova et al. 2018, Sol. Phys. 293, 118 (arXiv:1807.07913)

- **Dati.** Disegni digitalizzati di MW con polarità, gennaio 1917 – ottobre 2016 (20 318 giorni; cicli 15–24, il 24 incompleto), organizzati in "coppie di bipoli".
- **Risultati** (abstract, Sez. 4, Tab. 3):
  - γ = (0,20 ± 0,08) sin(2,80φ) + (−0,00 ± 0,06), con γ e φ in radianti (ampiezza ≈ 11,5°). Gli autori riportano un massimo del tilt a 25–30° di latitudine (nella Tab. 1 visibile solo al Nord).
  - Pendenza A per ciclo, fit su ±10–25° (Tab. 3): 15: 0,50; 16: 0,53; 17: 0,44; 18: 0,49; **19: 0,36**; 20: 0,47; 21: 0,50; 22: 0,53; 23: 0,53; **24: 0,41 ± 0,04**. Il ciclo 24, debole, è tra i più bassi, cioè l'opposto di quanto ci si attende da TQ1.
  - Correlazione di rango tra A del ciclo n e il SSN del ciclo n+1: τ = −0,409 (p = 0,25).
  - Jiao et al. ricavano dalla Tab. 3 una correlazione con l'intensità dello stesso ciclo di circa −0,4 (non verificabile su Tlatova: con l'SSN della Tab. 3 si ottiene Spearman −0,12, Pearson −0,30).
- **Conclusione.** "Larger tilts do not seem to result in stronger solar cycles."

### 1.11 Yeates, Bertello, Pevtsov & Pevtsov 2024, arXiv:2412.02312 ("Latitude quenching nonlinearity in the solar dynamo")

La rivista non è verificata.

- **Dati.** Regioni di plage da mappe sinottiche Ca II K, 1923–1985 (cicli 16–21), con polarità da MW. Tilt magnetico-cromosferico.
- **Metodo.** Fit non binnato α = T_lin|λ0| per emisfero e ciclo, come in Jiao 2021 (Sez. 3.2).
- **Risultati** (Fig. 7):
  - Latitudine contro ampiezza del ciclo: r = 0,88, p = 0,0002.
  - Tilt contro ampiezza: **r = −0,50, p = 0,1**, una "evidenza debole" di tilt quenching.
  - Con minimi quadrati pesati (incertezze ∝ Φ^−1/2, cioè pesi ∝ Φ) la correlazione è ancora più debole.
- **Conclusione.** Il quenching in latitudine domina su quello del tilt.

### 1.12 Qin, Jiang & Wang 2025, arXiv:2502.11698 ("Mutual validation of datasets for analyzing tilt angles")

- **Dati.**
  - Database magnetografico WJL (Wang, Jiang & Luo; mappe sinottiche MDI/HMI): 2552 regioni attive (1453 nel ciclo 23, 1099 nel ciclo 24).
  - DPD al passaggio meridiano: 3408 gruppi.
  - Validazione reciproca: 1148 coppie (624 nel ciclo 23, 524 nel ciclo 24).
- **Risultati** (Tab. 1, Sez. 3.3):
  - Fit lineare non binnato α = m|λ|.
  - Insiemi validati: WJL ciclo 23 m = 0,43 ± 0,04, **ciclo 24 m = 0,48 ± 0,04**. DPD: 0,42 ± 0,04 contro 0,46 ± 0,04.
  - Gli insiemi **originali** danno tendenze opposte. DPD: 0,38 → 0,46. WJL: 0,42 → 0,36.
  - Gli autori parlano di significatività con il criterio Δm ≥ σ_m, che è debole.
  - Concordano con l'Eq. 11 di Jiao: m = 0,42 (S_n = 181) e 0,48 (S_n = 115).
  - Tilt contro Bmax: dopo la validazione nessuna dipendenza tra circa 1 e 3 kG. Il calo sopra circa 2 kG riportato da Jha et al. non si ritrova.
  - Tilt contro flusso: andamento non monotono e incerto (Fig. 4). Sale, cala sopra circa 10²² Mx, poi risale. Il contributo viene soprattutto dal ciclo 23.
- **Limiti.** Due soli cicli. Il criterio di significatività è di 1σ.

### 1.13 Zeng et al. 2024, ApJ 975, 210 (doi:10.3847/1538-4357/ad7dec; PDF IOP letto)

- **Dati.**
  - Magnetogrammi LOS MDI (fino al 2010) e HMI (2011–2023). **11 373 gruppi**, dicembre 2008–dicembre 2023: ciclo 24 e fase di salita del ciclo 25.
  - Gruppi entro ±45° CMD. Centroidi delle polarità con DBSCAN.
- **Metodo.** Fit binnato (bin di 5°, 0–35°) con intercetta, γ = m_Joy|L| + b0. Si usano sia medie sia mediane, e due criteri su Δs.
- **Risultati.**
  - Tab. 1–2. Ciclo 24: m_Joy (medie) 0,40 ± 0,045 e (mediane) 0,41–0,42 ± 0,034. γ/|L| = 0,48 ± 0,017 (medie). Il confronto è con MW magnetografico, cicli 21–23 (Wang 2015): γ/|L| = 0,37–0,42. Gli autori ne deducono un'anticorrelazione con l'intensità, ma il confronto mescola strumenti diversi.
  - **Tab. 3, emisferi nel ciclo 24.** m_Joy nord **0,47 ± 0,096 – 0,51 ± 0,062**. m_Joy sud **0,23 ± 0,089 – 0,24 ± 0,074**. Il tilt medio però è maggiore a sud: 8,1–9,0° contro 6,1–6,6°. Gli autori attribuiscono la pendenza bassa del sud ai tilt grandi (5–10°) nella fascia 0–5° sud, cioè a un effetto dell'intercetta.
  - Tutto il campione (2008–2023): N 0,47–0,57, S 0,27–0,41.
  - **Tab. 4, stessa finestra di 4 anni e 1 mese.** 25SYN contro 24SYN, m_Joy (medie, Δs > 0): **0,63 ± 0,016 contro 0,56 ± 0,098**. Mediane: **0,70 ± 0,070 contro 0,48 ± 0,084**. Con Δs > 2,5°: medie 0,55 ± 0,043 contro 0,57 ± 0,108; mediane 0,62 ± 0,080 contro 0,48 ± 0,084.
  - Salita e discesa del ciclo 24 (24ASC contro 24DES): m_Joy 0,53 ± 0,096 contro 0,48 ± 0,113 (medie), senza differenze rilevanti.
- **Limiti.** Fit binnati. Cicli 21–23 da un altro strumento. Ciclo 25 incompleto.

### 1.14 Will, Norton & Hoeksema 2024, arXiv:2310.20171 ("The dependence of Joy's law and mean tilt as a function of flux emergence phase")

Volume ApJ non verificato.

- **È lo studio più vicino al nostro.**
  - **SHARP (HMI, Br) e SMARP (MDI, Blos)**, 1996–2023.
  - Solo regioni β, ciascuna **campionata una volta**.
  - Tilt dai **centroidi pesati per il flusso**. Esclusi gli anti-Hale e le patch con più numeri NOAA.
- **Risultati** (Tab. 1–2, Fig. 2–7):
  - Ciclo 24, emisferi uniti, forzato per l'origine: γ = (0,44 ± 0,04)θ.
  - Tab. 2, fit con intercetta al 100% del flusso:

    | Ciclo | N | S | Combinato | N regioni |
    |---|---|---|---|---|
    | 23 | 0,32 ± 0,11 | 0,45 ± 0,10 | 0,39 ± 0,07 | 1356 |
    | 24 | 0,40 ± 0,14 | **0,26 ± 0,14** | **0,34 ± 0,10** | 879 |
    | 25 (parziale) | 0,39 ± 0,26 | 0,74 ± 0,17 | **0,60 ± 0,15** | 304 |
    | 23–25 | 0,34 ± 0,08 | 0,43 ± 0,07 | — | — |

  - Tilt medio: ciclo 23 5,11 ± 0,61°, ciclo 24 6,67 ± 0,66°. La differenza è dovuta soprattutto al sud (+2,55°).
  - Fase di emersione: il tilt medio va da 3,27 ± 0,75° (20% del flusso emerso) a 6,67 ± 0,66° (100%).
  - **Dimensione** (Sez. 3.3, Fig. 5). 384 regioni piccole, 710 medie, 502 grandi (soglie 2/3 e 4/3 della mediana del flusso, ≈9×10²¹ Mx). "No strong correlation", "no statistically significant trend".
- **Limiti.**
  - Fit con intercetta e grandi incertezze.
  - Il ciclo 25 ha solo il 20–30% dei punti degli altri cicli e non si può separare per emisfero e dimensione.

### 1.15 Nogueira, Erdélyi, Wang & Petrovay 2026, A&A (arXiv:2602.13677v2, "Solar active region scaling laws revisited")

- **Dati.** Database ARISE (MDI+HMI sinottiche, il database WJL senza ricorrenze), CR 1909–2290 (maggio 1996–ottobre 2024), cicli 23, 24 e metà del 25. 3005 regioni attive bipolari.
- **Risultati** (Sez. 3.3, Eq. 7, Fig. 7–8):
  - ⟨γ_J⟩ = m_J sin λ con **m_J = 28,62 ± 1,44°** (χ² = 0,54). Nessuna non-linearità.
  - **Nessuna differenza significativa tra emisferi o tra cicli.** Il fit passa per l'origine. Gli autori notano, citando Zeng 2024, che l'asimmetria emisferica emerge solo con un'intercetta.
  - **Pendenza di Joy contro flusso, tre bin (divisioni a 2 e 7 ×10²¹ Mx): 26,1 ± 3,0°, 28,4 ± 2,1° e 33,1 ± 2,2°.** La tendenza crescente è "strongly suggestive", ma l'ipotesi nulla "cannot be discarded with more than ~1σ confidence".
  - La legge m_J ∝ Φ^1/4 (Fan et al. 1994) è esclusa.
  - Dispersione: σ_J = 25,57 − 3,75 log(Φ/10²¹ Mx), significativa a 6σ; stampato +3,75 nelle Eq. 8 e A.5, ma la Fig. 8 mostra un calo.

---

## 2. Tilt contro flusso, dimensione e campo della regione (TQ2)

### 2.1 Kosovichev & Stenflo 2008, ApJ 688, L115–L118

Su 715 bipoli MDI il tilt medio è vicino a 0° all'inizio dell'emersione, circa +5,8° a metà
e +5,6° alla fine (Fig. 2). La dipendenza dalla latitudine emerge già a metà.
A fine emersione non trovano una correlazione significativa tra tilt e flusso totale (Fig. 3). [Articolo](https://doi.org/10.1086/595619)

### 2.2 Stenflo & Kosovichev 2012, ApJ 745, 129 (arXiv:1112.5226)

- **Dati.** 160 079 BMR (su 245 733 identificati, dopo il taglio r/r☉ < 0,8) da 73 838 magnetogrammi MDI (maggio 1996 – aprile 2011). **Ogni rivelazione è contata come una regione distinta** (nessun tracciamento).
- **Risultati** (Sez. 3, Eq. 1, Fig. 4):
  - γ = γ0 sin b con **γ0 = 32,1° ± 0,7°**.
  - In 6 bin logaritmici di flusso e di momento bipolare, il risultato è "consistent with the hypothesis that the tilt angle amplitude is independent of flux". Il punto del bin di flusso più alto devia di 2–2,5σ verso il **basso**: "cannot be taken as evidence for a significant slope".
  - Limite inferiore del flusso: circa 10²⁰ Mx.
  - Sez. 3: "no significant variation of the average tilt angles with phase of the solar cycle".
- **Limiti.** Conteggi ripetuti. Si ignorano le variazioni temporali.

### 2.3 Jha, Karak, Mandal & Banerjee 2020, ApJL 889, L19 (arXiv:1912.13223)

- **Dati.** LOS MDI (1996–2011) e HMI (2010–2018), cadenza 6 h. Il testo non dichiara un tracciamento (conteggi ripetuti probabili, non dichiarati; li dichiara Jha 2024). Bmax di HMI è moltiplicato per 1,4. Entro 0,9 R⊙, longitudine |ℓ| < 50°, lisciatura FWHM 3 px.
- **Risultati** (Sez. 3, Fig. 3–4, Eq. 1):
  - Bmax è bimodale, con picchi a circa 600 G (regioni senza macchie) e circa 2100 G (con macchie).
  - γ0 (forma γ0 sin λ, 10–30°): BMR_WS 28,14 ± 0,71° (MDI) e 30,77 ± 0,88° (HMI) (Fig. 3).
  - **γ0 cresce lentamente con Bmax e poi cala di circa 15° sopra circa 2 kG** (Fig. 4a).
  - Fit di quenching f ∝ 1/[1 + (Bmax/B0)^n]: n = 5,8 ± 0,8, B0 = 2,9 ± 0,1 kG, χ²_rid = 30,9.
  - **Contro il flusso** (Fig. 4b): "the variation with the BMR flux is monotonous for MDI data but not for HMI". Dalla Fig. 4b: MDI decrescente (≈38,5° → 26,7° fra 2,5×10²⁰ e 3×10²² Mx), HMI non monotono.
- **Limiti.** Conteggi ripetuti probabili, non dichiarati. Risultato sensibile al numero di dati. Dichiarati: intervallo di Bmax limitato a circa 3 kG, cicli deboli, fattore 1,4 forse non valido su tutto l'intervallo (la saturazione di Bmax è in Sreedevi et al. 2024, non qui).

### 2.4 Jha, Sreedevi, Karak & Banerjee 2024, IAU Symp. 365 (arXiv:2401.04255)

- **Dati.** Catalogo tracciato AutoTAB (MDI 1996–2011, HMI 2011–2022). Una misura per BMR, al massimo del flusso.
- **Risultato** (Fig. 2b): ⟨γ0⟩ per bin di Bmax di 500 G cresce e poi **cala sopra circa 2,5 kG**. È definito "very preliminary".

### 2.5 Sreedevi, Jha, Karak & Banerjee 2024, arXiv:2403.09229 ("Analysis of BMR tilt from AutoTAB catalog")

Rivista non verificata.

- **Dati.** 12 173 BMR tracciate, MDI+HMI, settembre 1996–dicembre 2023 (cicli 23, 24 e inizio 25). Parametri medi nell'intervallo in cui il flusso supera l'80% del suo massimo.
- **Risultati:**
  - Joy (Fig. 2b): γ0 = 29,56 ± 3,11° con intercetta; 28,98 ± 3,10° forzato; lineare 0,49 ± 0,06 °/°.
  - Alla prima rivelazione (Fig. 5): γ0 = 27,17 ± 4,00°.
  - **Fig. 6a, ⟨γ⟩/⟨sin λ⟩ per bin di flusso di 10²² Mx:** crescita lineare fino a 7×10²² Mx, γ0 = aΦ + b con **(a, b) = (3,19 ± 0,75, 16,63 ± 2,42)**, Φ in unità di 10²² Mx. Sopra 7×10²² Mx c'è un'indicazione di calo, ma con pochi punti.
  - **Fig. 7, tre bin di uguale numerosità:**
    - Bin I (1,7×10¹⁹–3,1×10²¹ Mx, mediana 6,6×10²⁰): γ0 = 33,57 ± 8,11°.
    - **Bin II (3,1×10²¹–2,4×10²², mediana 9,8×10²¹): 22,26 ± 3,02°.**
    - **Bin III (>2,4×10²², mediana 5,3×10²²): 35,37 ± 4,14°.**
    - Con bin di uguale larghezza logaritmica (10²⁰–10²¹–10²²–10²³), Bin II e III sono "comparable". Gli autori scrivono che "Joy's law fitting is sensitive to how we bin".
  - Contro Bmax (Fig. 6b): crescita, poi lieve calo oltre 1,75 kG.
- **Ordine di grandezza in unità nostre** (lettura nostra, non degli autori). Da Bin II a Bin III, circa 0,73 decadi, Δγ0 ≈ +13 ± 5°, cioè circa +18 ± 7° per decade. Il segno è lo stesso del nostro (+9,5 ± 3,3 per decade), ma la sensibilità al binning è dichiarata dagli autori.

### 2.6 Illarionov, Tlatov & Sokoloff 2015, Sol. Phys. 290, 351 (arXiv:1410.4933)

Volume da memoria, non riverificato.

- **Dati.** KPVT 1975–2003, MDI 1996–2011 e HMI 2010–2013, usati direttamente (stesso campione di Tlatov 2013); le analisi tilt–area/flusso sono su MDI. Bipoli isolati.
- **Risultati** (Sez. 3.3, Fig. 6 e 9; conclusioni):
  - Sotto circa 300 MSH (circa 2×10²¹ Mx) prevale il tilt negativo, con segno opposto alla legge di Joy (regioni effimere).
  - **"For the large bipoles (S > 300 MSH), the tilt becomes larger for larger bipoles"**, sia in funzione del flusso sia del momento bipolare. Il risultato è qualitativo e senza coefficienti.

### 2.7 McClintock & Norton 2016, arXiv:1602.04154 (HMI-Debrecen, 235 regioni)

ApJ 818, 7 secondo la memoria, **[NON VERIFICATO]**.

- **Dati.** 235 regioni bipolari HMIDD, cadenza oraria, ±96 h dal massimo dell'area umbrale.
- **Risultati** (abstract): tilt mediani al picco 7,6° (piccole, ≈30 MSH), 5,9° (medie, ≈50 MSH) e 9,3° (grandi, ≈110 MSH). L'andamento è non monotono. Le grandi regioni aumentano il tilt in modo regolare entro ±48 h. Sotto 9 MSH la legge di Joy non vale.

### 2.8 Schunker et al. 2020, A&A 640, A116 (arXiv:2006.05565)

- **Dati.** 153 regioni attive emergenti (SDO/HEAR, HMI LOS), fino a 4 giorni dopo l'emersione.
- **Risultati:**
  - All'emersione il tilt è 1,8 ± 2,2°. Joy compare dopo circa 2 giorni.
  - "No significant dependence of the tilt angle on flux" (Sez. 3). Mediana del flusso massimo: 4,6×10²¹ Mx.
  - Dopo circa 1 giorno le regioni ad alto flusso hanno una dispersione minore.

### 2.9 Li & Ulrich 2012, ApJ 758, 115 (arXiv:1209.1642)

- **Dati.** 30 623 misure giornaliere di 8 705 gruppi: magnetogrammi MW 1974–2012 (medie giornaliere dal 1985, magnetogrammi singoli prima) e MDI 1996–2010.
- **Risultati** (Eq. 5–6, Sez. 4.4, Sommario):
  - γ̄ = (0,5 ± 0,2)B − (0,9 ± 0,3)°, sulle mediane.
  - La deriva temporale −0,9°/anno nel ciclo riflette la migrazione verso l'equatore (−1,7°/anno).
  - **"Within latitudinal zones, the tilt angles were independent of the cycle phases"** (Fig. 13).
  - Tilt maggiori a sud di circa 6°, 10° e 13° nelle tre fasce di latitudine.

### 2.10 Baranyi 2015, MNRAS 447, 1857 (arXiv:1412.1355)

- **Dati.** DPD (dal 1974), SDD (SOHO/MDI–Debrecen, 1996–2010), MW e KK.
- **Risultati** (Sez. 9, Tab. 3–4):
  - Il filtro S > 3° rende coerenti le pendenze dei vari archivi. Pulkovo: 0,38 ± 0,03.
  - Joy per ciclo ed emisfero, DPD (Tab. 4):

    | Ciclo | N | S |
    |---|---|---|
    | 21 | 0,43 ± 0,07 | −0,21 ± 0,07 |
    | 22 | 0,46 ± 0,06 | −0,43 ± 0,05 |
    | 23 | 0,41 ± 0,07 | −0,41 ± 0,06 |

    Il segno negativo a sud deriva dalla latitudine con segno. La pendenza è "about the same in each cycle and in both hemispheres except for the southern hemisphere in Cycle 21".
  - C'è un plateau a circa 15° di latitudine.

### 2.11 Tlatov, Illarionov, Sokoloff & Pipin 2013, MNRAS 432, 2975 (arXiv:1302.2715)

KPVT, MDI 1996–2011 (circa 6,8×10⁴ bipoli) e HMI 2010–2012. Per i grandi bipoli il tilt medio ha "modest variations during the course of the solar cycle". I piccoli bipoli (regioni effimere) hanno tilt di segno opposto. Non contiene un test quantitativo di quenching.

### 2.12 Karak & Miesch 2017, ApJ 847, 69 (arXiv:1706.08933) — modello

- **Tipo di lavoro.** Dinamo BL 3D (STABLE).
- **Quenching del tilt** (Eq. 10): δ = (δ0 cos θ + δ_f)/[1 + (B̂/B_sat)²], con δ0 = 35° e B_sat = 10⁵ G. B̂ è il campo toroidale progenitore **locale e istantaneo** alla base della zona convettiva.
- **Risultato** (abstract, Sez. 4, Fig. 10): "a suppression of the tilt by only 1–2° is sufficient to limit the dynamo growth … observational signatures of tilt quenching in the Sun may be subtle."
- **Rilevanza.** Qui il quenching agisce **entro il ciclo** e dipende dal campo toroidale locale. Concettualmente è quello che il nostro test (a) cerca di vedere, se si usa l'attività emisferica come proxy del campo toroidale.

### 2.13 Altri lavori recenti consultati

- **Dey, Sreedevi & Karak 2025**, arXiv:2509.17146 (letto l'abstract e la Sez. 2). Usano l'area, la latitudine e il tilt medio dei cicli 15–22 contro il proxy del campo polare A(t). Concludono che la riduzione del tilt nel ciclo 19 è la causa principale del debole ciclo 20, e che il tilt pesa più della latitudine. È un test tra cicli, costruito su un solo punto anomalo (19–20), come ammettono gli autori.
- **Javaraiah 2023**, Sol. Phys. 298, 106 (arXiv:2309.03650, letto integralmente il 10/12). MW e KK, cicli 15–21 (7 cicli). Solo la pendenza del sud di MW è anticorrelata con l'ampiezza del ciclo; sul disco intero l'anticorrelazione è debole e non significativa. L'asimmetria N–S della pendenza è correlata con l'ampiezza solo con i tilt pesati per area. Kodaikanal non conferma.
- **Sreedevi et al. 2025**, arXiv:2509.17157 (lette le Sez. 3–4). Le BMR "scartate" (senza crescita di flusso) non seguono la legge di Joy e ne attenuano la pendenza. Si raccomanda di escluderle. Non tratta il quenching.
- **Wang, Jiang & Luo 2023/2024**, arXiv:2308.06914 e 2405.06224. Costruiscono il database (2849 regioni nel paper I; parametri dipolari nel paper II). **Non contengono un'analisi di quenching del tilt** (verificato per parole chiave nel testo). L'uso per il quenching è in Qin et al. 2025 e Nogueira et al. 2026.

### Lavori richiesti e non letti

**[NON VERIFICATI]**: Ivanov 2012; il corrigendum Dasi-Espuig 2013 (letto solo tramite il riassunto di Jiao 2021); Tian et al. 2003 e Li 2018 (citati da Qin 2025 come "tilt crescente e poi calante con il flusso" e "debolmente anticorrelato con il flusso"); Nagovitsyn et al.; Mahajan et al.; Tlatov et al. (altri anni); Işık et al. 2018b (modelli stellari, A&A 620, A177).

---

## 3. Confronto con i nostri risultati

Richiamo dei nostri risultati, preliminari e da un'analisi bayesiana/ML preregistrata e congelata:

- SHARP/HMI 2010–2026, tilt magnetici da centroidi pesati per il flusso.
- Pendenza di Joy ≈ 23° per unità di sin λ (≈ 0,40 °/°).
- **(a)** Dipendenza della pendenza di Joy dall'attività emisferica **entro il ciclo**: β = −2,44° per unità di attività normalizzata, intervallo al 95% [−5,88; +1,06]. Non rilevata.
- **(b)** A parità di attività, la pendenza cresce con il flusso della regione: +9,5 ± 3,3° per decade di flusso.
- **(c)** Ciclo 25 più ripido del ciclo 24 e Sud più piatto del Nord, entrambi non significativi.

### Livello della pendenza di Joy

Il nostro valore (≈0,40 °/°, ≈23°/sin λ) cade nell'intervallo dei valori magnetografici del ciclo 24:

- Will et al.: 0,34 ± 0,10 (con intercetta) e 0,44 ± 0,04 (forzato).
- Zeng et al.: 0,40–0,42.
- Qin et al.: 0,43–0,48.

Le forme sinusoidali danno di solito valori più alti: Sreedevi 29,6°, Nogueira 28,6°, Stenflo & Kosovichev 32,1°. La differenza dipende da campione, pesi, intercetta, stadio evolutivo e conteggi ripetuti, e non va interpretata come fisica senza un confronto controllato.

### (a) Nessuna dipendenza rilevata dall'attività emisferica entro il ciclo

**Nessun lavoro letto verifica esattamente questa ipotesi.** Quasi tutta la letteratura su TQ1 confronta un valore per ciclo (o per ciclo ed emisfero) con l'ampiezza del ciclo. Il nostro test è regione per regione, con l'attività emisferica variabile nel tempo come covariata.

**Lavori compatibili** con un effetto entro il ciclo assente o piccolo (indiretti, nessuno con un test equivalente):

- Li & Ulrich 2012: a latitudine fissata il tilt non dipende dalla fase del ciclo (MW+MDI, 1974–2012).
- Stenflo & Kosovichev 2012: nessuna variazione significativa con la fase.
- Tlatov et al. 2013: "modest variations" durante il ciclo.
- Zeng et al. 2024, Tab. 4: salita e discesa del ciclo 24 hanno pendenze compatibili (0,53 ± 0,10 contro 0,48 ± 0,11). È un confronto grossolano: fase e attività non coincidono.

**Lavori che riportano TQ1 tra cicli.** Non contraddicono il nostro risultato, ma riguardano un'altra scala:

- Dasi-Espuig 2010/2013, con r per MW ridotto a −0,79 (p = 0,1) dopo il corrigendum.
- McClintock & Norton 2013: sud e Sole intero (p = 5 %), non il nord; solo con tilt pesato per area e normalizzato per latitudine.
- Jiao et al. 2021: r = −0,85, p = 0,01, cicli 15–24.
- Jiang 2020: r = −0,7, p = 0,06.
- Qin et al. 2025: ciclo 24 > ciclo 23, al livello di 1σ.
- Zeng et al. 2024: confronto qualitativo tra strumenti diversi.

**Lavori che non trovano TQ1 tra cicli, o lo trovano debole:**

- Ivanov 2012, MW senza il ciclo 19: r = −0,23 [non verificato].
- Wang et al. 2015: "unclear".
- Tlatova et al. 2018: il ciclo 24 ha A = 0,41, tra i più bassi.
- Işık et al. 2018: r = −0,57, p = 0,23.
- Yeates et al. 2024: r = −0,50, p = 0,1.

**Confronto quantitativo, indicativo.**

- La relazione di Jiao (Eq. 11) corrisponde a circa −6° per unità di sin λ ogni 100 di SSN, tra cicli.
- Se un effetto di questa entità valesse anche entro il ciclo, la variazione attesa su un'escursione di attività emisferica dell'ordine di 50–100 SSN emisferici sarebbe dell'ordine di −3/−6° per unità di sin λ.
- Nel modello di Karak & Miesch 2017 (Run B9, regime diffusivo) una riduzione del tilt di 1–2°, raggiunta fra circa 20° e 30° di latitudine (Fig. 10), basta a limitare la crescita. In termini relativi è circa il 12–13% del tilt di Joy, cioè circa 3° di riduzione di γ0 con γ0 ≈ 24° (conversione nostra).
- **Il nostro intervallo [−5,88; +1,06] non esclude effetti di questo ordine**, ma esclude effetti molto più grandi. La conversione dipende dalla nostra normalizzazione dell'attività, che va applicata esplicitamente prima di qualunque confronto numerico. Quindi la formulazione prudente è "non rilevato" e non "assente".

**Cosa c'è di nuovo, con prudenza.** Tra i lavori letti, il nostro sembra l'unico che:

- stima la dipendenza della pendenza di Joy dall'**attività emisferica istantanea entro il ciclo**, regione per regione;
- usa tilt magnetici SHARP fino al 2026;
- usa un modello preregistrato con intervalli di credibilità.

Il risultato non conferma né smentisce TQ1 tra cicli. Con 1,5 cicli, TQ1 non è verificabile in modo indipendente.

### (b) Pendenza di Joy crescente con il flusso, a parità di attività

**Lavori in accordo sul segno:**

- **Sreedevi et al. 2024** (AutoTAB, MDI+HMI 1996–2023, regioni tracciate e contate una volta). La crescita di γ0 = ⟨γ⟩/⟨sin λ⟩ con il flusso fino a 7×10²² Mx è (3,19 ± 0,75)° per 10²² Mx. Nei bin di uguale numerosità, 22,3 ± 3,0° (Bin II) contro 35,4 ± 4,1° (Bin III), cioè circa +18 ± 7° per decade secondo la nostra conversione. Gli autori stessi scrivono che il risultato dipende dal binning.
- **Nogueira et al. 2026** (ARISE, MDI+HMI 1996–2024). Pendenza per tre bin di flusso: 26,1 ± 3,0, 28,4 ± 2,1 e 33,1 ± 2,2°. La tendenza è crescente, ma secondo gli autori la significatività è di circa 1σ. È il confronto più omogeneo con le nostre unità. La crescita, circa +7° tra il bin sotto 2×10²¹ e quello sopra 7×10²¹ Mx, è dello stesso ordine del nostro +9,5 per decade.
- **Illarionov et al. 2015** (MDI). Per i bipoli grandi il tilt mediano su tutte le latitudini (non la pendenza di Joy) cresce con il flusso. Il risultato è qualitativo.
- Tian et al. 2003 [non verificato]: crescita e poi calo con il flusso.

**Lavori che non trovano dipendenza:**

- Stenflo & Kosovichev 2012 (MDI, conteggi ripetuti; c'è un accenno a un bin alto più basso, a 2–2,5σ).
- Kosovichev & Stenflo 2008 (nessuna correlazione significativa con il flusso totale a fine emersione, Fig. 3).
- Schunker et al. 2020 (fase di emersione, 153 regioni).
- **Will et al. 2024** (SHARP/SMARP β, una misura per regione, tre classi di flusso): "no statistically significant trend". È il campione più simile al nostro, ma più piccolo e senza covariata di attività.
- Qin et al. 2025: andamento non monotono e incerto, nessuna dipendenza da Bmax dopo la validazione.

**Lavori in disaccordo apparente ("local quenching"):**

- Jha et al. 2020: calo di circa 15° di γ0 sopra Bmax ≈ 2 kG (conteggi ripetuti probabili, non dichiarati).
- Jha et al. 2024: calo sopra 2,5 kG.
- Sreedevi et al. 2024: lieve calo oltre 1,75 kG e sopra 7×10²² Mx, con pochi punti.
- Wang & Sheeley 1989 e Li 2018 [non verificati]: debole anticorrelazione con il flusso.

Va notato che il quenching di Jha et al. è definito su **Bmax**, non sul flusso. Qin et al. 2025 non lo ritrovano dopo la validazione reciproca. Una formulazione neutra: il nostro risultato **non sostiene una diminuzione della pendenza di Joy con il flusso** nell'intervallo di flussi campionato. Non è un test diretto del quenching in Bmax sopra circa 2 kG, a meno che non lo si faccia esplicitamente. Inoltre i pochi punti ad altissimo flusso, dove alcuni autori vedono un calo, sono poco vincolati in tutti gli studi.

**Cosa c'è di nuovo.** Tra i lavori letti, nessuno stima l'effetto del flusso **a parità di attività emisferica** (effetto parziale, con le due covariate nello stesso modello). Tutti binnano per flusso, oppure per Bmax o per area, marginalizzando sull'attività. Anche la precisione del nostro coefficiente (circa 2,9σ) è maggiore di quella riportata da Nogueira (circa 1σ) e da Will (non significativo). Serve però prudenza: diversa definizione del flusso, una misura per regione, selezione delle SHARP, possibili dipendenze di B ed effetti di saturazione sui centroidi delle regioni grandi. La direzione del risultato è più in linea con l'aspettativa del modello a tubo di flusso sottile (Fan et al. 1994: tilt ∝ Φ^1/4 a B0 fissato) che con un "local quenching" crescente con il flusso. Nogueira et al. escludono però la legge Φ^1/4, e la scala fisica dell'effetto non è stabilita.

### (c) Ciclo 25 più ripido del 24; Sud più piatto del Nord (non significativi)

**Ciclo 25 contro ciclo 24:**

- **Accordo descrittivo con Will et al. 2024**: 0,60 ± 0,15 (ciclo 25 parziale, N = 304) contro 0,34 ± 0,10 (ciclo 24).
- **Accordo parziale con Zeng et al. 2024**, nella stessa finestra di 4 anni: mediane 0,70 ± 0,07 contro 0,48 ± 0,08, e 0,62 contro 0,48. Le medie con Δs > 2,5° danno invece 0,55 contro 0,57, quindi non c'è coerenza tra i metodi.
- Nogueira et al. 2026: nessuna differenza significativa tra cicli (dati fino a ottobre 2024).
- Zeng et al. notano che il ciclo 25 ha già superato il massimo del 24. Una pendenza più ripida in un ciclo **più forte** va nella direzione **opposta** a quella attesa da TQ1 tra cicli, se si estrapola la relazione di Jiao. Questo non si può affermare come contraddizione: in tutti gli studi la differenza non è significativa, e il ciclo 25 è incompleto e campionato in fasi diverse.

**Sud contro Nord:**

- **Accordo descrittivo per il ciclo 24**:
  - Zeng et al. 2024: S 0,23–0,24 contro N 0,47–0,51, con fit binnati con intercetta e tilt medio maggiore a sud.
  - Will et al. 2024: S 0,26 ± 0,14 contro N 0,40 ± 0,14.
- **In disaccordo, o diverso, per altri cicli o per i dati combinati**:
  - Will: ciclo 23 S 0,45 contro N 0,32; ciclo 25 S 0,74 contro N 0,39; cicli 23–25 S 0,43 contro N 0,34.
  - Li & Ulrich 2012: tilt maggiori a sud, ma si tratta di tilt e non di pendenze.
  - Baranyi 2015: pendenze uguali nei cicli 22–23.
  - Nogueira 2026: nessuna asimmetria con fit forzato per l'origine.
- Storicamente, McClintock & Norton 2013 (MW in luce bianca) danno una pendenza Sud (0,13) minore di quella Nord (0,26). Baranyi (ciclo 21) dà S 0,21 contro N 0,43.
- **Avvertenza metodologica** (Zeng; Nogueira, Sez. 3.3): l'asimmetria della pendenza dipende molto dal fatto che il fit abbia un'intercetta e dalle regioni a bassa latitudine. Il nostro confronto N–S va quindi riportato insieme alla forma del modello (intercetta sì/no).

**Cosa c'è di nuovo.** La copertura del ciclo 25 fino al 2026 con SHARP è più lunga di quella di Will et al. (2024), Zeng (2023), Sreedevi et al. (2024) e Nogueira (ottobre 2024). Per il resto, il risultato (c) è descrittivo e in linea con la variabilità già riportata. Non va presentato come una scoperta.

### Sintesi prudente

- I nostri risultati vanno letti come vincoli **entro il ciclo** e **a parità di attività**. Sono complementari, non alternativi, alla letteratura tra cicli (TQ1).
- (a) è compatibile con effetti piccoli, dell'ordine richiesto dai modelli, ma non li rileva.
- (b) ha lo stesso segno di due studi recenti su MDI/HMI (Sreedevi 2024; Nogueira 2026), che però riportano una significatività bassa o una dipendenza dal binning. È in disaccordo con il quenching definito su Bmax (Jha 2020), che però è una grandezza diversa ed è contestato da Qin 2025.
- (c) è descrittivamente simile a Will 2024 e Zeng 2024, con le stesse cautele.

---

## Fonti (URL effettivamente aperti o scaricati)

PDF arXiv scaricati e letti in testo completo (estrazione con pdftotext):

- https://arxiv.org/pdf/2106.11615 — Jiao, Jiang & Wang 2021
- https://arxiv.org/pdf/1005.1774 — Dasi-Espuig et al. 2010 (anche https://ar5iv.labs.arxiv.org/html/1005.1774 via WebFetch)
- https://arxiv.org/pdf/1006.3061 — Cameron et al. 2010
- https://arxiv.org/pdf/2007.07069 — Jiang 2020
- https://arxiv.org/pdf/1305.3205 — McClintock & Norton 2013
- https://arxiv.org/pdf/1804.10479 — Işık, Işık & Kabasakal 2018
- https://arxiv.org/pdf/1412.2329 — Wang, Colaninno, Baranyi & Li 2015
- https://arxiv.org/pdf/1807.07913 — Tlatova et al. 2018
- https://arxiv.org/pdf/2412.02312 — Yeates et al. 2024
- https://arxiv.org/pdf/2502.11698 — Qin, Jiang & Wang 2025
- https://arxiv.org/pdf/2310.20171 — Will, Norton & Hoeksema 2024
- https://arxiv.org/pdf/2602.13677 — Nogueira et al. 2026
- https://arxiv.org/pdf/1112.5226 — Stenflo & Kosovichev 2012
- https://arxiv.org/pdf/1912.13223 — Jha et al. 2020
- https://arxiv.org/pdf/2401.04255 — Jha, Sreedevi, Karak & Banerjee 2024 (IAU Symp. 365)
- https://arxiv.org/pdf/2403.09229 — Sreedevi et al. 2024
- https://arxiv.org/pdf/1410.4933 — Illarionov, Tlatov & Sokoloff 2015
- https://arxiv.org/pdf/1602.04154 — McClintock & Norton 2016
- https://arxiv.org/pdf/2006.05565 — Schunker et al. 2020
- https://arxiv.org/pdf/1209.1642 — Li & Ulrich 2012
- https://arxiv.org/pdf/1412.1355 — Baranyi 2015
- https://arxiv.org/pdf/1302.2715 — Tlatov et al. 2013
- https://arxiv.org/pdf/1706.08933 — Karak & Miesch 2017
- https://arxiv.org/pdf/2509.17146 — Dey, Sreedevi & Karak 2025 (parziale)
- https://arxiv.org/pdf/2509.17157 — Sreedevi et al. 2025 (parziale)
- https://arxiv.org/pdf/2309.03650 — Javaraiah 2023 (letto integralmente il 10/12)
- https://arxiv.org/pdf/2308.06914 e https://arxiv.org/pdf/2405.06224 — Wang, Jiang & Luo 2023/2024 (ricerca per parole chiave)
- https://arxiv.org/pdf/1412.5094 — McClintock, Norton & Li 2014 (solo abstract)
- https://arxiv.org/pdf/2509.19217, https://arxiv.org/pdf/2511.03611, https://arxiv.org/pdf/2502.17990 — scaricati e scorsi; non usati nell'analisi
- https://arxiv.org/pdf/2410.21715 — Gao & Xu 2024 (letto integralmente)
- Altri PDF arXiv scaricati e non usati: https://arxiv.org/pdf/1406.5564, https://arxiv.org/pdf/2001.01932, https://arxiv.org/pdf/1810.05200

PDF dell'editore:

- https://iopscience.iop.org/article/10.3847/1538-4357/ad7dec/pdf — Zeng et al. 2024, ApJ 975, 210 (DOI da api.crossref.org)

Tentativi non riusciti (HTTP 403 o pagina JavaScript):

- https://www.aanda.org/articles/aa/full_html/2010/10/aa14301-10/aa14301-10.html
- https://www.aanda.org/articles/aa/full_html/2013/08/aa14301e-10/aa14301e-10.html (corrigendum 2013)
- https://doaj.org/article/bda3bac429ae4a8f979159adf723143c
