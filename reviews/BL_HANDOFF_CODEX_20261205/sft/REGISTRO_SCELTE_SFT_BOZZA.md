# SFT osservativo — registro delle scelte per la verifica

Bozza del 5 dicembre 2026, da approvare e congelare prima della verifica sulle 48 coppie. Raccoglie le scelte della sezione B dello schema del 30 novembre e l’aggiornamento operativo del 2 dicembre.

## Scelte già documentate

Scelte d'implementazione non scritte parola per parola nel protocollo, già confermate da Codex dove indicato.

1. **Campo p1_source:** il modello parte dai pixel P1 a t₀; si confronta con il campo osservato completo a t₁ (§3); il
   t₁ mascherato P1 si registra come misura del campo debole (Codex, 30 novembre).
2. **Scale del §5:** D_scale = 3Φ̄₀/(4πR²) e scala dei flussi calcolate sul campo iniziale in C (Codex, 30 novembre).
3. **Non valutabile / fallimento:** un osservabile fisicamente indefinito (per esempio il tilt con una sola polarità) è
   non valutabile; uno scarto misurabile oltre soglia è un fallimento (Codex, 30 novembre).
4. **Prova del bordo:**
   - trasporto del margine massimo (η = 466,8 km²/s, D_u = 0,041 km/s), stesso passo temporale nei due domini, riquadro
     allargato di m_λ e m_φ in celle intere;
   - fascia = celle entro un margine direzionale dal bordo del riquadro;
   - flusso fuori = flusso unsigned presente all'esterno del riquadro a t₁ (Codex, 30 novembre).
5. **Convergenza:**
   - griglia a 0,03° con gli stessi bordi di quella a 0,06° e passo temporale pari a metà di quello scelto dallo schema
     a 0,03°;
   - C raffinato 2 × 2;
   - norma L² della differenza con il campo a 0,03° aggregato in modo conservativo a 0,06°;
   - tutti e tre i tipi di campo, solo trasporto di riferimento (Codex, 30 novembre).
6. **Deposito:**
   - lineare in sin λ e in longitudine sui centri delle celle (`sft_local.deposit`);
   - a t₀ un pixel fuori dal supporto dà `deposition_out_of_range`, senza ritagli;
   - a t₁ i pixel fuori dal riquadro si escludono e si contano.
7. **Riquadro di simulazione:** estensione dei centri dei pixel a t₀ ± 2 margini (§3), sul ramo di longitudine del primario.
8. **Campo bilanciato:** se una polarità è vuota il caso è `balance_unavailable`; nessuna riscalatura silenziosa.
9. **Maschera avvezionata** (diagnostica dell'emersione, solo campo raw): preimmagine di 4 × 4 sottopunti per cella,
   RK4 a 100 passi, rotazione e flusso meridiano di riferimento senza diffusione, cella coperta con almeno 8 su 16.
10. **Esecuzione:** finestra 18–09 Europe/Rome. Ripresa con configurazione, ricevuta, campione e ingressi identici. Le coppie interrotte si rifanno. Numero di processi e limite effettivo di memoria da definire prima di armare la corsa (vedi sotto).
11. **Codice:** `scripts/sft_observed_pilot.py` resta invariato (è nella ricevuta); il calcolo per coppia è
    `pair_main` del runner. Il commit del runner usato sullo sviluppo è lo stesso della verifica, salvo correzioni di
    errori di codice registrate secondo A.5.1.

12. **Quantili del §8:** differenze appaiate con pesi N/n, quantile pesato «inverted CDF» (il più piccolo valore la cui
    frequenza cumulata pesata raggiunge q).
13. **Associazioni del §8:** Spearman non pesato, con il numero di coppie valide; ρ indefinito con meno di tre coppie o
    con una variabile costante.
14. **Covariata del meridiano (§7):** distanza del centro della patch, |circ(CRVAL1 − CRLN_OBS)| dal keys.json a t₁.

Nella verifica si applica la configurazione congelata con quattro trasporti e la prova del bordo. Il controllo di convergenza 0,06°–0,03° resta documentato nei prodotti dello sviluppo. Lo scarto geometrico osservato nello sviluppo va riportato con il rapporto tecnico.

## Punti da chiudere prima della ricevuta

- **Ripetibilità (§7).** Bozza di esito per la verifica: «errore osservativo non stimato». Le 82 coppie C forniscono un riferimento empirico a 1–2 ore con copertura del disco diversa da SFT (distanza mediana dal meridiano a t₀ di 48,0° per C e 0,17° nel bacino SFT). Registrare la decisione prima del congelamento. Fonte: sezione C.3 dello schema del 30 novembre.
- **Risorse.** Derivare il limite dal costo della sola corsa principale e della prova del bordo richieste in verifica. Il picco di 12,45 GiB nel deposito di sviluppo include anche il controllo di convergenza. Lo schema iniziale citava 9 GiB e il runner di verifica permette di specificare il limite. Fissare il limite e il numero di processi prima dell’avvio.
- **Rapporto con BT.** Decidere prima di aprire le 48 coppie se destinarle anche al confronto BT. L’uso congiunto richiede di chiudere prima le regole del ranking BT. Il censimento della riserva indipendente conta solo 1 e 5 candidati nelle due celle da 1–3 giorni, a fronte di 12 per cella nel disegno SFT.
- **Ricevuta e controllo.** Registrare il via dell’utente, la data con fuso, le impronte del registro, del metadato di sviluppo, del campione e del codice. Eseguire il controllo dei metadati con la modalità `--check` documentata nella consegna del 2 dicembre.
