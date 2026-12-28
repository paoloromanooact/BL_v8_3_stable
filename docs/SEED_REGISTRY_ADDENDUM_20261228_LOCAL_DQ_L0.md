# Addendum al registro dei semi — programma L, passo L0 (fattibilità del quenching dinamico locale, 28 dicembre 2026)

- **Codice:** `scripts/local_dq_l0.py`. **Protocollo:** `docs/PROTOCOL_LOCAL_DQ_L0.md` (copia congelata di
  `docs/PROTOCOL_LOCAL_DQ_L0_DRAFT.md` rev. 3).
- **Riserva:** 961 000 000–961 099 999, libera al 28/12 (nessuna occorrenza in docs/, scripts/, python/ e nei file di P11;
  P11b/P11c usano le bande 874 M e 875 M).
- **Semi:**
  - bootstrap a blocchi per HARP dell'intercetta del semivariogramma (§ 3): 961 000 000 + k, k = 0 (T), 1 (T′), più
    961 000 100 + 10·cella + k per le stime di cella;
  - repliche congiunte delle derivate per σ_c (§ 7): 961 010 000 + k, k = 0 (T), 1 (T′), 2 (T con la scala alternativa
    √(γ(1 h)/2)), 3 (T′ con la scala alternativa);
  - selftest: 961 099 000–961 099 099.
