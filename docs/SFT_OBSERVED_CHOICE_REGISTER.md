# SFT, evoluzione osservata — registro delle scelte (da congelare prima della verifica sulle 48 coppie)

Stato: **bozza finale**, 7 dicembre 2026, Claude da solo (Codex senza token). Si congela con la ricevuta prevista da
`docs/SFT_OBSERVED_VERIFY_HANDOFF_20261202.md` (`authorized`, `approval`, `frozen_at`, `register_sha256`,
`sample_meta_sha256`, `development_meta_sha256`, `code_sha256`) dopo il via di Gianluca. Le voci 1–14 sono quelle della
bozza del 30 novembre, già confermate da Codex; le voci 15–17 vengono dal rapporto tecnico sullo sviluppo
(`reviews/SFT_DEV_TECHNICAL_REPORT_20261207/RAPPORTO_TECNICO_SVILUPPO.md`), scritte senza guardare errori o previsioni dei
modelli dello sviluppo.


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
10. **Esecuzione:**
    - notti esclusive, fino a 3 processi a un thread, tetto di memoria 9 GiB, memoria disponibile ≥ 10 GiB all'avvio;
    - le coppie in corso alla scadenza si fermano e si rifanno;
    - si riprende solo con configurazione, ricevuta, campione e input identici.
11. **Codice:** `scripts/sft_observed_pilot.py` resta invariato (è nella ricevuta); il calcolo per coppia è
    `pair_main` del runner. Il commit del runner usato sullo sviluppo è lo stesso della verifica, salvo correzioni di
    errori di codice registrate secondo A.5.1.

12. **Quantili del §8:** differenze appaiate con pesi N/n, quantile pesato «inverted CDF» (il più piccolo valore la cui
    frequenza cumulata pesata raggiunge q).
13. **Associazioni del §8:** Spearman non pesato, con il numero di coppie valide; ρ indefinito con meno di tre coppie o
    con una variabile costante.
14. **Covariata del meridiano (§7):** distanza del centro della patch, |circ(CRVAL1 − CRLN_OBS)| dal keys.json a t₁.

15. **Lettura della convergenza (A.5.2, dallo sviluppo):** dipolo D, flussi e norma L² senza avvertenza (convergono in 72/72
    casi). Tilt, separazione e posizioni dei baricentri delle polarità si riportano con l'avvertenza che a 0,06° la
    discretizzazione li sposta oltre 10⁻³ delle scale del §5 in circa metà dei casi dello sviluppo (39/72 passano); nessuna
    modifica di griglia, riquadro o criteri.
16. **Esecuzione della verifica (dalle risorse dello sviluppo, non dagli errori):** notti esclusive 18:00–09:00, **al più 2
    processi** a un thread, tetto di memoria **14 GiB per processo** (massimo osservato 12,4 GiB, coppia 4580; la voce 10
    prevedeva 3 processi e 9 GiB), memoria disponibile ≥ 30 GiB all'avvio; coppie in corso alla scadenza fermate e rifatte;
    ripresa solo con configurazione, ricevuta, campione e input identici. Stima: circa 125 ore-CPU per 48 coppie, quindi
    4–5 notti con 2 processi.
17. **Errore osservativo (§7):** le 82 coppie C (1–2 ore) hanno una copertura del disco molto diversa dal campione SFT
    (distanza mediana dal meridiano 48,0° contro 0,17°): non danno una scala d'errore adeguata a 1–4,5 giorni. L'errore
    osservativo si dichiara **non stimato**; il rapporto C (`docs/SFT_HMI_REPEATABILITY_C_REPORT_20261127.md`) si riporta
    a parte come riferimento descrittivo a 1–2 ore.
