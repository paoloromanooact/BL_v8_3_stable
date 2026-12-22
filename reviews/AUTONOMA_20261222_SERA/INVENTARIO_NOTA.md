# Inventario dei punti della nota che restano (passo 2, 22/12 sera) — bozza rev. 2 di Claude, da rivedere con Codex

Rev. 2: recepito il MODIFICO di Codex al giro 1 (`RISPOSTA_CODEX_INVENTARIO_R1.txt`): test 3 e previsione 3 con i predittori
mensili S1 passano a (b) dentro S4; previsione 2 con salita e declino distinti; dipendenza Nord–Sud del generatore
verificata in S4; τ circoscritto ai disegni verificati; confronto in area dichiarato descrittivo e sul proxy magnetico;
aggiunta la riga § 10.6. Non recepita, con motivo (§ 4 sotto): la verifica sintetica della potenza di S2 su un campione HMI
più ampio.

Fonte delle righe: `docs/TABELLA_D_EQ8_NOTA_BOZZA_20261216.md` (stato al commit `2d3157d`). Si elencano tutte le righe con
stato «bozza» (anche «bozza (lavoro precedente)» e le parti «bozza» di righe miste) e quelle il cui esito dice «aperta/aperto».
Classi del compito: **(a)** già risolta, serve solo verificare il testo contro i prodotti e portarla a «concordato» con Codex;
**(b)** affrontabile in giorni con i dati già sul PC (protocollo congelato dopo ACCETTO, corsa, riconteggi, riga D);
**(c)** non affrontabile: limite concreto dei dati, scritto nella riga. Ordine: eq. (8) e τ, poi test e previsioni, poi
§ 9. Regola di Gianluca (21/12): solo ciò che è nella nota; prima HMI, § 8 come complemento; SSN solo nella definizione
T = ±√SSN della nota (eccezione già autorizzata).

## 1. Eq. (8) nelle due forme e τ (§§ 1, 2, 3, 6, 10.4, 10.5, 12)

| Riga D | Classe | Motivo / azione |
|---|---|---|
| § 1, eq. (1) → forma 1 (B, H3, R1/C2) | (a) | Traduzione delle eq. (1)–(2) nelle forme M1/M2; verificare la formula del denominatore contro `PROTOCOL_EQ8_HMI_R1_C2.md`. |
| § 1, eq. (2) → forma 2 (C1, E-b, H4) | (a) | Come sopra; τ profilato su 0–3000 d (C1). |
| § 2, eq. (4), χ = τ ∂ₜB_φ | (a) | Testo neutro; τ non identificato in nessun passo (C1, E-b, B1, S2). |
| § 3, eq. (5), T variante A | (a) | Definizione del proxy HMI; la forma letterale ±√SSN ha già la riga S1 (concordata). |
| § 3, eq. (6), (7) | (a) | Rinvio a SOURCES, R1, C2: conteggi 1938 regioni e 255 celle da verificare. |
| § 3, forma 2 (C1) | (a) | δ̂ = 0 in R1 e C2 da `SUMMARY_C1.json` / `OBSERVED.json`. |
| § 6, eq. (16), (17) | (a) | SG su 7 CR; segni per ciclo; τ non identificato. |
| § 7.1 test 1 (parte C1) | (a) | Guadagni −0,35 % e −2,89 % da verificare; la parte S2 è già riconteggiata. |
| § 10.4 (parte B, C1), § 10.5 (parte `OBSERVED.json`, B) | (a) | Rinvii e numeri a = 0 (R1), 0,73/0,67 (C2) da verificare. |
| § 11, previsione 1 (parte C1) | (a) | Guadagni −0,08 % e +0,79 % contro soglie 0,22 % e 1,91 % da verificare. |
| § 12, eq. (24) | (a), dopo S4 | Testo di sintesi; aggiungere il rinvio a S4 se cambia qualcosa nei test 2 e 4. |
| **Stima di τ** (concordata) | (c) | Non decidibile **nei disegni verificati**: S2 (forma letterale, celle mensili R1 con almeno 3 regioni; O1 al 20,5 %/16,5 % a δ = 20 %, O3 mai superato), C1 ed E-b (proxy magnetico, HMI e ARISE MDI+HMI), B1 (MWO 1976–2012), C lungo (resa, 1907–2016), A (bayesiano). Nessuna serie di efficienza BL più lunga sul PC; il fit di dinamo (estensione) è chiuso (§ 31). Per un campione HMI più ampio vedi § 4. |
| Area: § 4.2–4.3 e § 5.2 come risposte dell'eq. (8) | (a) | La nota (§ 5.2) indica anche ε^(A) come osservabile da confrontare con T e τṪ: SOURCES l'ha fatto in forma **descrittiva e con il proxy magnetico HMI** (coefficiente di T² a zero, τ indeterminato); la nota (§ 4.1) preferisce il flusso. Una replica di S2 su ε^(A) non è proposta: Spearman 0,991 fra ε in area con separazione e ε in flusso sulle stesse celle; il proxy minimo (ρ 0,865) perde la separazione per costruzione. Da scrivere nella riga come motivo. |

