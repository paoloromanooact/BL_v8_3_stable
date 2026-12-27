# P11b — costo computazionale della diagnosi (§ 4) e del pilota (§ 6) (Claude, 27/12/2026 ~17:30)

**Nota di aprile:** §§ 3, 7.1, 9.7, 12; eq. (8), (18)–(19). Scopo: verificare *prima* di scrivere e congelare il codice di P11b-2/3
che la procedura del protocollo rev. 3 sia eseguibile entro il tetto di 48 ore di P11b-3 (§ 6) su 12 processi. Misure su questa
macchina (un thread BLAS per processo), sui disegni di P11b-1 (prova a secco `/tmp/claude-p11b/dry1_review`). Nessuna risposta letta.

## 1. Misure

| Operazione | HMI 03 (R1 n = 1938; C2 n = 255) | MWO ≤ 2009 (R1 n = 5355; C2 n = 519) |
|---|---|---|
| REML, una valutazione, Σ_R1 densa (costruzione + Cholesky) | 0,125 s (`A.restricted_ll`) | ~5,5 s (1,1 costruzione + 4,4 Cholesky) |
| REML, una valutazione, Σ_R1 con Woodbury (D + U M Uᵀ, U = [celle CR×emisfero, famiglie con ≥ 2 membri]) | ~0,01 s (nucleo 516) | ~0,3 s (nucleo 1378; ottimizzabile a ~0,1–0,2 s) |
| REML C2 con Σ_C2 = A Σ_R1 Aᵀ costruita da R1 (codice di A) | 0,10 s | ~5,5 s |
| REML C2 in forma chiusa (diag Σ a_i² s²(Φ_i/Φ_med)^{2q} + v K_celle(φ) + w (A Z_f)(A Z_f)ᵀ) | ~1–2 ms (stima) | ~2–4 ms (stima) |
| Precomp GLS su 1441 nodi (c, τ), per un rumore | 2,5 s (R1), 0,23 s (C2) | ~1 s (C2, stima) |
| Profilo GLS su tutti i nodi, per replica | 1 ms (C2) | ~2 ms (C2) |

Numero di valutazioni REML per una stima (§ 4 «Addestramento»): OLS, poi 2 alternanze REML ↔ profilo M1 su c = 0…0,80; 2 avvii;
G0 con 5 parametri (~100–150 valutazioni per avvio), G1 con 8 parametri (~300–400): **~600 valutazioni G0 + ~1600 G1 per stima**.
Blocchi: 17 (HMI), 37 (MWO).

## 2. Costo per replica della procedura letterale (§ 4 ripetuta in ogni replica, § 6 «Per ogni replica ricreare y R1 e C2
derivata, ripetere blocchi, stima, scelta, ristima, GLS e controlli»)

- MWO, R1 con Woodbury: 37 blocchi × 2200 valutazioni × 0,2 s ≈ **4,5 h per replica**; HMI ≈ 6 min. Con Σ densa ≈ 125 h per replica.
- Pilota ordinario (§ 7): 22 386 m repliche (m scenari): 156 702 repliche con 7 scenari → ≈ 7·10⁵ h·processo ≈ **6·10⁴ h su 12
  processi**, contro il tetto di 48 h (fattore ~1200). Anche il solo timing (13 × 7 × 32 = 2912 repliche) richiederebbe ~1100 h.
- Solo ristima finale sull'intero catalogo in R1 (senza blocchi): ~440 s per replica → 156 702 repliche ≈ 1600 h su 12 processi.
- Ristima finale in **C2 in forma chiusa** (senza blocchi): ~2200 × 3 ms ≈ 7 s per replica (due cataloghi, G0 e G1) + profilo →
  156 702 repliche ≈ **25 h su 12 processi** (291 018 con 13 scenari ≈ 47 h): entro il tetto.
- Blocchi in C2 in forma chiusa per le bande (statistiche fuori blocco): 54 blocchi × 2200 × 3 ms ≈ 6 min per replica →
  13 × 7 × 1199 repliche ≈ 900 h. Con solo G0, avvio caldo dal fit completo (~50 valutazioni per blocco): ~10 s per replica → ~25 h.

## 3. Conclusione e proposta di Claude (da rivedere con Codex prima del congelamento di P11b-2/3)

La **diagnosi osservata (P11b-2)** è eseguibile come scritta (una sola volta: MWO ≈ 4,5 h·processo, < 1 h su 12 processi) con
Woodbury esatto su R1 e riscontro denso ≤ 10⁻⁸ (§ 7). **Le bande del § 4 e il pilota del § 6 non sono eseguibili come scritti**
(fattore ~10³ sopra il tetto); il § 6 prevede «Se i primi sette superano il tetto, fermarsi per revisione»: chiedo la revisione
ora, prima di scrivere il codice, invece di misurarla con un timing che da solo supererebbe il tetto.

Proposta (rev. 4 di P11b §§ 4 e 6, da formulare con Codex, autore del protocollo):
1. **P11b-2 invariato** (R1 e C2, blocchi, G0/G1, scelta del § 4 sul dato osservato, ristima finale), con Woodbury e riscontro denso.
2. **Pilota e calibrazione (§ 6) in C2 con covarianza in forma chiusa:** in ogni replica ristima REML del rumore (famiglia scelta
   in P11b-2 per ciascun catalogo; M1 con le due alternanze del § 4) sull'intero catalogo, poi profilo congiunto; la scelta G0/G1 per
   blocchi si replica solo su un sottoinsieme fisso (per esempio le 32 repliche di timing per combinazione) per stimare la frequenza
   di adozione di G1, dichiarando che la soglia è condizionata alla famiglia scelta sul dato.
3. **Bande del § 4:** statistiche fuori blocco in C2 con solo la famiglia scelta, avvio caldo dal fit completo della replica,
   200 + 999 repliche per i soli scenari centrali (1–5) e le medie M0 e M1 (c = 0,10), oppure un numero ridotto concordato;
   le statistiche R1 osservate restano descrittive.
4. Tetto di 48 h e ordine degli scenari invariati; il timing misura la procedura ridotta.

In alternativa: (B) rumore fisso alla stima osservata in tutte le repliche (come P10b/A, plug-in), con i 13 scenari come stress di
errata specificazione: costo di minuti, ma la calibrazione non include l'incertezza di stima del rumore. Raccomandazione di Claude:
proposta 1–4 (mantiene la ristima per replica nel punto che conta per Λ₂₁ e per le posteriori di P11c).
