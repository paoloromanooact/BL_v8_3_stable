# Aggiornamento bibliografico mirato: tilt e flusso, fase di emersione, attese teoriche (2 dicembre 2026, sera)

Ricerca su testo completo svolta da un agente di Claude (lettura dei PDF arXiv e delle pagine degli editori; numeri con
la loro posizione; [NON VERIFICATO] dove il testo completo non è stato letto). Claude non ha ricontrollato ogni numero:
prima di citarli in un testo vanno riverificati alla fonte. Integra `docs/LITERATURE_SYNTHESIS_20261202.md`.
Unità: γ0 = pendenza di Joy in gradi per unità di sin λ; m (gradi per grado) → γ0 ≈ 58·m a 16°.

## Nostri risultati di riferimento (2 dicembre)
R1: +8,3 ± 3,3 di γ0 per decade di flusso a parità di attività (bootstrap p = 0,012); R2: +7,9 ± 3,4 con le classi
rispetto al massimo di flusso osservato; quenching con l'attività dentro il ciclo non rilevato (−0,64° [−1,55; +0,28] a 16°).

## 1. Nuovi lavori 2024–2026 su tilt e flusso
- **Pan, Liu, Su, Jiang 2026** (arXiv:2607.08053): 2616 regioni MDI+HMI, frazione di regioni conformi a Joy (67,5 %) senza
  dipendenza chiara dal flusso; misurano una frazione, non la pendenza, e non controllano l'attività. Non confrontabile.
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
- **Sreedevi et al. 2025** (arXiv:2509.17157): il 27 % delle regioni «in emersione» non lo è (frammenti, decadimento,
  effimere), con flusso **più basso** e γ0 vicino a zero o negativo. **Avvertenza per noi: una contaminazione di regioni a
  basso flusso senza tilt di Joy produce da sola una dipendenza positiva della pendenza dal flusso.**
- **Schunker et al. 2020**: all'emersione tilt 1,8 ± 2,2°, legge di Joy dopo circa 2 giorni; nessuna dipendenza dal flusso
  separando alla mediana. **Kosovichev & Stenflo 2008** [verifica parziale]: tilt circa 0 → 6° durante l'emersione, nessuna
  correlazione con il flusso a fine emersione. **Švanda et al. 2025**: nessun andamento del tilt durante la crescita (36 regioni).
- **Schunker & K V 2025** (rassegna): "regions with a higher magnetic flux have a larger tilt… subtle and within the noise".

## 3. Attese teoriche
- **Tubo di flusso sottile** (Fan et al. 1994, formula verificata solo tramite citazioni [NON VERIFICATO]): γ ∝ Φ^{1/4} a B0
  fisso → circa +16,5 di γ0 per decade. Il nostro +8,3 ± 3,3 equivale a un esponente efficace 0,13 ± 0,05, **in tensione di
  circa 2,5σ con 1/4** (anche Nogueira giudica 1/4 incompatibile).
- **Weber, Fan & Miesch 2013** (tubi in convezione ASH): senza convezione +3,5 e +5,2 per decade a 100 kG; con convezione
  nessuna dipendenza significativa. Il nostro valore sta fra i due regimi.
- **Roland-Batty et al. 2025**: un solo flusso, nessuna previsione sulla dipendenza dal flusso.

## 4. Quenching per singola regione dentro il ciclo
Nessun lavoro trovato che regredisca il tilt di ogni regione sull'attività emisferica del momento: il nostro test resta,
per quanto trovato, **nuovo**. Vicini ma non confrontabili: Pan 2026 (frazione conforme in calo nel ciclo, confusa con la
latitudine), Jha 2024 (campo della regione), Javaraiah 2025 (fra cicli, solo riassunto).

## Implicazioni per le nostre analisi
1. **Contaminazione a basso flusso** (Sreedevi 2025b): verificare se la dipendenza positiva regge alzando la soglia di
   flusso (oggi Φ ≥ 10²¹ Mx) o escludendo le HARP dopo il massimo di flusso osservato.
2. **Offset di fase additivo** (Will 2024): R2 ha aggiustato la fase come termini di pendenza (× sin λ); un effetto di fase
   additivo (intercetta per classe) non è ancora controllato. Il nostro modello non ha intercetta: un offset correlato col
   flusso potrebbe passare in β_ℓ.
3. **Discussione fisica:** il valore misurato sta fra il tubo di flusso sottile senza convezione e i modelli con convezione,
   ed è sotto l'esponente 1/4.
