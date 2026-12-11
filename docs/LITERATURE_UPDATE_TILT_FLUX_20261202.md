# Aggiornamento bibliografico mirato: tilt e flusso, fase di emersione, attese teoriche (2 dicembre 2026, sera)

Ricerca su testo completo svolta da un agente di Claude (lettura dei PDF arXiv e delle pagine degli editori; numeri con
la loro posizione; [NON VERIFICATO] dove il testo completo non è stato letto). Claude non ha ricontrollato ogni numero:
prima di citarli in un testo vanno riverificati alla fonte. Integra `docs/LITERATURE_SYNTHESIS_20261202.md`.
Unità: γ0 = pendenza di Joy in gradi per unità di sin λ; m (gradi per grado) → γ0 ≈ 58·m a 16°.

## Nostri risultati di riferimento (2 dicembre)
R1: +8,3 ± 3,3 di γ0 per decade di flusso a parità di attività (bootstrap p = 0,012); R2: +7,9 ± 3,4 con le classi
rispetto al massimo di flusso osservato; quenching con l'attività dentro il ciclo non rilevato (−0,64° [−1,55; +0,28] a 16°).

## 1. Nuovi lavori 2024–2026 su tilt e flusso
- **Pan, Liu, Su, Jiang 2026** (arXiv:2607.08053): 2616 regioni MDI+HMI rilevate (156 unipolari escluse, ~2415 nei test),
  frazione conforme insieme a Hale e Joy 67,5 % (a Joy 69,8 %) senza dipendenza chiara dal flusso; misurano una frazione, non la pendenza, e non controllano l'attività. Non confrontabile.
- **Jha et al. 2024** (IAU S365): γ0 cresce lentamente con Bmax e cala sopra circa 2,5 kG ("very preliminary"); variabile
  diversa (campo massimo), parzialmente confrontabile.
- **Chen et al. 2025** (arXiv:2502.17990) e **Tlatov 2025** (arXiv:2509.19217): qualitativi o medie di ciclo. Non confrontabili.
- **Nogueira et al. 2026** (riletto): circa +7° su circa una decade di flusso (stima nostra dai bordi delle classi),
  vicino al nostro +8,3 ma a circa 1σ.

## 2. Fase di emersione
- **Will et al. 2024**, Tab. 1: il tilt medio passa da 3,27 ± 0,75° (20 % del flusso) a 6,67 ± 0,66° (100 %), ma la
  pendenza resta uguale (m 0,36 ± 0,11 contro 0,34 ± 0,10): l'effetto di fase è un **offset additivo di circa 3,5°**, non un
  cambio di pendenza. Al meridiano centrale contro al massimo di flusso: differenze 0,82° (N) e 3,83° (S), non significative.
- **Sreedevi et al. 2025** (arXiv:2511.03558, nuovo per noi): su 1876 regioni ricondotte all'emersione, nessuna crescita
  significativa di γ0 con la fase; cala solo la dispersione.
