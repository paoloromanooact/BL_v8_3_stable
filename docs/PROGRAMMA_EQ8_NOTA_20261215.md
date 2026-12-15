# Programma: la nota di aprile (5 pagine) e l'equazione (8) nelle sue due forme

Bozza di Claude, 15/12/2026, da rivedere con Codex. Richiesta di Gianluca (15/12): «a me interessa fare quello che c'è
nelle 5 pagine del pdf e l'equazione 8 nelle sue due forme». Riferimento: `docs/sharp_bl_diagnostics.pdf`.

## 1. Che cosa chiede la nota

- **Eq. (8), forma 1:** ε_BL = f(T), quenching di sola ampiezza, eq. (1): α_eff = α₀ / (1 + B_φ²).
- **Eq. (8), forma 2:** ε_BL = f(T, τṪ), quenching dinamico, eq. (2): α_eff = α₀ / (1 + B_φ² + τ²(∂ₜB_φ)²).
- **Ingredienti:** T ∝ B_φ (eq. 5, 15), Ṫ (eq. 16, liscio, Savitzky–Golay), χ = τṪ (eq. 4, 17), sorgente S_BL (eq. 9–12)
  ed efficienza ε_BL = S_BL/ΣΦ (eq. 13) o S/ΣA (eq. 14), per emisfero e totale (eq. 10, 22).
- **Test (§ 7):** 1 modelli annidati (18) contro (19); 2 fasi del ciclo; 3 residui di Joy contro T o χ; 4 asimmetria
  emisferica; 5 resa del campo polare (eq. 23).
- **Piano minimo (§ 10)** in 6 passi e **previsioni falsificabili (§ 11)** 1–5.
- **Dati alternativi (§ 8):** cataloghi BMR da magnetogrammi HMI/MDI o sinottici (8.1), cataloghi di macchie (8.2),
  serie emisferiche (8.3), campo delle calotte polari (8.4).

**Scelte del progetto rispetto alla nota** (decise da Gianluca): T e Ṫ solo da immagini HMI, senza SSN (T = √T_syn,
variante A, fedele a T ∝ B_φ; variante B = T_syn diretto, descrittiva); passo di una rotazione di Carrington (≈ mese);
Ṫ con Savitzky–Golay su 7 CR. La seconda forma dell'eq. (23) usa SSN ed è esclusa.

## 2. Stato, voce per voce (variante A, HMI 2010–2026)

| Voce della nota | Che cosa abbiamo fatto | Esito oggi | Stato |
|---|---|---|---|
| Eq. (9)–(14), S_BL ed ε_BL | Catalogo P1 (S_BL per HARP), R1 (eᵢ per regione, 1938) e C2 (eq. 13 per CR × emisfero, 255 celle) | misurate | ottenuto |
| **Eq. (8), forma 1** (modello M1) | Fit di 1/(1 + aT²) su R1 e C2 (tappa B) | R1: a = 0 (nessun quenching d'ampiezza); C2: a = 0,42 (descrittivo); fit «non calibrato» | indeciso |
| **Eq. (8), forma 2** (modello M2, τ profilato) | Tappa B; ricalibrazione C (post hoc); C1 con generatore corretto (in corsa) | B: nessun verdetto; C: «dinamica non rilevata», τ non identificabile, nessun margine | C1 attesa ~17:00 |
| Test 1, eq. (18)–(19) | Statistica fuori blocco nel runner | non rilevato (C) | in attesa di C1 |
| Test 2, fasi | Tabella per fase × emisfero × ciclo (criteri HMI) | descrittivo, nessuna regola, senza intervalli | da chiudere |
| Test 3, residui di Joy | T contro χ contro T+χ, fuori blocco | χ non migliora su T (guadagno −0,14%), descrittivo | da chiudere |
| Test 4, emisferi | Coppie N–S nella stessa CR | 56 concordi, 68 discordi su 124 (R1): nessuna indicazione | da chiudere |
| Test 5, resa polare (eq. 23, prima forma) | — | — | **da fare** |
| § 10.5 Nord e Sud separati | M1 e M2 per emisfero (test 4) | a = 0 in R1 in entrambi | descrittivo |
| § 10.6 sorgente cumulata contro calotte polari | (filone B1, in pausa) | — | **da fare** con il test 5 |
| § 9.7 robustezza (bin, liscio, τ) | finestre SG 3–21 CR, griglia di τ, varianti A/B | parziale | da riassumere |
| § 8.1 catalogo BMR alternativo | ARISE: abbinamento P0 fattibile; E1 (concordanza dell'efficienza) in corsa | — | oggi |
| Previsioni 1–5 (§ 11) | 1 (Mχ), 2 (test 1–2), 3 (R1), 4 (test 4), 5 (test 5) | 1–4 non rilevate o indecise; 5 non fatta | — |

## 3. Obiettivo

Per ciascuna delle due forme dell'eq. (8), per i test 1–5 e per le previsioni 1–5, una riga di esito con la regola
fissata prima: **rilevato** (con τ e intervallo), **escluso oltre un margine** (m dichiarato), oppure **non decidibile
con questi dati** (con la ragione: potenza, calibrazione, misura).

## 4. Programma

| Passo | Contenuto | Voce della nota | Quando |
|---|---|---|---|
| A | Esiti di C1 e di E1, con il riconteggio di Codex | forma 2, test 1; § 8.1 | oggi |
| B | Chiudere i test 2–4 con intervalli (bootstrap a blocchi per CR) e una regola di lettura fissata prima; nessun nuovo dato | test 2, 3, 4; previsioni 2–4 | 16/12 |
| C | Test 5: resa del campo polare per unità di flusso, YP = ΔD_polar(t + Δ)/ΣΦ, contro T e χ, con il campo delle calotte HMI; protocollo, potenza, un solo fit | test 5; § 10.6; previsione 5 | 16–18/12 (corsa di notte) |
| D | Tabella finale dell'eq. (8) e della nota: una riga per voce (§ 3) | tutte | dopo B e C |
| E (facoltativo) | Se E1 concorda e Gianluca approva: risposta ARISE su MDI + HMI (cicli 23–25), più fasi e più variazione di Ṫ | forma 2, § 8.1 | da decidere |

Regole: protocollo congelato prima di ogni stima, revisione reciproca Claude–Codex, via di Gianluca, corse lunghe fra le
18:00 e le 09:00, nessun SSN, nessuna bozza di articolo.
