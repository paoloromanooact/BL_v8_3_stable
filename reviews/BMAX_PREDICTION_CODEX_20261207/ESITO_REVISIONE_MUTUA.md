# Esito della revisione mutua sulla bozza «Quenching locale e previsione del tilt HMI» (7 dicembre 2026)

Revisione di Claude: REVISIONE_CLAUDE.md; risposta di Codex: RISPOSTA_CODEX_1_REVISIONE.txt. Claude accoglie tutte le
modifiche di Codex.

**A. Campo massimo**
- A1: supporto comune in flusso attorno al nodo definito sui soli metadati; conteggi sopra e sotto il nodo per quartile di
  flusso, ciclo ed emisfero.
- A2: misura robusta = 99,9° percentile di |Br| sui pixel ammissibili; controllo di longitudine e numerosità dei pixel;
  scenari di sensibilità dal pilota appaiato (rumore ed evoluzione fra i record).
- A3: nodo principale 2,5 kG sul massimo radiale, 2 kG in sensibilità, termine continuo a flusso fissato; nodo del 99,9°
  percentile fissato per equivalenza di quantile, prima dei tilt.
- A4: effetto minimo e criterio di potenza fissati prima; calibrazione di nulli (con e senza dispersione dipendente dal
  campo) e alternative sul disegno reale; se la potenza non basta, solo stima descrittiva.
- A5: contrasto nel contributo al dipolo, con incertezza, a flusso e geometria comparabili.

**B. Previsione fuori campione D1 contro D3** — titolo: «Rianalisi dell'archivio HMI con validazione incrociata temporale».
- B1: uso pregresso delle 246 HARP riservate (noise_params, BQ-D) registrato; la riserva resta solo per sensibilità.
- B4 (prima di B2): prova su sintetici con le dimensioni effettive dei training (con cinque blocchi i training sono in
  genere più piccoli che con dieci: correzione di Codex alla revisione di Claude), soglie diagnostiche invariate, tempi
  registrati, limite alle estensioni fissato prima.
- B2: gamma di effetti compatibili con R1/R2; frequenza con cui il disegno distingue il guadagno D3 − D1, con errore Monte
  Carlo e variabilità fra blocchi stimati separatamente. Decide se il confronto si fa.
- B3: media per record sui cinque blocchi come misura principale, guadagni per blocco separati (incluso quello da 94);
  esito inconclusivo prefissato se resta una coppia incompleta.

**Ordine:** prima la specifica delle prove sintetiche; per B, B4 poi B2; per A, A1–A3 poi A4; protocolli congelati prima
di qualunque fit sui tilt osservati.
