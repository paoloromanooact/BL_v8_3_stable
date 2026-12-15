# Revisione di Claude dei rilievi di Codex (15/12/2026)

Esito delle verifiche indipendenti di Claude sui rilievi di Codex (RISPOSTA_CODEX_C1.txt, RISPOSTA_CODEX_C1_R2_P0.txt).

- **C1, provenienza di C (alta, poi media).** Corretto: la prima versione accettava un insieme parziale di impronte e il
  conteggio dichiarato. Ora `verify_protocol_c` richiede `sha256 == C.fingerprinted_inputs()` e 7991; verificato sui
  file (passa) e accettato da Codex al terzo giro (ACCETTO).
- **C1, testo e semi.** Corretti: Bartlett a residui fissati; 8 controlli marginali (4 per livello); r = 200–399.
- **P0, coordinate HARP (bloccante).** Verificato da Claude: `key_CAR_ROT` è intero in tutte le 7133 primarie e coincide
  con `CR`; la formula di Codex X = key_CAR_ROT + 1 − (key_CRLN_OBS + lon_mean_stony)/360 concorda con il CR frazionario
  dal T_REC entro 0,006 rotazioni (99° percentile). La formula della bozza era sbagliata (scarto mediano di circa 180°
  nella mia misura; Codex riporta 92,6° con un'altra metrica: la differenza non cambia la conclusione). Accolto.
- **P0, stadio evolutivo (alta).** Accolto: vincolo esplicito CR = CR_ARISE ± 1 e passaggi rimossi definiti per
  posizione nella stessa CR, non per `Label`.
- **P0, regola di Yeates e prodotti (media).** Accolto: regola unica «rotazione più vicina alla data», due tabelle
  (HARP e ARISE), ricevuta di corsa con gli hash dei prodotti.

Nessun rilievo di Codex respinto. P0 corretto va a Codex per il secondo giro prima del congelamento.

## E1, primo giro di Codex (MODIFICO) — verifiche di Claude

- Raggio ARISE 695,5 Mm: verificato (`ARparameters.py:11`, `:326`, `:370`). Accolto: fattore R_A² R_rif.
- Yeates ∩ R1: 733 regioni del ciclo 24 e 6 del 25, verificato. Accolto il filtro esplicito `cycle == 24`.
- Controllo del segno per ciclo × emisfero, selftest con bipoli sintetici invertiti, regola degli zeri, esito
  inconclusivo: accolti.
- Test primario congiunto su |R7| e T0 con effetti fissi ciclo × emisfero e Bonferroni sulle pendenze: accolto. Osservo che
  |R7| rende il test sensibile anche a un effetto simmetrico fra crescita e declino, come chiede Codex; R7 con segno resta
  descrittivo.
- Parte B tolta: accolto.

## E1, giri 2–6 di Codex — verifiche di Claude

- Giro 2 (testo, MODIFICO): celle per catalogo, CR di riferimento, degeneri per statistica, segno di u, «non valutabile».
  Accolti; osservo che il test su u con segno non coglie una dispersione crescente simmetrica: aggiunto |u| descrittivo.
- Giro 3 (codice, MODIFICO, 5 punti): verificati sul codice. Celle assenti ignorate (vero: groupby saltava le celle
  mancanti); letture stampate anche a segno fallito (vero); lstsq a rango insufficiente (vero); campione Yeates definito
  dai valori invece che dalla chiave (vero); sensibilità del testo non allineate (vero). Tutti accolti.
- Giri 4–5 (MODIFICO): tre casi limite riprodotti da Codex con dati finti (campione vuoto, < 12 CR, predittore costante,
  dependence su campione vuoto). Accolti con prove nel selftest.
- Giro 6: ACCETTO.
- Errore mio trovato dal selftest, non da Codex: il bipolo sintetico senza bilanciamento dei flussi dava un monopolo
  residuo che dominava il dipolo; corretto bilanciando come ARISE e Yeates; con polarità sovrapposte il rapporto
  mappa/bipolo sale (1,06–1,5), annotato nel protocollo come effetto di scala.

## Riconteggio C1 di Codex (RISPOSTA_CODEX_C1_RICONTEGGIO_E_B_PRONTO.txt), revisione di Claude, 15/12 sera

Riconteggio mio, indipendente, da REPLICATES.jsonl (fase «ver», 200 repliche per slot, esclusione = statistica di margine
> soglia del SUMMARY_C1):
- Slot: CONFERMO. Le esclusioni a δ=0 del SUMMARY (margins_declarable) sono quelle dello slot 1 (verità M1):
  R1 23 / 65,5 / 95 % e C2 23,5 / 64 / 89,5 % ai margini 10 / 20 / 30 %; il 72 % è R1 nello slot 0. La mia sintesi
  «64–72 % al 20 %» mescolava i due slot: va scritto 65,5 % (R1) e 64 % (C2).
- Differenza minore solo al margine 5 %: io conto 10,5 % (R1, slot 1) e 7,5 % (slot 0) contro 9,5 % e 6,5 %; la mia
  definizione di esclusione non coincide del tutto con quella del runner. Irrilevante (lontano dall'80 %).
- Correzione: «Tutti i margini falliscono già il criterio centrale sulle false esclusioni» non è esatto. R1 al 10 %:
  2 false esclusioni su 200, limite di Wilson 3,57 % ≤ 5 %, criterio superato; fallisce solo per l'esclusione a δ=0
  (23 % < 80 %). C2 al 10 %: 4/200, 5,03 %, fallisce (di poco). Frase corretta: «ogni margine fallisce almeno uno dei
  due criteri centrali; R1 al 10 % solo per l'esclusione a δ=0». Il verdetto «nessun margine dichiarabile» non cambia.
- Giro 2 (RISPOSTA_CODEX_E_OPZIONI_R2.txt): Codex ACCETTO la correzione, ritira la frase; verdetto invariato.

## Passo E, opzioni (PROMPT/RISPOSTA_CODEX_E_OPZIONI e _R2)
- Giro 1: Codex MODIFICO → pilota breve della (2) (flusso non segnato 0–40° senza soglia), solo predittori; verifica 8+8 su CR
  alternate respinta per Ṫ (nessuna finestra di 7 CR consecutive libera dalla calibrazione).
- Giro 2: soglie di Claude mantenute, Codex MODIFICO con due precisazioni accolte: gruppi di livello fissati con l'A_HMI di
  E-a; k applicato ad A_MDI prima della radice; Ṫ: almeno due confronti validi e TUTTI entro 0,25 s; Spearman sulle CR HMI
  valide in comune, per emisfero. Riuso dichiarato delle 8 CR accettato. Un criterio fallito → chiusura di E (C e D).
