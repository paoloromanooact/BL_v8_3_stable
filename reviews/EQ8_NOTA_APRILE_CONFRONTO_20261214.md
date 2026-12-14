# Nota di aprile 2026 (5 pagine) contro la bozza R1/C2 rev. 2 (Claude, 14 dicembre 2026)

Lettura integrale di `docs/sharp_bl_diagnostics.pdf` (pagine viste come immagini) e confronto con
`docs/PROTOCOL_EQ8_HMI_R1_C2_DRAFT.md`. Nessuna risposta (tilt, Hale, efficienza) letta. SSN non è usato (decisione dell'utente).

## 1. Punto sostanziale: la scala di T

- La nota (eq. 5 e 15) definisce **T = s(t)·√SSN**, cioè una grandezza proporzionale al campo toroidale B_φ; le leggi
  (1) e (2) sono 1 + B_φ² e 1 + B_φ² + τ²(∂_t B_φ)².
- La bozza usa **T_syn** (|Br| medio ≥ 50 G nella fascia 0–40°, per emisfero) **direttamente** al posto di B_φ:
  M1 = 1 + a T², M2 = 1 + a (T² + τ² Ṫ²).
- **Argomento solo HMI (nessun uso di SSN, decisione dell'utente del 13–14/12):** nella nota T² = SSN è una misura della
  quantità di flusso che emerge, cioè ∝ B_φ². Il corrispondente HMI di quella misura è proprio T_syn, flusso non segnato
  per unità di area nella fascia attiva. Quindi l'analogo HMI di T = √SSN è **√T_syn**, non T_syn. (Un controllo rapido
  contro SSN fatto il 14/12 è stato ritirato su richiesta dell'utente: SSN non si usa nemmeno come verifica.)
- Conseguenza: se T_syn ∝ B_φ², con T_syn al posto di B_φ M1 diventa di fatto 1 + a B_φ⁴ e M2 non è la forma (2) della nota. Con la scala
  della nota, B_φ ∝ √T_syn, quindi B_φ² ∝ T_syn e (∂_t B_φ)² ∝ Ṫ_syn² / (4 T_syn): la forma (2) diventa
  1 + k (T_syn + τ² Ṫ_syn² / (4 T_syn)). Cambiano le forme confrontate e il significato di τ.
- Proposta prima della tappa A: definire **T_eq8 = √(T_syn)** (con la stessa regola per il pavimento; sensibilità con
  T_syn − T_min), e Ṫ_eq8 dalla derivata SG di T_eq8 oppure Ṫ_syn / (2√T_syn); mantenere T_syn diretto come sensibilità
  dichiarata. Da decidere con Gianluca (e Codex se disponibile); richiede di aggiornare il generatore e lo studio di potenza.

## 2. Altri scostamenti dalla nota (da decidere, non errori)

1. **Previsione 1 della nota** («ε_BL dipende più da χ = τṪ che da T»): è la prima previsione falsificabile della nota
   (§11) ed è esclusa dalla bozza. Proposta: aggiungerla come confronto secondario M_χ (solo tasso) contro M1 (solo
   ampiezza), con la stessa verifica fuori blocco.
2. **Test 1 nella forma della nota** (eq. 18–19, polinomi annidati con χ, χ², Tχ, quindi con il segno): la bozza confronta
   forme fisiche (1)/(2) e M0–M5. Il confronto esatto 18/19 è stato fatto nel primo test a celle (con predittori firmati);
   va detto nel testo se R1/C2 lo ripete o no.
3. **Segno:** la nota usa T e χ firmati (s(t) cambia segno ogni ciclo); nelle forme (1)/(2) entrano solo i quadrati, ma i
   termini lineari dell'eq. 19 dipendono dal segno. Va scritto come si fissa s(t) con le sole serie HMI.
4. **Lisciatura:** la nota chiede di lisciare T «lightly» prima di derivare e di provare la robustezza alla larghezza;
   w = 7 CR (191 giorni) come valore primario è una lisciatura forte; le sensibilità 3–15 CR ci sono.
5. **Test 2 (fasi), 4 (asimmetria emisferica), 5 (resa polare)** restano fuori: è una scelta legittima, ma il test 5 è
   quello che collega l'equazione 8 al campo polare. Va scritto come lavoro successivo.
6. **Proxy della sorgente:** R1 usa e_i = d cos λ sin γ H per regione (previsione 3 della nota, «contributo per BMR»),
   coerente; le efficienze di cella (eq. 13) sono in C2.
