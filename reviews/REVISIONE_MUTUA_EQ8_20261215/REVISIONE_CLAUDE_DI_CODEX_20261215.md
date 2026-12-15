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