- **Sreedevi et al. 2025** (arXiv:2509.17157): il 27 % delle 3080 BMR retro-tracciate non sono vere emersioni (frammenti,
  decadimento, effimere), con flusso **più basso** a T0 e nella fase matura (ma più alto all'inizio, Fig. 3c) e γ0 =
  −30 ± 21° a T_e, −0,6 ± 19° a T_m (nessuna legge di Joy). **Avvertenza per noi: una contaminazione di regioni a
  basso flusso senza tilt di Joy produce da sola una dipendenza positiva della pendenza dal flusso.**
- **Schunker et al. 2020**: all'emersione tilt 1,8 ± 2,2°, legge di Joy dopo circa 2 giorni; nessuna dipendenza dal flusso
  separando alla mediana. **Kosovichev & Stenflo 2008**: tilt medio circa 0° all'inizio e +5,8° a metà
  emersione (Fig. 2), senza correlazione significativa con il flusso totale alla fine (Fig. 3). [Articolo](https://doi.org/10.1086/595619) **Švanda et al. 2025**: nessun andamento del tilt durante la crescita (36 regioni).
- **Schunker & K V 2025** (rassegna): "regions with a higher magnetic flux have a larger tilt… subtle and within the noise".

## 3. Attese teoriche
- **Tubo di flusso sottile** (Fan et al. 1994, formula verificata solo tramite citazioni [NON VERIFICATO]): γ ∝ Φ^{1/4} a B0
  fisso → circa +16,5 di γ0 per decade. Il nostro +8,3 ± 3,3 equivale a un esponente efficace 0,13 ± 0,05, **in tensione di
  circa 2,5σ con 1/4** (anche Nogueira giudica 1/4 incompatibile).
- **Weber, Fan & Miesch 2013** (tubi in convezione ASH): senza convezione, a 100 kG la pendenza cresce con il flusso
  (0,10, 0,16, 0,25 °/°, Tab. 1: circa +3,5 e +5,2 per decade secondo una nostra conversione); a 40 kG cala, e l'andamento
  non è monotono; con convezione nessuna dipendenza significativa. Il nostro valore è compreso fra i due casi, ma il lavoro
  non dà un esponente teorico confrontabile.
- **Roland-Batty et al. 2025**: un solo flusso, nessuna previsione sulla dipendenza dal flusso.

## 4. Quenching per singola regione dentro il ciclo
Nessun lavoro trovato che regredisca il tilt di ogni regione sull'attività emisferica del momento: il nostro test resta,
per quanto trovato, **nuovo**. Vicini ma non confrontabili: Pan 2026 (frazione conforme in calo nel ciclo, confusa con la
latitudine), Jha 2024 (campo della regione), Javaraiah 2023 (fra cicli e per emisfero, cicli 15–21, MWO e Kodaikanal). [Articolo](https://doi.org/10.1007/s11207-023-02201-x)

## Implicazioni per le nostre analisi
1. **Contaminazione a basso flusso** (Sreedevi 2025b): verificare se la dipendenza positiva regge alzando la soglia di
   flusso (oggi Φ ≥ 10²¹ Mx) o escludendo le HARP dopo il massimo di flusso osservato.
2. **Offset di fase additivo** (Will 2024): R2 ha aggiustato la fase come termini di pendenza (× sin λ); un effetto di fase
   additivo (intercetta per classe) non è ancora controllato. Il nostro modello non ha intercetta: un offset correlato col
   flusso potrebbe passare in β_ℓ.
3. **Discussione fisica:** il valore misurato sta fra il tubo di flusso sottile senza convezione e i modelli con convezione,
   ed è sotto l'esponente 1/4.

## Riferimenti aggiunti su indicazione dell'utente (2 dicembre, sera) — da leggere sul testo completo

- **Nogueira, G. A. L., et al. 2026**, «Solar active region scaling laws revisited», *Astronomy & Astrophysics*, 12 giugno
  2026 (arXiv:2602.13677; già letto per la parte sul tilt, §1.15 di `LITERATURE_FULLTEXT_QUENCHING_20261202.md`). Punto
  sottolineato dall'utente: la **latitudine è il fattore principale del tilt e il flusso ha un ruolo secondario**. Coerente
  con i nostri numeri: a 16° il tilt di Joy medio è circa 8°, mentre il flusso ×10 sposta il tilt di +2,2 ± 1,0° (R2).
  Motivo in più per il controllo predittivo A3.
- **Wang, R., et al. 2026**, «Prediction of the Solar Polar Fields in 2026: An Unusually Weak Level across the Last Five
  Solar Cycles», *The Astrophysical Journal*, 24 marzo 2026. Il campo polare è governato dal trasporto verso il polo del
  flusso delle regioni già emerse su qualche anno; metodo di previsione validato con simulazioni. **Pertinente per il
  bilancio polare (P) e per BT**: termine di confronto per la nostra stima del contributo delle regioni HMI al campo polare.
  [NON VERIFICATO sul testo completo]
- **Chatterjee, S. & Hazra, G. 2026**, «Probing the Large-scale Magnetic Field inside the Sun from Three Decades of
  Observed Surface Magnetograms», *The Astrophysical Journal Letters*, 20 gennaio 2026; trasporto superficiale e campo
  polare 1996–2025. **Pertinente per SFT, BT e bilancio polare**: va letto per capire che cosa aggiungiamo (errore
  osservativo misurato dalla ripetibilità, confronto con persistenza e sola rotazione, verifica su coppie riservate).
  [NON VERIFICATO sul testo completo]
