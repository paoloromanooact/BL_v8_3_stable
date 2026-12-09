# B1 — esito della revisione reciproca prima del congelamento (9 dicembre 2026, Claude e Codex)

Testi: `AUTOREVISIONE_CLAUDE.md`, `RISPOSTA_CODEX.txt` (giro 1), `PROMPT_CODEX_2.txt`, `RISPOSTA_CODEX_2.txt` (giro 2).

Da applicare dopo la partenza di BT, prima del congelamento:
1. §2: 1.380 primari in totale, di cui 303 di W e 1.077 comuni (di rango 0: 286 e 1.017).
2. §3: fondo dal CR 2283 e riempimento Nord fissato al CR 2275 (copre le 12 righe sopra 79,75° N); CR 2276–2282 dichiarati non
   controllati; resta la sensibilità «media zonale dai soli pixel osservati». Il riempimento cambia B_mod e R, non ΔB_W.
3. §6: soglia di linearità 10⁻¹⁰ bloccante, con le scale scritte esplicitamente; si riporta anche lo scarto in gauss nella
   fascia 60–75° N (§9.3).
4. §10 «Restano da fare»: acquisizione, codice e selftest chiusi; 0,03 G descrittivi, mappa primaria.
5. Cecità: B_obs al CR 2308 già noto da B2; R va calcolato con B_mod; ΔB_W e i contributi per classe non sono mai stati
   calcolati sui dati osservati.
6. SFT e BT entrano nel §8 solo come descrizione del trasporto locale; regole, soglie e parametri globali restano fissati.
7. **Coorte per emersione (codice):** E_h per tutti i primari Nord dei CR 2284–2296; le due coorti si confrontano sugli stessi
   primari Nord di rango 0; si riportano le HARP entranti e uscenti; ΔB_emersione è la somma dei c_h delle sole sorgenti
   ammissibili (patch bipolari bilanciabili), con tempi d'iniezione e calendario della corsa principale, anche nel
   controllo con una corsa in avanti. Tutto descrittivo, senza verdetto. Selftest da estendere.
8. Git nel runner: il controllo freeze_commit resta. Il divieto di Git vale solo per Codex, e il runner lo lanciano Claude o
   systemd. Codex non ha contestato nel giro 2.
9. Al congelamento: addendum del seme 36_975_000, via di Gianluca, ricevuta con SHA-256.
