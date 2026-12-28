# Esito di L0 — fattibilità del quenching dinamico locale (28/12/2026)

Stato: riconteggio indipendente di Codex **CONFERMO** su tutti i numeri (`codex/RISPOSTA_ESITO_R1.txt`); testi dei §§ 3–5
sostituiti con quelli di Codex (scelta (a) per R, § 5 MODIFICO).

Corsa: `scripts/local_dq_l0.py` (SHA-256 0d26d140…, commit 5b177bb, ACCETTO di Codex al giro 3), protocollo congelato
`docs/PROTOCOL_LOCAL_DQ_L0.md` (ricevuta 7c68c27). 28/12 15:44–15:49, 19 435 mappe misurate (17 976 giornaliere + 1 459 di
rumore), tutte valide, gate di congelamento pulito. Prodotti in `results/LOCAL_DQ_L0/`. Nessuna efficienza, tilt o separazione letti.

## 1. Rumore (§ 3)
Intercetta del semivariogramma ≈ 0 e negativa per entrambi i proxy (T: −2,1·10⁻⁴ ± 3,2·10⁻⁴; T′: −3,9·10⁻⁴ ± 2,2·10⁻⁴) → la
regola scatta: σ_ln = √γ(1 h) = **2,5 % per T (Bmax)**, 1,9 % per T′; scala alternativa 1,8 % e 1,3 %. Celle qualificate solo a
|LON| < 20° (cell0, 3, 6); 10 619 mappe giornaliere sulla scala globale (rumore oltre 20° non campionato a parte).
Limite: l'oscillazione orbitale a 12/24 h può spostare γ(h) in entrambi i sensi (nota di Codex, giro 1 del codice).

## 2. Tabella di fattibilità (T primario, scala primaria, conteggi primari: finestre interamente da un lato di t_max, HARP con t_max non al bordo)

| | N crescita | N decadimento | S crescita | S decadimento |
|---|---|---|---|---|
| finestre centrate | 1 450 | 3 525 | 1 588 | 3 340 |
| HARP con almeno una |Ṫ| > 2σ | 308 | 698 | 332 | 647 |
| **coppie di intensità / HARP distinte** | **548 / 207** | **1 275 / 491** | **607 / 222** | **1 171 / 461** |
| … a |ΔLON| ≤ 30° | 388 / 188 | 903 / 464 | 437 / 206 | 852 / 430 |
| … a |ΔLON| ≤ 15° | 220 / 160 | 499 / 356 | 255 / 175 | 483 / 350 |
| mediana |ΔLON| nelle coppie | 25,5° | 25,6° | 25,3° | 25,1° |
| mediana età nelle coppie (giorni) | 6,3 | 7,2 | 6,4 | 7,4 |

Fra rami (N; S): **coppie +v/−v 2 in 2 HARP; 4 in 3 HARP**; miste 14 in 11; 38 in 14.
Escluse: finestre a cavallo di t_max 411 (N), 459 (S); HARP con t_max al bordo 137 (N), 112 (S); 106 HARP equatoriali a parte.
Scala alternativa: più coppie (N crescita 730/230 … S decadimento 1 614/537). T′: intensità N 697/236 e 1 551/530, S 744/242 e
1 494/499; +v/−v 1 e 3 HARP.

## 3. Copertura (§ 9)
Frazione di copertura della variazione oraria su disco (|LON| ≤ 50° su ≤ 60°), mediana: USFLUX crescita 0,63, decadimento 0,82;
AREA_ACR 0,71 e 0,85.
R per USFLUX è disponibile in **3 HARP per ramo, 6 distinte** su 2 483 (9 920 righe «no_window»). Causa diagnosticata dopo
la corsa: nei metadati le ore delle **06 e 18 TAI** hanno quasi sempre QUALITY `0x10000` o `0x10400`, escluse dal filtro {0, 0x80};
alle 06 e 18 TAI passa il filtro meno dello 0,5 % delle righe a ciascuna ora; sull'intero campione 9 920 righe «no_window» su 9 932
(2014, entro 50°: 188/223 HARP con 49 ore consecutive prima del filtro, zero dopo; verificato da Codex).

