"""P8, round 2 of Codex's review (RISPOSTA_CODEX_P8_R1.txt): O2-consistent wording, A-L powers, past tense for S5/D3-R,
page count, page break before section 6.7. Each replacement must match exactly once; whole <li> items replaced by title."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
O2 = ("Nessun confronto calibrato decide fra le due forme e τ resta non identificato sul dato. Per SSN mensile e aree, separatamente, "
      "A-T-V dà δ &lt; 0,20 in C2 e δ &lt; 0,30 in R1 al 95% sul reticolo verificato, con rumore fisso. O2 non è superato e il fit resta chiuso.")
LI = {
    "Lisciatura di T (S5).": "<li><b>Lisciatura di T (S5).</b> Concluso il 25/12 (§ 6.7): con T lisciato a lungo (SSN mensile con SG su 49 mesi, B<sub>r</sub> con SG su 55 rotazioni) il confronto resta non decidibile per potenza (6,5–12,5% a δ = 20%), fit osservato non ammesso, τ non stimato.</li>",
    "Fit di dinamo D3-R": "<li><b>Fit di dinamo D3-R</b> (estensione dichiarata, non è un punto della nota). Concluso il 24/12: D1 «non calibrato» (troppe repliche non riuscite rispetto al limite del 5% del protocollo), nessun fit esplorativo, D3-R2 non procede, <b>D3 chiuso</b> (programma della nota § 34.2); riaprirlo spetta a Gianluca.</li>",
    "Confronto bayesiano sulle nuove versioni di T.": "<li><b>Confronto bayesiano sulle nuove versioni di T.</b> Calibrato il 25/12 anche per SSN mensile e aree (A-T, § 6.7: evidenza non decisiva, non decidibile per potenza); per le altre versioni di T le probabilità del § 6.6 restano descrittive, senza calibrazione.</li>",
}


def li_replace(s, title, new):
    pat = re.compile(r"<li><b>" + re.escape(title) + r"</b>.*?</li>")
    m = pat.findall(s)
    if len(m) != 1:
        raise SystemExit(f"{title}: {len(m)} matches")
    return pat.sub(lambda _: new, s)


def rep(s, a, b):
    if s.count(a) != 1:
        raise SystemExit(f"pattern found {s.count(a)} times: {a[:80]}")
    return s.replace(a, b)


def main():
    p = HERE / "RESOCONTO_EQ8.html"
    s = p.read_text()
    s = rep(s, "Un calo dinamico del 20% non è escluso: i test non hanno la potenza per vederlo. I confronti calibrati del § 6.7 non cambiano questa lettura; danno solo, con T da SSN mensile o dalle aree, il limite δ &lt; 0,20 per cella (O2 non superato).</li>", O2 + "</li>")
    s = rep(s, "Λ₂₁ e Λ₁₀ calibrati ma con potenza ≤ 17,3 % (M2 a δ = 20 % e 30 % non realizzati in G2): «non decidibili per potenza»;",
            "Λ₂₁ e Λ₁₀ calibrati ma con potenza insufficiente (Λ₂₁ sotto G1: 17,3 % a δ = 20 % e 24,9 % a δ = 30 %, scenari non realizzati in G2; Λ₁₀ sotto M1 al 10 %: 7,4 % con G1 e 0,3 % con G2): «non decidibili per potenza»;")
    s = rep(s, "<tr><td>A-T, A-T-V (§ 6.7)</td><td>HMI, T da SSN mensile e dalle aree</td><td>log₁₀ BF₂₁ −0,05 e −0,12, Λ₂₁ = 0: non decidibile per potenza (aree in C2: Λ₂₁ non calibrato);",
            "<tr><td>A-T, A-T-V (§ 6.7)</td><td>HMI, T da SSN mensile e dalle aree</td><td>log₁₀ BF₂₁ −0,05 e −0,12, non decisivi; Λ₂₁ = 0: con le aree in C2 non calibrato, altrimenti non decidibile per potenza;")
    s = rep(s, "su 49 mesi in S5 (congelato, in attesa di avvio)", "su 49 mesi in S5 (concluso il 25/12, fit osservato non ammesso, § 6.7)")
    s = rep(s, "S5 (congelato, in attesa di avvio) con 49 mesi e 55 rotazioni", "S5 (concluso il 25/12, fit osservato non ammesso, § 6.7) con 49 mesi e 55 rotazioni")
    s = rep(s, "<p><b>Passi proposti</b>, in ordine: completare S5 e D3-R2;", "<p><b>Passi proposti</b> (23/12), in ordine: completare S5 e D3-R2 (fatti il 24–25/12: § 6.7 e § 10);")
    s = rep(s, "<h3>6.7 Significatività calibrata", "<h3 class=\"pb\">6.7 Significatività calibrata")
    for t, n in LI.items():
        s = li_replace(s, t, n)
    p.write_text(s)
    p = HERE / "SINTESI_EQ8.html"
    s = p.read_text()
    s = rep(s, "<code>RESOCONTO_EQ8.pdf</code>, 48 pagine)", "<code>RESOCONTO_EQ8.pdf</code>, 50 pagine)")
    s = rep(s, "La posteriore di τ resta vicina al prior. Un calo dinamico del 20% non è escluso: i dati non hanno la potenza per vederlo. <b>I confronti calibrati del 24–27/12</b>",
            "Nelle 15 versioni HMI del passo A la posteriore di τ resta vicina al prior. " + O2 + " <b>I confronti calibrati del 24–27/12</b>")
    s = rep(s, "<td>Λ₂₁ = 0: nessun rifiuto della forma 1, non decidibile per potenza (aree in C2: non calibrato).",
            "<td>Λ₂₁ = 0: con le aree in C2 il test non è calibrato; negli altri casi nessun rifiuto della forma 1, non decidibile per potenza.")
    s = rep(s, "(valori così alti anche sotto M0 nel 53–91% delle repliche)", "(sotto M0 il valore osservato è superato nel 53% delle repliche con G1 e nel 91% con G2)")
    s = rep(s, "<p><b>Passi proposti</b>, in ordine: completare S5 e D3-R2;", "<p><b>Passi proposti</b> (23/12), in ordine: completare S5 e D3-R2 (fatti il 24–25/12);")
    for t, n in LI.items():
        s = li_replace(s, t, n)
    p.write_text(s)
    print("ok")


if __name__ == "__main__":
    main()
# (applied afterwards, same round) the two «Fatto il 24–25/12 … S5 (congelato il 23/12): …» items of the to-do lists were
# rewritten in the past tense with the outcome of S5 (generator check passed in the three primaries, power insufficient, no fit).
