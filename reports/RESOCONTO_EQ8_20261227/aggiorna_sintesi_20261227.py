"""P8: update of the 23/12 summary (SINTESI_EQ8.html) into the 27/12 summary, with the calibrated comparisons S5, A-T,
A-T-V, A-L of section 6.7 of the report. Each replacement must match exactly once."""
from pathlib import Path

HERE = Path(__file__).resolve().parent

CAL = """<h3>Significatività calibrata (24–27 dicembre; resoconto § 6.7)</h3>
<p>Fattori di Bayes e rapporti di verosimiglianza calibrati per simulazione (falsi favori, potenza e copertura misurati su repliche con verità nota; protocolli congelati, riconteggi concordi di Claude e Codex; post hoc):</p>
<table>
<thead><tr><th>Dato, T</th><th>Passo</th><th>Esito calibrato</th></tr></thead>
<tr><td>HMI mensile, T lisciato a lungo (SSN SG 49 mesi; B<sub>r</sub> SG 55 CR)</td><td>S5</td><td>Non decidibile per potenza (8,5% N e 6,5% S con SSN, 12,5% N con B<sub>r</sub>); fit non ammesso; τ non stimato.</td></tr>
<tr><td>HMI, T da SSN mensile (01b) e dalle aree (09)</td><td>A-T (Bayes)</td><td>log₁₀ BF₂₁ −0,05 e −0,12: evidenza non decisiva, non decidibile per potenza (discriminazione 27% e 5% a δ = 20%); τ non identificato.</td></tr>
<tr><td>Stessi dati</td><td>A-T-V (verosimiglianza)</td><td>Λ₂₁ = 0: nessun rifiuto della forma 1, non decidibile per potenza (aree in C2: non calibrato). Limite sul calo dinamico <b>δ &lt; 0,20 per cella</b> (95% calibrato sul reticolo verificato, rumore fisso), O2 non superato, fit chiuso; τ non identificato.</td></tr>
<tr><td>Resa polare 1907–2016, T dalle aree</td><td>A-L (Bayes e verosimiglianza)</td><td>log₁₀ BF₂₁ = +1,27: favore apparente a M2, <b>non calibrato</b> (valori così alti anche sotto M0 nel 53–91% delle repliche); Λ₂₁ = Λ₁₀ = 0, non decidibili per potenza; nessun margine su δ; τ non identificato; P(M2 | y) = 0,91 non affidabile come probabilità.</td></tr>
</table>
<p class="small">Nessun confronto calibrato decide fra le due forme dell'eq. (8); τ non è identificato sul dato in nessun caso. Prosegue il programma statistico P10 (Λ₂₁ calibrato su HMI 03 e regione calibrata di (a, b) e τ), con addendum datato.</p>
"""

REPL = [
    ("Sintesi del resoconto BL-HMI al 23 dicembre 2026", "Sintesi del resoconto BL-HMI al 27 dicembre 2026 (aggiornamento del 23/12 con i confronti calibrati del § 6.7)"),
    ("Un calo dinamico del 20% non è escluso: i dati non hanno la potenza per vederlo.</div>",
     "Un calo dinamico del 20% non è escluso: i dati non hanno la potenza per vederlo. <b>I confronti calibrati del 24–27/12</b> (A-T, A-T-V con T da SSN mensile e dalle aree; A-L sulla resa polare secolare; S5 con T lisciato a lungo) confermano: nessun confronto calibrato decide fra le due forme e τ non è identificato sul dato; l'unico esito calibrato nuovo è il limite δ &lt; 0,20 per cella con T da SSN mensile o dalle aree (rumore fisso, O2 non superato).</div>"),
    ("<tr><td>C lungo</td><td>Resa polare 1907–2016, T dalle aree</td><td>Indeciso per potenza (24% al −20%).</td></tr>\n</table>",
     "<tr><td>C lungo</td><td>Resa polare 1907–2016, T dalle aree</td><td>Indeciso per potenza (24% al −20%).</td></tr>\n</table>\n" + CAL),
    ("<li><b>Lisciatura di T (S5).</b> Resta da vedere se una lisciatura lunga, come nella ricostruzione SINDy, migliori la separazione delle due forme o la cancelli:",
     "<li><b>Lisciatura di T (S5).</b> Esito del 25/12: la lisciatura lunga non rende decidibile il confronto (potenza 6,5–12,5%). Testo del 23/12 —"),
    ("<li><b>Fit di dinamo D3-R</b> (estensione dichiarata, non è un punto della nota). La tappa D1 è in corso:",
     "<li><b>Fit di dinamo D3-R</b> (estensione dichiarata, non è un punto della nota). Esito del 24/12: D3-R «non calibrato», <b>D3 chiuso</b>; riaprirlo spetta a Gianluca. Testo del 23/12 — la tappa D1 era in corso:"),
    ("<li><b>Confronto bayesiano sulle nuove versioni di T.</b> Il passo A è calibrato solo per il proxy magnetico;",
     "<li><b>Confronto bayesiano sulle nuove versioni di T.</b> Dal 25/12 calibrato anche per SSN mensile e aree (A-T: non decisivo). Testo del 23/12: il passo A è calibrato solo per il proxy magnetico;"),
    ("<li>Alla fine di D1 (sera del 23/12): riconteggi di Claude e di Codex, poi il fit esplorativo dichiarato di D3-R (deviazione già approvata) e la chiusura del passo.</li>",
     "<li>Fatto il 24/12: D3-R «non calibrato», D3 chiuso.</li>"),
    ("<li>S5 (congelato, timer attivo), dopo il fit esplorativo di D3-R:", "<li>Fatto il 24–25/12 (esito nel § 6.7 del resoconto): S5 (congelato il 23/12):"),
    ("<li>Se lo si ritiene utile: calibrazione per simulazione del confronto bayesiano sulle versioni di T più vicine alla nota (SSN mensile, aree).</li>",
     "<li>Fatto il 25/12: calibrazione del confronto bayesiano (A-T) e di verosimiglianza (A-T-V) con SSN mensile e aree, confronto calibrato sulla resa polare secolare (A-L). Dal 27/12: programma statistico P10 (predittori, Λ₂₁ calibrato su HMI 03, regione di (a, b) e τ), con addendum datato.</li>"),
]


def main():
    p = HERE / "SINTESI_EQ8.html"
    s = p.read_text()
    for a, b in REPL:
        n = s.count(a)
        if n != 1:
            raise SystemExit(f"pattern found {n} times: {a[:80]}")
        s = s.replace(a, b)
    p.write_text(s)
    print("SINTESI_EQ8.html updated")


if __name__ == "__main__":
    main()
