# Verifica di Claude delle righe «bozza» della tabella D (22/12 sera, passo 2, classe a)

Controllo indipendente (agente di controllo di Claude, sola lettura) delle 42 righe in stato «bozza» o con una parte «bozza»
di `docs/TABELLA_D_EQ8_NOTA_BOZZA_20261216.md` (stato al commit `2d3157d`) contro i prodotti citati in «Fonte».

**Esito: 39 righe verificate (numeri e arrotondamenti coincidono), 3 discordanze solo di testo, 0 non verificabili.**

Abbreviazioni: OBS = `results/EQ8_HMI/R1/OBSERVED/OBSERVED.json` (`A_primary`); C1S = `results/EQ8_HMI/R1/PROTOCOL_C1/SUMMARY_C1.json`;
BS = `results/EQ8_HMI/B_FORM1_TESTS/B_SUMMARY.json`; SRC = `results/EQ8_HMI/SOURCES/SOURCE_COMPARISON.json` con
`docs/EQ8_HMI_SOURCES_RESULTS.md`, `docs/PROTOCOL_EQ8_HMI_SOURCES.md`, `scripts/eq8_hmi_sources.py`; PR = `docs/PROTOCOL_EQ8_HMI_R1_C2.md`.

## Discordanze di testo (da correggere nelle righe)

1. **§ 4.1, eq. (9)–(10):** la riga dice che la sorgente in flusso è usata da «R1, C2, C, H2, H8»; C usa solo ΣΦ
   (`phi_mx`) per la resa ΔD/ΣΦ (`scripts/eq8_c_test5.py` righe 90 e 187), non la sorgente dell'eq. (9). Togliere C.
2. **§ 9.1:** lo Spearman 0,9996 (`results/EQ8_HMI/H4_ROBUSTNESS/H4_SUMMARY.json`, `month_check`, 231 celle) è un controllo
   di coerenza fra le efficienze mensili ricostruite in H4 e `EFFICIENCIES_BY_MONTH.csv`, non una concordanza fra bin CR e
   bin mese civile; la riga non cita S2, che usa il mese civile.
3. **§ 9.2:** «SHARP 0–360°» non corrisponde ai dati: il tilt in ingresso è `tilt_deg` di P1
   (`results/P1/P1_SBL_CATALOG_BY_HARP.csv`, fra −180° e +180°), riportato a ±90° con lo stesso seno e allineato per emisfero
   con sign(λ) (`docs/PROTOCOL_EQ8_HMI_SOURCES.md` riga 7). La conversione è applicata correttamente.

## Osservazioni (precisazioni consigliate)

- **§ 2, eq. (3):** filtro incompleto nella riga: lo script richiede anche Φ ≥ 10²¹ Mx, cicli 24–25, `cycle_state` diverso da
  AMBIGUOUS e record non di controllo (`scripts/eq8_hmi_sources.py` riga 61). n = 2485 confermato.
- **§ 4.2:** manca che cosa misura il «contrasto» (effetto di un aumento di |Ṫ| a pari T, 312 celle).
- **§ 7.1, parte C1:** −0,348 % e −2,886 % confermati, sotto le soglie C1 (minimo con omissione di blocco −0,0064 e −0,0374
  contro 0,00425 e 0,00776); manca la potenza C1 dell'eq. (19) (26,5 % in R1 e 29,5 % in C2 a δ = 30 %).
- **§ 8.1, E1:** «il test sui ranghi» è un test di Wald sulla dipendenza delle differenze di rango da |Ṫ| e T (p = 0,3655).
- **§ 8.1, BARD:** «in eᵢ il fattore esplicito di flusso si elide» è un'interpretazione; P3 avverte che C1 non valida
  l'ampiezza di S_BL e che la soglia di 100 G incide anche su d, λ e α.
- **§ 8.2, T3:** β₃ = −4,934 [−10,210; +0,342] è un intervallo nominale al 97,5 % (livello non scritto nella riga).
- **§ 8.4, calotte:** non cita le serie polari di C esteso (Mr MDI non riempite), C lungo (facole MWO, MWO, MDI, HMI) e S3.
- **§ 8.4, versioni:** «già decisa nel protocollo» è superato: C esteso è stato eseguito (programma § 15).
- **§ 9.7, selezione:** la «Fonte» non cita `results/EQ8_HMI/FAMILY_CHECK/FAMILY_CHECK.json` (1651 regioni, 244 celle,
  −0,00249 e −0,00236, variazione massima 4,88 × 10⁻⁵).
- **§ 11 (1), parte C1:** potenza propria della previsione 1 in C1: 44,5 % (R1) e 27 % (C2) a δ = 20 %, 68,5 % e 41,5 % a
  δ = 30 %; è la citazione più diretta di «per potenza insufficiente».
- **§ 3, eq. (5):** «al posto di √SSN» convive con la riga S1 che usa √SSN: aggiungere il rimando.

## Righe verificate senza rilievi (fonte principale)

§ 1 eq. (1)–(2) (PR; griglia τ 0–3000 d in OBS); § 2 bipolo (`results/SFT_MAP_BIPOLE_PILOT_A2/SUMMARY.csv`: −0,71 %
[−26,2; +13,4], 59 rapporti; [−0,9; +4,4] e [−27,0; +35,7]); § 2 eq. (4) (C1S τ [[0, 3000]]); § 3 eq. (5)–(7) (1938 e 255 in
OBS; 604 righe `EFFICIENCIES_BY_CR.csv`); § 3 forma 2 (C1S δ = 0 in R1 e C2, nessun margine); § 4.3 (ρ 0,8653, contrasto
−0,000227 [−0,00895; +0,00849]); § 5.1–5.2 (ρ 0,99115; A = (npos + nneg) × area del pixel); § 6 eq. (16)–(17); § 7.2 (BS
2,379 [−2,249; +5,880], 0,585 [−3,965; +4,838]); § 7.3 (G₃ −0,00136 [−0,00749; +0,00498]; G₃′ −0,00299 [−0,00588; −0,00088];
ramo −0,4024 [−1,3780; +0,5733]); § 7.4 (56/68, 0,452 [0,374; 0,510]; 43/51, 0,457 [0,384; 0,533]); § 8.1 E-a2 (k = 1,367,
prima della radice); P3 (999 coppie, 3,4° [3,1; 3,8], 97,1 %, 1,67, 68 MDI); § 8.4 versioni (216 copie, 5–2774 d, mediana
388); § 9.3–9.6; § 9.7 (62–72 %, 8,8–11,5 % → «9–12 %», 23–26 %, 1,19–1,67; ripetibilità 82 coppie, 0,00876
[0,00714; 0,01024], 3,13°, 1,26°); § 10.2–10.5 (C2 a = 0,733 e 0,667, SSE M1 = M2); § 11 (1) (−0,00079 e +0,00790 contro
0,00220 e 0,01911), (2), (4); § 12 (`EFFICIENCIES_BY_MONTH.csv` 181 N, 174 S; H3 limite unilaterale 0,30).

Nelle righe «bozza» non compare «limite»; nessun numero contraddice una riga «concordato».
