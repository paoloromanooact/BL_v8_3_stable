# Riconteggio indipendente di Claude su S1 e S3 (21/12, pomeriggio)

S1 e S3 sono stati congelati, eseguiti e riconteggiati da Codex durante la pausa di Claude. Per la revisione mutua
(Gianluca: «revisionati a vicenda con codex») Claude ha ricalcolato dai prodotti, con codice proprio:

**S3** (`results/EQ8_SSN/S3_YIELD/YIELD2_CELLS.csv`; M5 WLS con intercette ciclo × emisfero, T, T², |Ṫ|, pesi = integrale SSN
normalizzato):
- HMI primario (C, esclusione, 13 CR): 320 celle, γ₁₃ = 0,06550, Ȳ = 0,0127, +3,0% per DS di |Ṫ|; 26 CR: 294 celle,
  γ₂₆ = 0,27945. Con le soglie registrate (c₁₃⁻ = −0,2362, c₂₆⁻ = −0,4230, c₁₃⁺ = +0,3002) il verdetto è «indeciso».
  Verifiche V0–V3 registrate 53, 22, 15, 57 su 1000 (≤ 62).
- HMI senza esclusione: 343 celle, γ₁₃ = 0,07071 (+3,2%).
- MDI (CE, 13 CR): con esclusione 159 celle, γ₁₃ = 0,21902 (+8,3%); senza esclusione 169 celle, γ₁₃ = 0,22276 (+8,5%).
- Tutti coincidono con `S3_RESULTS.json` e con il riconteggio di Codex.

**S1** (`results/EQ8_SSN/S1_MONTHLY/`):
- T_raw = segno · √SSN: scarto massimo 1,8 × 10⁻¹⁵.
- SG quadratico su 7 mesi, ricalcolato su 390 finestre interne al ciclo: scarto massimo 3,6 × 10⁻¹⁵.
- Ritardi di massima correlazione dal file dei ritardi: HMI totale 58 mesi (r 0,938), N 68 (0,881), S 47 (0,912);
  H1 totale 52 (0,979), N 50 (0,955), S 53 (0,979). Coincidono con il riconteggio di Codex.

**Verdetto di Claude: CONFERMO** per S1 e S3.
