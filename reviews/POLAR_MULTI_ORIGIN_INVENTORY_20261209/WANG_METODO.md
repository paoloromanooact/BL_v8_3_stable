# Come Wang, Jiang & Luo prevedono il campo polare, e che cosa ne segue per il nostro protocollo (Claude, 9/12)

Fonte: arXiv 2512.17359v1 (19 dicembre 2025), `literature/pdf/2512.17359v1.pdf`. Il testo a due colonne si estrae male: le
frasi riportate qui sono quelle lette con certezza (abstract e paragrafi leggibili); il resto va controllato sul PDF.

## Che cosa fanno (letto)

- **Nessuna emersione futura nella previsione:** «surface flux-transport models can reliably provide one-year predictions
  without requiring information about future AR emergence», perché il campo polare dei prossimi mesi è governato dal
  trasporto verso i poli del flusso **già emerso**, su scale di qualche anno.
- **Condizione iniziale:** «the most recent HMI synoptic magnetogram»; previsione da ottobre 2025 a ottobre 2026 (circa 13
  rotazioni).
- **Validazione:** simulazioni del campo superficiale 2020–2025 e **hindcast dei campi polari 2023–2024**, con un profilo
  del flusso meridiano «newly constrained».
- **Trasporto:** due profili di flusso meridiano, con la diffusività scelta per dare lo stesso dipolo assiale globale:
  η = 450 km²/s (flusso 1) e 300 km²/s (flusso 2). Il nostro riferimento è η = 466,8 km²/s (Yeates 2020).
- **Errore:** incertezza totale circa 0,185 G per la media 60–75° e circa 0,148 G per 60–90° (somma in quadratura di un
  termine HMI e di uno di modello; la sorgente è indicata come termine dominante nelle previsioni a più lungo termine).

## Da controllare sul PDF

- se la mappa iniziale è la sinottica riempita (Mr_polfil) o la non riempita, e come trattano i poli non osservati
  (rilevante per la fuga di dati futuri, §6 di RISULTATI);
- quante origini usano negli hindcast 2023–2024 e come misurano l'errore della previsione;
- il profilo esatto del flusso meridiano.

## Conseguenze per il protocollo a più origini (proposta)

1. **Principale: nessuna sorgente dopo l'origine.** È una previsione vera, confrontabile alla pari con Wang et al. e con
   la persistenza; orizzonte di 13 rotazioni, circa un anno come il loro, più quello di 7.
2. **Secondario, diagnostico: sorgenti osservate iniettate fra origine e bersaglio.** Separa l'errore del trasporto da
   quello dovuto all'emersione non prevista; non è una previsione.
3. **Trasporto:** il nostro riferimento (η 466,8) è vicino al loro flusso 1 (η 450); la griglia 2 × 2 resta come
   sensibilità, nessun parametro regolato sul campo polare.
4. **Scala dell'errore:** 0,185 G (60–75°) è un riferimento esterno per leggere il nostro MAE, non una soglia.