## 4. D-L1
(testo di Codex, scelta (a)) Il criterio congelato restituisce «no». Tutte e quattro le celle superano la soglia di conteggio.
La cadenza resta non valutabile sul campione. Le mediane di R per USFLUX, 0,80 in crescita e 0,67 in decadimento, poggiano su tre
HARP per ramo. Un emendamento L0-A1 (finestre che saltano le ore escluse) resta una diagnostica post hoc, da congelare
separatamente solo se L2 rende necessaria una decisione sulla cadenza.

## 5. Lettura (testo di Codex, descrittiva, senza efficienze)
Il conteggio sostiene il confronto di intensità in tutte e quattro le celle, con almeno 160 HARP per cella anche entro 15°. Le
coppie dirette +v/−v sono troppo rare per valutare la simmetria (2/2 al Nord, 4/3 al Sud; entro 30° restano 2/1, tutte al Sud).
Il confronto previsto è fra i cali stimati separatamente nei due rami sul supporto comune di T, |Ṫ| e longitudine. Il confronto
entro ramo controlla la distinzione crescita–decadimento per costruzione. Con una distanza mediana di circa 25°, longitudine e
geometria in evoluzione restano possibili fonti di confondimento da verificare in L2.

## 6. Scale di evoluzione osservate (diagnostica di Claude dopo l'esito, per la domanda di Gianluca su τ_loc)
Su derivate primarie distinguibili dal rumore (T): t_ev = T/|Ṫ| mediana ≈ 12 giorni in entrambi i rami (10° percentile 4,3 g in
decadimento, 3,7 g in crescita); |Ṫ|/T mediana 8 %/giorno, 90° percentile 23–27 %/giorno; soglia 2σ ≈ 3 %/giorno. Ne segue che
con le mappe giornaliere il termine (τ_loc Ṫ/T)² diventa apprezzabile per τ_loc ≳ 2–3 giorni; τ_loc di ore sarebbe visibile solo
nelle prime ore di emersione, non campionate alla cadenza giornaliera. Da verificare in L2 (τ_loc minimo rilevabile).

## 7. Passo successivo (ACCETTO di Codex)
L1 → L2: Claude scrive L1; Codex scrive la prima bozza di L2 sui contrasti definiti da L1, con revisione incrociata. L2 parte dal
nullo di sola geometria, poi perturba le stesse sequenze ricalcolando congiuntamente predittori e risposta, poi cali noti.

## 8. Aggiunte di Codex dalla TUI (incollate da Gianluca, `codex/RISPOSTA_CODEX_TUI_ESITO_L0_via_Gianluca.txt`)
- D-L1 (testo di Codex): «D-L1 ha esito formale «no». Tutte e quattro le celle superano la soglia operativa di 100 HARP. La componente
  cadenza resta non valutata, perché R per USFLUX è disponibile per tre HARP per ramo. La frazione mediana degli incrementi orari
  direzionali osservati entro ±60° che ricade entro ±50° è 63,2 % in crescita e 82,5 % in decadimento per USFLUX, 71,3 % e 85,4 % per
  AREA_ACR.» L0-A1, se servirà: stessa regola di ammissibilità per numeratore e denominatore, gestione degli estremi e copertura
  minima per ramo, fissate prima del calcolo.
- Rumore: per Bmax il carattere di limite superiore di √γ(1 h) dipende dalle ipotesi del protocollo sugli errori e sull'evoluzione.
- § 5, precisazione: dentro il ramo età e geometria possono ancora variare insieme a |Ṫ|; L2 deve verificare quanto contrasto resta
  identificabile dopo i controlli di posizione sul disco, includendo l'incertezza del rumore oltre 20°.
