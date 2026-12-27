"""P8 (programme docs/PROGRAMMA_EQ8_20261224.md rev. 7): update of the 23/12 report into the 27/12 report.

Applied to the copies in reports/RESOCONTO_EQ8_20261227/ (the 23/12 files stay unchanged): header and date, first-page
summary, table of section 5, new section 6.7 (calibrated significance of the two forms of Eq. (8) and tau: S5, A-T,
A-T-V, A-L, from the P7 synthesis accepted by Codex), section 10 status. Each replacement must match exactly once.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

S67 = """
<h3>6.7 Significatività calibrata delle due forme e di τ (S5, A-T, A-T-V, A-L; 24–27 dicembre)</h3>
<p>Alla domanda di Gianluca del 24/12 («dobbiamo fare analisi statistica per poter dire forma 1 o forma 2 dell'eq. 8 e τ con una certa significatività») rispondono quattro passi nuovi, tutti con protocollo congelato prima della corsa, riconteggi indipendenti concordi di Claude e di Codex e testo rivisto da Codex; tutti <b>post hoc</b> (le risposte erano già state aperte), quindi nessun esito è confermativo. A differenza dei §§ 6.3–6.6, qui ogni lettura è <b>calibrata per simulazione</b>: falsi favori (o falsi rifiuti), potenza e copertura sono misurati su repliche con verità nota, e una lettura vale solo se la calibrazione lo consente. Probabilità e fattori di Bayes restano condizionati ai prior e al modello di rumore. Sintesi completa: <code>reviews/AUTONOMA_20261224_AT/SINTESI_AT_AL.md</code>; programma della nota §§ 34.4 e 35.</p>
<ul>
<li><b>S5</b> (T lisciato a lungo come nella ricostruzione SINDy, § 9.6 della nota: SSN mensile con Savitzky–Golay su 49 mesi, B<sub>r</sub> con SG su 55 rotazioni; efficienza HMI mensile). Generatore calibrato nei tre primari; <b>non decidibile per potenza</b>: O1 a δ = 20 % 8,5 % al Nord e 6,5 % al Sud con SSN, 12,5 % al Nord con B<sub>r</sub> (soglia 80 %); B<sub>r</sub> Sud senza supporto (17 celle su 60); nessun margine su δ; O3 non superato in nessuno dei 16 scenari; fit non ammesso, τ non stimato.</li>
<li><b>A-T</b> (fattori di Bayes calibrati, T da SSN mensile 01b e dalle aree 09, efficienza HMI, C2 primario): log₁₀ BF₂₁ −0,051 (01b) e −0,124 (09), log₁₀ BF₁₀ −0,062 e −0,053: <b>«evidenza non decisiva; non decidibile per potenza»</b> per entrambi i proxy (discriminazione a δ = 20 % 269 e 54 su 1000, soglia 80 %; falsi favori ≤ 32/1000 in tutte le nulle); O3 non superato (0/1000); τ non identificato sul dato. P(M2 | dati) alta è troppo sicura (classe 0,9–1: 96 % previsto, 71–73 % vero).</li>
<li><b>A-T-V</b> (rapporti di verosimiglianza calibrati Λ₂₁ = 2[ℓ̂(M2) − ℓ̂(M1)] e Λ₁₀ = 2[ℓ̂(M1) − ℓ̂(M0)], stessi dati di A-T, rumore fisso, generatore E-b): Λ₂₁ = 0 in tutti i casi; con 01b «nessun rifiuto della forma 1; non decidibile per potenza» (237/1000 a δ = 20 % in C2), con 09 in C2 il test <b>non è calibrato</b> (66/1000 falsi rifiuti sotto M1 con c = 0,45, soglia 62); Λ₁₀ 0,06 e 0,12, «nessun rifiuto di M0; non decidibile per potenza». <b>O2 (limite sul calo dinamico):</b> per 01b e 09, separatamente, <b>δ &lt; 0,20 in C2 e δ &lt; 0,30 in R1 (95 % calibrato sul reticolo verificato)</b>; il limite riguarda il calo fra il primo e il terzo quartile di |Ṫ| di ciascun proxy a T mediano, con rumore fisso e generatore E-b congelato (δ e τ iniettati nelle singole regioni R1 prima dell'aggregazione in C2). <b>O2 non è superato</b> (sotto M1 al 10 % il test rifiuta δ ≥ 0,20 in 393/1000 repliche per 01b e 259/1000 per 09 in C2): il fit resta chiuso e il limite non dice nulla su τ, che resta non identificato sul dato (O3 0/1000).</li>
<li><b>A-L</b> (confronto bayesiano e di verosimiglianza calibrato sulla resa polare secolare, prima forma dell'eq. 23, 127 celle 1907–2016, T dalle aree; rumore d'osservazione propagato più componente solare; calibrazione sotto il generatore dei residui G1 e sotto la traiettoria polare G2 con la verità iniettata nella sorgente). log₁₀ BF₂₁ = +1,27: <b>«favore apparente a M2, non calibrato»</b>, perché log₁₀ BF₂₁ &gt; 1 accade anche sotto le nulle in 613–818 repliche su 1000 con G1 e 941–980 con G2 (sotto M0 il valore osservato è superato nel 53 % e nel 91 % delle repliche) e dipende dai prior (da 0,53 a 1,70 con i 18 prior di c e τ, da 0,35 a 3,78 con i prior delle rese α); M2 non migliora il massimo di M1 (Λ₂₁ = Λ₁₀ = 0, massimo a c = 0). log₁₀ BF₁₀ = +0,02 non decisivo. Λ₂₁ e Λ₁₀ calibrati ma con potenza ≤ 17,3 % (M2 a δ = 20 % e 30 % non realizzati in G2): «non decidibili per potenza»; O2 nessun margine dichiarabile; O3 0/1000; τ non identificato sul dato. La P(M2 | y) = 0,91 non si legge come probabilità calibrata: con G1 e G2 la classe 0,9–1 di P(M2) ha frequenza vera 0,39 e 0,35, e la posteriore di τ sotto M2 copre il τ vero solo nel 2–56 % delle repliche dei tre scenari O3 (intervalli stretti e spostati verso τ lunghi).</li>
</ul>
<table>
<tr><th>Dato (risposta; T)</th><th>Passo</th><th>log₁₀ BF₂₁; log₁₀ BF₁₀</th><th>Λ₂₁; Λ₁₀</th><th>O1</th><th>O2</th><th>O3 e τ</th></tr>
<tr><td>Efficienza HMI; B<sub>r</sub> HMI mascherato (03)</td><td>A, C1</td><td>−0,037; +0,042 (C2): non decisiva, non decidibile per potenza</td><td>n.d. (P10b)</td><td>non decidibile per potenza (C1)</td><td>nessun margine (C1)</td><td>non superato; τ indeterminato</td></tr>
<tr><td>Efficienza HMI; ±√SSN mensile (01b)</td><td>A-T, A-T-V</td><td>−0,051; −0,062: non decisiva, non decidibile per potenza</td><td>0; 0,06: nessun rifiuto, non decidibile per potenza</td><td>non valutato con calibrazione</td><td><b>δ &lt; 0,20 (C2), δ &lt; 0,30 (R1)</b>; O2 non superato</td><td>non superato (0/1000); τ non identificato</td></tr>
<tr><td>Efficienza HMI mensile; SSN (S2) e T lisciato lungo (S5)</td><td>S2, S5</td><td>n.d.</td><td>n.d.</td><td>non decidibile per potenza (6,5–20,5 %)</td><td>nessun margine</td><td>non superato (0/16)</td></tr>
<tr><td>Efficienza HMI; aree (09)</td><td>A-T, A-T-V</td><td>−0,124; −0,053: non decisiva, non decidibile per potenza</td><td>0 (C2 non calibrato); 0,12: nessun rifiuto, non decidibile per potenza</td><td>non valutato con calibrazione</td><td><b>δ &lt; 0,20 (C2), δ &lt; 0,30 (R1)</b>; O2 non superato</td><td>non superato (0/1000); τ non identificato</td></tr>
<tr><td>Mount Wilson 1976–2012; aree</td><td>B1</td><td>n.d.</td><td>n.d.</td><td>non decidibile per potenza (45,5 %)</td><td>nessun margine</td><td>non superato</td></tr>
<tr><td>Resa polare secolare 1907–2016; aree</td><td>C lungo, A-L</td><td>+1,27 (favore apparente a M2, non calibrato); +0,02 non decisiva</td><td>0; 0: nessun rifiuto, non decidibile per potenza</td><td>non valutato con calibrazione</td><td>nessun margine</td><td>non superato (0/1000); τ non identificato</td></tr>
</table>
<p class="small">Verdetti calibrati; n.d. = non calcolato in quel disegno. R1 e C2 derivano dalle stesse regioni e le righe HMI condividono la stessa risposta: le evidenze non si sommano. La resa polare è una verifica indiretta dell'efficienza dell'eq. (8). Tabella completa (BIC, R(τ), posteriori di τ accanto ai prior, probabilità condizionate con sensibilità ai prior, affidabilità di P(M | dati)) nella sintesi P7.</p>
<p><b>Lettura.</b> Nessun confronto calibrato decide fra le due forme dell'eq. (8), con nessuno dei dati disponibili: dove i test sono calibrati, la potenza a un calo dinamico del 20 % resta sotto l'80 % (Λ₂₁: 15,3–39,9 %; fattori di Bayes: limiti inferiori di Wilson della discriminazione fra il 4 % e il 37 %; O1: 6,5–45,5 %). Anche la forma 1 contro l'assenza di quenching è non decidibile per potenza. τ non è identificato sul dato in nessun caso (O3 mai superato). L'unico esito calibrato nuovo è il limite O2 di A-T-V sul calo dinamico, che però non apre il fit e non informa su τ. Non è una prova di assenza dell'effetto. Il programma statistico concordato prosegue con P10 (predittori, Λ₂₁ calibrato su HMI 03, regione calibrata di (a, b) e τ), i cui esiti entreranno in un addendum datato a questo resoconto.</p>
"""

REPL = [
    ("resoconto del progetto BL-HMI al 23 dicembre 2026<br>",
     "resoconto del progetto BL-HMI al 27 dicembre 2026 (aggiornamento del 23/12: nuova sezione 6.7, S5 e confronti calibrati A-T, A-T-V, A-L)<br>"),
    ("(BIC per versione di T, supporto relativo e probabilità bayesiane dei §§ 6.3–6.6, grandezze dell'appendice C), rivedute da Codex.</div>",
     "(BIC per versione di T, supporto relativo e probabilità bayesiane dei §§ 6.3–6.6, grandezze dell'appendice C), rivedute da Codex. I confronti del § 6.7 sono calibrati per simulazione e riconteggiati, ma anch'essi post hoc.</div>"),
    ("Gli esiti osservativi sono post hoc.</li>\n</ul></div>",
     "Gli esiti osservativi sono post hoc.</li>\n<li><b>Significatività calibrata (§ 6.7, 24–27/12).</b> Fattori di Bayes e rapporti di verosimiglianza calibrati per simulazione (A-T, A-T-V con T da SSN mensile e dalle aree; A-L sulla resa polare secolare 1907–2016) e la lisciatura lunga di S5 confermano il quadro: <b>nessun confronto calibrato decide fra le due forme dell'eq. (8) e τ non è identificato sul dato</b>. Sulla resa polare log₁₀ BF₂₁ = +1,27 è un favore apparente a M2, non calibrato (valori così alti anche sotto M0). L'unico esito calibrato nuovo è un limite sul calo dinamico: con T da SSN mensile o dalle aree, δ &lt; 0,20 per cella (95 % calibrato sul reticolo verificato, rumore fisso), con O2 non superato e fit chiuso.</li>\n</ul></div>"),
    ("<tr><td>BIC (§ 6.3)</td><td>15 versioni di T</td><td>M0 preferito in 30/30 confronti</td></tr>\n</table>",
     "<tr><td>BIC (§ 6.3)</td><td>15 versioni di T</td><td>M0 preferito in 30/30 confronti</td></tr>\n"
     "<tr><td>S5 (lisciatura lunga, § 6.7)</td><td>HMI mensile, T da SSN (SG 49 mesi) e B<sub>r</sub> (SG 55 CR)</td><td>potenza 8,5% (N) e 6,5% (S) con SSN, 12,5% (N) con B<sub>r</sub>: non decidibile per potenza; fit non ammesso</td></tr>\n"
     "<tr><td>A-T, A-T-V (§ 6.7)</td><td>HMI, T da SSN mensile e dalle aree</td><td>log₁₀ BF₂₁ −0,05 e −0,12, Λ₂₁ = 0: non decidibile per potenza (aree in C2: Λ₂₁ non calibrato); limite calibrato δ &lt; 0,20 per cella, O2 non superato</td></tr>\n"
     "<tr><td>A-L (§ 6.7)</td><td>resa polare 1907–2016, aree</td><td>log₁₀ BF₂₁ +1,27 non calibrato; Λ₂₁ = Λ₁₀ = 0, non decidibili per potenza; τ non identificato</td></tr>\n</table>"),
    ("<h2 class=\"pb\">7. Gli altri test e previsioni della nota</h2>", S67.strip() + "\n\n<h2 class=\"pb\">7. Gli altri test e previsioni della nota</h2>"),
    ("Un calo dinamico del 20% non è escluso: i test non hanno la potenza per vederlo.</li>",
     "Un calo dinamico del 20% non è escluso: i test non hanno la potenza per vederlo. I confronti calibrati del § 6.7 non cambiano questa lettura; danno solo, con T da SSN mensile o dalle aree, il limite δ &lt; 0,20 per cella (O2 non superato).</li>"),
    ("<li><b>Prossimi passi.</b> S5 (congelato il 23/12, in attesa di avvio; post hoc):",
     "<li><b>Prossimi passi.</b> Programma statistico P10 (dal 27/12): P10a predittori (SG di riferimento e spline su segnali sintetici con derivata nota), P10b test Λ₂₁ calibrato su HMI 03 (si ferma se calibrazione o potenza falliscono), P10c regione calibrata di (a, b) e proiezione su τ (sempre eseguito); esiti in un addendum datato. Decisioni per Gianluca dopo la sintesi: D1 (dinamo o fermarsi) e D2 (scaletta d'articolo). Storico — S5 (congelato il 23/12, eseguito il 24–25/12, esito nel § 6.7; post hoc):"),
    ("<li><b>Lisciatura di T (S5).</b> Resta da vedere se una lisciatura lunga, come nella ricostruzione SINDy, migliori la separazione delle due forme o la cancelli:",
     "<li><b>Lisciatura di T (S5).</b> Esito del 25/12 (§ 6.7): la lisciatura lunga non rende decidibile il confronto (potenza 6,5–12,5 %). Testo del 23/12 —"),
    ("<li><b>Fit di dinamo D3-R</b> (estensione dichiarata, non è un punto della nota). La tappa D1 è in corso:",
     "<li><b>Fit di dinamo D3-R</b> (estensione dichiarata, non è un punto della nota). Esito del 24/12: D3-R «non calibrato», D3-R2 non procede, <b>D3 chiuso</b> (programma della nota § 34.2); riaprirlo spetta a Gianluca. Testo del 23/12 — la tappa D1 era in corso:"),
    ("<li><b>Confronto bayesiano sulle nuove versioni di T.</b> Il passo A è calibrato solo per il proxy magnetico;",
     "<li><b>Confronto bayesiano sulle nuove versioni di T.</b> Dal 25/12 è calibrato anche per SSN mensile e aree (A-T, § 6.7: non decisivo). Testo del 23/12: il passo A è calibrato solo per il proxy magnetico;"),
    ("<li>Se lo si ritiene utile: calibrazione per simulazione del confronto bayesiano sulle versioni di T più vicine alla nota (SSN mensile, aree).</li>",
     "<li>Fatto il 25/12: calibrazione per simulazione del confronto bayesiano (A-T) e di verosimiglianza (A-T-V) sulle versioni di T più vicine alla nota (SSN mensile, aree), e confronto calibrato sulla resa polare secolare (A-L): § 6.7.</li>"),
]


def main():
    p = HERE / "RESOCONTO_EQ8.html"
    s = p.read_text()
    for a, b in REPL:
        n = s.count(a)
        if n != 1:
            raise SystemExit(f"pattern found {n} times: {a[:80]}")
        s = s.replace(a, b)
    p.write_text(s)
    print("RESOCONTO_EQ8.html updated")


if __name__ == "__main__":
    main()
