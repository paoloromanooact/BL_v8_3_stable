# Autorevisione di Claude del codice BT rev. 2 (7 dicembre 2026, Codex senza token)

1. Il codice legge solo i prodotti dello sviluppo (`DEV`); non ha percorsi verso la verifica (da aggiungere solo nel runner
   con cancelli, dopo il congelamento).
2. Residui: posizioni in coordinate tangenti con differenza circolare di longitudine × cos λ₀ (λ₀ = media delle latitudini
   iniziali delle polarità); D_C in G. Controllato a mano su 5 coppie (longitudini osservate, iniziali, MR, MS).
3. Corretto durante il selftest: coppie con residuo non definito (MS: 2 su 24) avvelenavano la posteriore; ora escono
   dalla calibrazione di quel candidato e dal punteggio di tutti.
4. t4 multivariata a scala diagonale: normalizzazione verificata (densità a residuo nullo > a 1°); griglia di s da 1e-3 a 50
   (posteriore interna alla griglia per tutti i candidati); prior semi-normale con Jacobiano della griglia logaritmica.
5. Σ_num dallo sviluppo: trascurabile (≤ 0,0011°): la discretizzazione non pesa sul punteggio delle posizioni, pesa sui
   criteri a 10⁻³ della convergenza SFT, che sono molto più severi.
6. Visto sullo sviluppo e dichiarato nella bozza: MS ha la scala delle posizioni più grande (0,47° contro 0,32° MR e 0,36° MP),
   spiegata dalla diffusione (≈ 2° in 3,5 giorni); stesso profilo di rotazione in MR e MS.
7. Da fare prima del congelamento: runner sulla verifica con cancelli (ricevuta BT antenata dei prodotti riassuntivi della
   verifica, impronte dello sviluppo e del campione), grafo dei gruppi della verifica per il bootstrap, seme registrato,
   riconteggio indipendente.
