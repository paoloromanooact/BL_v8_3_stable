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