## 2. Test (§ 7) e previsioni (§ 11)

| Riga D | Classe | Motivo / azione |
|---|---|---|
| **§ 7.2, test 2, fasi (eq. 20)** — sola fonte B | **(b) → S4** | **Non è la forma letterale.** D₂ di B è un contrasto fra \|Ṫ\| alto e basso *entro quartili di T* (cioè la previsione 2, «a pari ampiezza»), con T dal proxy HMI a cadenza CR; la nota chiede di dividere il ciclo nelle fasi (salita, massimo, declino, minimo) e vedere se l'efficienza è minima dove \|χ\| è massimo, con T = ±√SSN mensile (§§ 6, 9.1, 10.1). La tabella per fase di B è solo descrittiva. Fattibile in giorni: fasi mensili per emisfero già in S1, efficienza mensile HMI e generatore calibrato già in S2. |
| **§ 11, previsione 2** — sola fonte B | **(b) → S4** | D₂ di B è nella forma «a pari ampiezza», ma con il proxy HMI, su celle CR e con \|Ṫ\| che mescola salita e declino. Ripetizione con T = ±√SSN mensile per Nord e Sud sulle celle mensili di S2, con salita (forma letterale «faster-rising») e declino distinti. |
| **§ 7.4, test 4, efficienza emisferica (eq. 22)** — sola fonte B | **(b) → S4** | F₄ di B è nella forma della nota (emisfero con \|Ṫ\| maggiore ↔ efficienza minore), ma T_N, T_S vengono dal proxy HMI a cadenza CR; la nota (§§ 6, 8.3, 9.1) usa T_N, T_S dalla SSN emisferica mensile. Ripetizione sui mesi con cella al Nord e al Sud. |
| **§ 11, previsione 4 (parte efficienza)** — sola fonte B | **(b) → S4** | Come il test 4. La parte «tempo d'inversione» resta H1 (concordata, non decidibile con due cicli). |
| § 7.3 test 3 (B, SOURCES) | (a) + **(b) → S4** | G₃, G₃′, ramo Φ d sin α H: numeri da verificare. Kodaikanal e cataloghi già concordati. Manca la versione con il T della nota: G₃ e G₃′ sulle regioni R1 HMI con i predittori mensili S1, con calibrazione propria (spostamento circolare del calendario dei predittori). |
| § 11, previsione 3 («Previsione 3 aperta», concordata) | **(b) → S4** | H8 (proxy HMI) è descrittivo, intervalli non calibrati con lo zero. S4 ripete H8 (contributo dipolare firmato non normalizzato per HARP, crescita e declino) con T = ±√SSN mensile, con calibrazione propria (spostamento circolare del calendario dei predittori) e potenza per iniezione (calo del 20 % fra primo e terzo quartile di \|Ṫ\|). Poi la riga avrà un esito o il motivo di non decidibilità al posto di «aperta». |
| § 11, previsione 5 («Previsione 5 aperta», concordata) | (c) | C (HMI) e S3 (HMI) non decidibili per potenza; C esteso e S3 su MDI non calibrati; C lungo non decidibile per potenza. Nessun'altra serie polare più lunga sul PC. Sostituire «aperta» con «non decidibile» e il motivo. |
| § 7.4 inversione e accumulo (H1, concordata) | (c) | Due cicli HMI; WSO come controllo. Già con motivo. |
| § 7.5 test 5 (concordate) | (c) | Già con motivo (potenza / calibrazione). |
| § 10.6, sorgente cumulata contro calotte polari (H2, concordata: «L'attribuzione causale resta aperta») | (c) | Il confronto è fatto (descrittivo). L'attribuzione resta non decidibile con questi dati: la variazione polare somma i contributi di più rotazioni e cicli sovrapposti e il trasporto, che il confronto cumulato non separa (H2). Scriverlo come motivo nella riga. |

## 3. Proxy, dati, scelte pratiche (§§ 2, 4, 5, 8, 9, 10)

| Riga D | Classe | Motivo / azione |
|---|---|---|
| § 2, eq. (3) SOURCES/R1; eq. (3), (9) mappa–bipolo | (a) | 2485 HARP, filtro `valid_bl` e 20 pixel; pilota A2/A3 72 HARP: numeri da verificare. |
| § 4.1, eq. (9)–(10) | (a) | Sorgente con Hᵢ per N, S, totale. |
| § 4.2, eq. (11); § 4.3, eq. (12); § 5.2, eq. (14) | (a) | Forma letterale verificata nel protocollo SOURCES: ε^(A) = Σ[A d cos λ sin α_Joy H]/ΣA, proxy minimo Σ[A cos λ sin α_Joy H]/ΣA, con A = area magnetica dei pixel di polarità P1. Numeri (ρ 0,991 e 0,865, contrasti) da verificare. |
| § 5.1, eq. (13) | (a) | Risposta primaria di R1 e C2. |
| § 8.1 (E1, E-a2, P3), § 8.2 (H5, T3), § 8.4 (polfil, versioni) | (a) | Numeri da verificare. |
| § 9.1–9.6 | (a) | Aggiungere i rinvii a S1/S2 (mese civile, SG su 7 mesi) dove pertinenti. |
| § 9.7 (selezione, ripetibilità) | (a) | Lavoro precedente: numeri da verificare. |
| § 10.2, § 10.3 | (a) | Rinvii. |

## 4. Proposta di Codex non recepita: potenza di S2 su un campione HMI più ampio

Codex conta 148 celle al Nord e 134 al Sud con almeno tre regioni e predittori S1 (campione SOURCES), contro le 140 e 92 di S2
(campione R1 congelato). La potenza di O1 a δ = 20 % in S2 è 20,5 % (Nord) e 16,5 % (Sud). Con una statistica approssimativamente
normale, potenza = Φ(z − 1,645) a un lato: 16,5 % ↔ z ≈ 0,67 e 20,5 % ↔ z ≈ 0,82; z cresce come √n, quindi con 134/92 celle
z ≈ 0,81 (potenza ≈ 20 %) al Sud e con 148/140 z ≈ 0,84 (≈ 21 %) al Nord: lontano dall'80 %. Anche il livello secondario MONTH
(N + S insieme, 232 celle) aveva il 26 %. Le celle in più vengono da regioni fuori dal campione R1 (filtri diversi), con un
generatore da rifare. Esito prevedibile (non decidibile per potenza) per un costo di giorni: non proposto; il motivo va nella
riga della stima di τ.

## 5. Passo nuovo proposto: S4 (classe b)

**S4 — test 2 (eq. 20), test 3 (eq. 21), test 4 (eq. 22) e previsioni 2, 3, 4 con T = ±√SSN mensile sulle risposte HMI.**
Dati già sul PC: celle mensili MONTH_N (140) e MONTH_S (92) di S2, fasi e Ṫ di S1, generatore `GENERATOR_S2.npz` (verifica
preliminare superata in entrambi gli emisferi) per test 2, test 4 e previsione 2 (calibrazione sotto i nulli di B1, anche con
la variante a blocchi che conserva la dipendenza Nord–Sud, e potenza sotto M2); regioni R1 per il test 3 e campione H8 per la
previsione 3, con calibrazione per spostamento circolare del calendario dei predittori. Protocollo `docs/PROTOCOL_EQ8_S4_SSN_TESTS_DRAFT.md` → congelato dopo ACCETTO di Codex; script
nuovo `scripts/eq8_s4_ssn_tests.py` che importa S2 e B1 senza modificarli; semi 44_800_000–44_899_999. Costo stimato:
< 1 h su 14 processi (si corre di sera/notte). Esito in nuove righe D (§ 7.2, § 7.3, § 7.4, previsioni 2, 3 e 4).

## 6. Esito atteso del passo 2

Tabella D con ogni riga «concordato» (classe a, dopo verifica mia e di Codex) o con il motivo di non decidibilità (classe c);
righe S4 dopo la corsa e i riconteggi; nuovo § 32 del programma; HANDOFF.
