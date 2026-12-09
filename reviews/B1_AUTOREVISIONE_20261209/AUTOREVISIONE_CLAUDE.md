# B1 — autorevisione della bozza prima del congelamento (Claude, 9 dicembre 2026)

Oggetto: `docs/PROTOCOL_B1_NORTH_POLAR_ATTRIBUTION_DRAFT.md` (ultimo commit 579e82c) e `scripts/b1_polar_attribution.py`.
Nessun esito osservato aperto; nessun file tracciato modificato (BT non ancora partito). Le correzioni di testo proposte qui si
applicano dopo la partenza di BT, prima del congelamento.

## Controlli fatti oggi
- Selftest 27/27 (`reviews/B1_SELFTEST_20261207.log`, 9/12 11:46).
- Mr non riempite CR 2275, 2283, 2284: già acquisite il 7/12; le SHA-256 ricalcolate oggi coincidono con
  `reviews/B1_CODEX_20261207/MANIFEST_ACQUISITO_20261207.csv` (916ef153… 2283, 35fde1ac… 2284, 8537d203… 2275).
- Copertura polare (solo pixel finiti, nessun B osservato letto): CR 2283 ha 12 righe Nord con buchi, tutte sopra 79,75° N
  (35.249 pixel); CR 2284 7 righe sopra 82,30° N; CR 2275 nessun buco al Nord, quindi copre tutte le righe da riempire del 2283.
- Seme del bootstrap 36_975_000: libero (nessun intervallo registrato fra 36_960_000 e 37_019_999); serve l'addendum al
  congelamento.
- Pilota LOS a sei epoche: fatto il 7/12 (`reviews/B1_LOS_PILOT_20261207/LETTURA.md`), descrittivo, non cambia B1.

## Punti trovati (testo da allineare; nessuno cambia il calcolo)
1. **§2, conteggio delle sorgenti comuni ambiguo.** Dice «1.380 primari … escluse le HARP di W», ma 1.380 è il totale
   (W 303 + comuni 1.077; di rango 0: 286 + 1.017), come nel §10. Proposta: «1.380 primari Nord/Sud in totale, di cui 303 di W
   e 1.077 sorgenti comuni».
2. **§3 non aggiornato.** «Si attende il CR 2284» e «proposta di regola di riempimento (da decidere con Codex)» sono superati
   dal §9.1 e dal §10 (la regola sceglie il CR 2283). Più importante: il testo dice «la più recente sinottica Mr ≤ t₀ in cui
   quelle latitudini sono osservate», il codice fissa `FILL_CR = 2275`. I CR 2276–2282 non sono stati controllati (non
   scaricati). Due possibilità: (a) fissare nel testo il CR 2275 come mappa di riempimento (B₀ massimo di settembre 2023, già
   indicato nel §3 come periodo favorevole; Nord interamente osservato), dichiarando che non è stata verificata la copertura
   dei CR 2276–2282; (b) scaricare le Mr dei CR 2276–2282 (~145 MB) e applicare la regola «più recente». Proposta: (a), più
   una sensibilità già prevista (solo pixel osservati) che non usa il riempimento; il riempimento tocca solo la calotta sopra
   ~80° N della mappa iniziale ed entra solo in B_mod e R, non nel contributo attribuito (linearità).
3. **§6, «(soglia da confermare)»** sulla linearità: superato dal §9.3 (10⁻¹⁰, obbligatoria, esito non valido se fallisce).
4. **«Restano da fare» (fine del §10) non aggiornato:** Mr scaricate con impronte (fatto il 7/12), codice e selftest (fatti),
   regola mappa → bipolo (chiusa dalla decisione (e) di Codex: 0,03 G descrittiva). Restano: esito di verifica SFT e BT
   (descrizione dell'errore di trasporto locale), revisione di Codex, via dell'utente, addendum del seme.
5. **Cecità da dichiarare.** B_obs al CR 2308 è già noto da B2 (stessa tabella): B1 non è cieco rispetto a B_obs e a R;
   lo è rispetto a ΔB_W e alle classi (mai calcolati su dati osservati). Va scritto nel testo congelato.
6. **BT e B1.** BT sarà letto oggi; B1 si congela domani. Va scritto che l'esito di BT entra solo come descrizione nel §8 e
   non cambia alcuna regola, soglia o parametro di B1 (trasporto globale fissato: REFERENCE, griglia 2×2, τ).

## Non cambiato
Coorte, date, classi, rappresentazione M/B, trasporti, tolleranze, convergenza bloccante, serie descrittiva: come nel testo.
